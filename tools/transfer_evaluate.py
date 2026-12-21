"""Evaluator entry point. Run on the key holder's host after receiving the sealed cohort."""
import argparse
from itertools import permutations
import json
from pathlib import Path
import sys
import tempfile

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lakatos.discovery.language import Relation
from lakatos.discovery.measurements import parse_measurement, prepare_measurement
from tools import discover
from tools.discover import digest, encode
from tools.transfer import JOBS, cohort, registration
from tools.transfer_metrics import markdown, pilot, summarize
from tools.transfer_protocol import ARMS, BUDGET, DESIGN, N, load, save
from tools.transfer_scoring import score, validate_key


def _table_id(rows):
    """Reject a repeated validation map even if labels and enumeration changed."""
    def table(order):
        names = {v: i for i, v in enumerate(order)}

        def bits(state):
            return sum(1 << (3 * names[a] + names[b]) for a, b in state['relation'])

        return tuple(sorted((bits(r['before']), bits(r['after'])) for r in rows))

    return min(table(order) for order in permutations(rows[0]['before']['items']))


def validate_study(data, answers):
    if (type(answers) is not dict or answers.keys() != {
            'plan_sha256', 'cases_sha256', 'keys', 'kind', 'withheld'}
            or digest(encode(answers)) != data['key_sha256']
            or answers['plan_sha256'] != data['plan_sha256']
            or answers['cases_sha256'] != digest(encode(data['cases']))):
        raise ValueError('wrong or changed evaluator key')
    keys, withheld = answers['keys'], answers['withheld']
    if type(keys) is not list or len(keys) != N:
        raise ValueError('missing cases')
    tables, families = set(), []
    for i, key in enumerate(keys):
        try:
            validate_key(key)
        except (ValueError, TypeError, KeyError) as exc:
            raise ValueError(f'invalid or infeasible case {i}: {exc}') from exc
        tables.add(_table_id(key['rows']))
        if key['target'] is not None:
            plant = prepare_measurement(parse_measurement(key['target']['measurement']))
            for row in data['cases'][i]:
                if plant(Relation.from_data(row['before'])) != plant(Relation.from_data(row['after'])):
                    raise ValueError(f'invalid planted invariant on training batch {i}')
            families.append(key['family'])
    if (len(tables) != N or len(families) != DESIGN['positives']
            or len(set(families)) < DESIGN['min_families']):
        raise ValueError('duplicate tables or incomplete design')
    if (type(withheld) is not list or any(type(x) is not str for x in withheld)
            or len(set(withheld)) != len(withheld) or not set(withheld) <= set(families)
            or answers['kind'] not in ('public-development', 'external')
            or (answers['kind'] == 'public-development' and withheld)):
        raise ValueError('invalid withheld designation')


def _evaluate_one(key, frozen, prior_size):
    # No case name, answer or artifact path is ever sent to an inquiry worker.
    request = encode(dict(key=key, frozen=frozen, prior_size=prior_size))
    cap = BUDGET['stored_bytes']
    if len(request) > cap:
        raise ValueError('oversize evaluation request')
    with tempfile.TemporaryDirectory() as tmp:
        result = discover.run_limited(
            discover.PYTHON + [str(Path(__file__).resolve()), '--worker'],
            cwd=Path(tmp), env=discover.ENV, stdin=request, output_bytes=cap,
            seconds=BUDGET['seconds'], memory_mib=BUDGET['memory_mib'])
    if result.returncode or result.stopped:
        raise ValueError(result.stopped or 'evaluator rejected frozen case')
    return json.loads(result.stdout), dict(seconds=result.elapsed, peak_bytes=result.peak_bytes)


def _worker(key, frozen, prior_size):
    if set(frozen) != set(ARMS):
        raise ValueError('missing comparison')
    return {arm: score(frozen[arm], key, reused=range(0 if arm == 'no_reuse' else prior_size))
            for arm in ARMS}


def evaluate(plan, directory, key_path, out):
    if out.exists():
        raise ValueError('choose a new report directory')
    data, seal, host = cohort(plan, directory)
    answers = load(key_path)
    validate_study(data, answers)
    records, workers = [], []
    for i, key in enumerate(answers['keys']):
        frozen = {arm: load(directory / f'{i:02}-{arm}' / 'frozen.json') for arm in ARMS}
        scores, usage = _evaluate_one(key, frozen, len(plan['prior']))
        workers.append(usage)
        for arm, result in scores.items():
            trial = host[JOBS.index((i, arm))]
            stats = frozen[arm]['stats']
            records.append(dict(index=i, arm=arm, family=key['family'], score=result,
                                seconds=trial['seconds'], peak_bytes=trial['peak_bytes'],
                                first_seconds=trial['seconds'] if result['first'] else None,
                                candidates=stats['candidates'], queries=stats['queries']))
    if cohort(plan, directory)[1:] != (seal, host):
        raise ValueError('cohort changed during evaluation')
    summary = summarize(records)
    check = pilot(records, answers['withheld'])
    # No file flag can certify an independent designer, a withheld mechanism or custody.
    status = ('Public development only. Blind study pending.' if answers['kind'] == 'public-development'
              else 'External tables. Independence and family provenance require separate review.')
    semantic = digest(encode([dict(index=r['index'], arm=r['arm'], family=r['family'],
                                   score=r['score']) for r in records]))
    result = dict(status=status, revision=plan['revision'], plan_sha256=data['plan_sha256'],
                  seal_sha256=digest(encode(seal)), host_sha256=digest(encode(host)),
                  key_sha256=data['key_sha256'],
                  results_sha256=semantic, pilot=check, evaluation_workers=workers, **summary)
    out.mkdir(parents=True)
    save(out / 'records.json', records)
    report = [
        '# Finite transfer study', '', status, '',
        f"Agenda recovered {check['recovered']} of 10 planted invariants. "
        f"Positive cases produced {check['followups']} verified follow-ups. "
        f"Unsupported theorem promotions totaled {check['theorem_promotions']}.",
        '', ('Withheld family untested.' if check['withheld_recovered'] is None
             else f"Recoveries in designated withheld families totaled {check['withheld_recovered']}."),
        '', 'One training batch arrives per case. The first result becomes observable when '
        'the learner returns that batch. No unbounded theorem or transfer claim follows.',
        '', markdown(summary), '', f"Study revision `{plan['revision']}`. "
        'See [summary.json](summary.json) for fingerprints and pilot checks.', '']
    (out / 'report.md').write_bytes('\n'.join(report).encode())
    save(out / 'summary.json', result)
    return dict(status=status, results_sha256=semantic, pilot=check)


def main():
    if sys.argv[1:] == ['--worker']:
        sys.stdout.buffer.write(encode(_worker(**json.load(sys.stdin))))
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('registration', 'cohort', 'answers', 'report'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(registration(args.registration), args.cohort, args.answers, args.report)
        print(json.dumps(result, sort_keys=True))
    except (ValueError, RuntimeError, OSError, KeyError, TypeError, IndexError,
            RecursionError, MemoryError) as exc:
        print('Evaluation incomplete:', exc, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
