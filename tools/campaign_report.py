"""Read committed campaign records without importing any learner or evaluator."""
import json
from pathlib import Path


def _json(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False)


def _quote(arg):
    """PowerShell single-quoted literal, also valid for spaces on POSIX."""
    return "'" + str(arg).replace("'", "''") + "'"


def _definition(index, measurements):
    m = measurements[index]

    def expression(node):
        if node[0] == 'and':
            return ' and '.join(expression(part) for part in node[1:])
        return f"R({node[1][1]}, {node[2][1]})"

    suffix = ' per free argument' if m['arity'] else ''
    test = f" satisfying `{expression(m['predicate'])}`" if m['predicate'] else ''
    return f"M{index} counts subsets of size {m['width']}{suffix}{test}"


def _repair(trace, payload, score):
    """Explain a generated conditional, preserving the sign of any failed check."""
    frozen = payload['frozen']
    questions = {r['id']: r for r in frozen['events'] if r['event'] == 'question'}
    for child in questions.values():
        if not child.get('observation') or child['question']['kind'] != 'conditional_repair':
            continue
        parent = questions[child['parent']]
        wit, probe = parent['witness'], child['observation']
        q = child['question']
        guard = q['predicate']
        relation = dict(eq='=', ne='≠', lt='<')[guard['op']]
        right = '0' if guard['right'] is None else f"M{guard['right']}"
        ids = dict.fromkeys([q['target'], guard['left'], guard['right']])
        definitions = '. '.join(_definition(i, frozen['measurements']) for i in ids if i is not None)
        claim = next((c for c in score.get('claims', []) if c['id'] == child['id']), None)
        verdict = ''
        if claim:
            verdict = (f" Validation counted {claim['failures']} failures among "
                       f"{claim['positives']} included transitions and excluded {claim['exclusions']}.")
        return (f"{trace} — {definitions}. R denotes the input relation on numbered slots. "
                f"Q{parent['id']} asked whether M{q['target']} "
                f"was conserved. Training row {wit['index']} refuted it "
                f"({_json(wit['before'])} → {_json(wit['after'])}). "
                f"Q{child['follow_up']} tested sensitivity. To distinguish competing predictions, "
                f"the learner chose row {probe['index']} "
                f"({_json(probe['before'])} → {_json(probe['after'])}). "
                f"Q{child['id']} restricted conservation to `M{guard['left']} {relation} {right}` "
                f"with sampled status **{child['status']}**.{verdict}")


def _outcome(score):
    if not score:
        return 'Pending'
    if 'claims' in score:
        metrics = score['metrics']
        refs = [f"{key.replace('_', ' ')} Q{q}" for key, ids in sorted(score['matches'].items())
                for q in ids]
        failed = [f"Q{c['id']}" for c in score['counterexamples']]
        findings = [f"{metrics['unique_nontrivial']} unique validated claims"]
        if refs:
            findings.append('Matches include ' + ', '.join(refs))
        if failed:
            findings.append('Failed validation on ' + ', '.join(failed))
        return '. '.join(findings)
    m = score['metrics']['composed']
    return (f"P{m['id']} predicted {m['correct']}/{m['positions']} destinations. "
            f"Off-family accuracy was {score['stress']['correct']}/{score['stress']['positions']}")


def _compare(cases):
    for job, trace, data, score in cases:
        if not job.get('knowledge'):
            continue
        for other, link, fresh, baseline in cases:
            if (other.get('knowledge') or other['kind'] != job['kind']
                    or other['case'] != job['case'] or other['seed'] != job['seed']):
                continue
            f = data['frozen']
            limits = f['limits']
            if limits != fresh['frozen']['limits'] or data['training'] != fresh['training']:
                return 'Budgets or observations differed. The comparison is invalid.'
            if not score or not baseline:
                return f"Comparison pending for {link} and {trace}."
            a, b = (s['metrics']['unique_nontrivial'] for s in (baseline, score))
            text = (f"**Fresh {a} vs persisted {b} unique validated claims** on the same "
                    f"inputs and seed {job['seed']} ({link} and {trace}). Each run allowed "
                    f"{limits['measurement_limit']} definitions, {limits['rounds']} scheduled "
                    f"questions, {limits['candidates']:,} candidates and {limits['queries']:,} queries.")
            origins = {e['measurement']: e for e in data['dependencies']}
            for row in f['events']:
                if row['event'] == 'question' and row['question']['target'] in origins:
                    target = row['question']['target']
                    dep = origins[target]
                    source = next(t for j, t, _, _ in cases if j['id'] == dep['source'])
                    return (f"{text} Q{row['id']} reused M{target}, originally M{dep['origin']} "
                            f"in {source}. The earlier discovery cost is separate.")
            return text + ' No question reused an imported definition.'
    return 'No matched comparison is available.'


def export(store, directory: Path) -> Path:
    """Write one semantic record per job, plus human-readable links and commands."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    policy, count = store.policy, store.count
    jobs = policy['plan'][:count]
    scores = {j['source']: j['id'] for j in jobs if j['stage'] == 'score'}
    cases, details, table = [], [], []
    repair = None
    replay = f"python -X utf8 tools/campaign.py replay {_quote(store.path)}"
    with (directory / 'traces.jsonl').open('wb') as log:
        for job in jobs:
            key = job['id']
            payload = store.read(key)
            log.write((_json(dict(job=job, payload=payload)) + '\n').encode())
            if job['stage'] != 'train':
                continue
            score_id = scores.get(key)
            score = store.read(score_id)['score'] if score_id else {}
            ids = [key, score_id] if score_id else [key]
            resources = {k: store.resources(k) for k in ids}
            filename = f"trace-{len(cases)+1}.json"
            trace = f"[{key}]({filename})"
            cases.append((job, trace, payload, score))
            f = payload['frozen']
            stats = f['stats']
            snapshot = dict(job=job, score_id=score_id, dependencies=payload['dependencies'],
                            frozen=f, score=score, resources=resources,
                            attribution=payload['manifest']['attribution'],
                            replay=[f"{replay} --job {_quote(k)}" for k in ids])
            (directory / filename).write_bytes(json.dumps(
                snapshot, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False).encode())
            elapsed = sum(v['seconds'] for v in resources.values())
            peak = max((v['peak_bytes'] or 0 for v in resources.values()), default=0)
            memory = f"{peak / (1 << 20):.1f} MiB" if peak else 'unknown'
            scope = 'pending'
            if score:
                scope = score['scope'] + ' on '
                scope += (f"{score['counts']['transitions']} transitions" if 'counts' in score
                          else f"{score['metrics']['composed']['positions']} positions")
            table.append(f"| {trace} | {job['case']} | {job['seed']} | {stats['candidates']} | "
                         f"{stats['queries']} | {elapsed:.2f}s / {memory} | {scope} | "
                         f"{_outcome(score)} |")
            if job['kind'] == 'packet':
                p = f['programs'][f['selected']['composed']]
                periods = score.get('downstream', {}).get('periods', [])
                times = ', '.join(f"{r['size']} tokens {r['composed']}/{r['observed']}" for r in periods)
                details.append(f"{trace} — P{p['id']} encoded positions with `{_json(p['encoder'])}`. "
                               + (f"First return, predicted/observed — {times}." if times
                                  else 'No evaluated first-return question.'))
            elif repair is None:
                repair = _repair(trace, payload, score)
    if repair:
        details.insert(0, repair)

    state = 'Complete' if count == len(policy['plan']) else '**Interrupted**'
    lines = ['# Campaign results', '',
             f"{state} · {count}/{len(policy['plan'])} jobs · revision `{policy['revision']}`", '',
             _compare(cases), '',
             '| Trace | Case | Seed | Candidates | Training calls | Time / peak worker | Validation scope | Result |',
             '|---|---|---:|---:|---:|---|---|---|', *table, '',
             '## Discovery traces', '', '\n\n'.join(details) or 'No trace selected yet.', '',
             'The programmer supplied the grammars and question schemas. The learner selected '
             'expressions, fitted parameters and questions from development observations. '
             'Independent scorers test frozen programs on public fixtures. These finite checks '
             'do not establish a theorem or transfer to new families.', '',
             '## Replay', '',
             'Run from the recorded code revision. Each linked trace includes its own commands, '
             'definitions, lineage, evidence and counterexamples. The [ordered record](traces.jsonl) '
             'includes rejected candidates and raw inputs.', '', '```powershell', replay, '```', '',
             f"Semantic digest `{store.digest}`", '']
    report = directory / 'report.md'
    report.write_bytes('\n'.join(lines).encode())
    return report
