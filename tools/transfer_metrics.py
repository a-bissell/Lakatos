"""Descriptive results for matched finite studies using the registered design."""
from html import escape
from math import isfinite, sqrt
from statistics import fmean

from tools.transfer_protocol import ARMS, DESIGN, N


def _check_counts(row):
    s = row['score']
    first = s['first']
    if ((first is None) != (s['valid'] == 0)
            or first is not None and (type(first) is not int or not 1 <= first <= s['questions'])
            or first is None and row['first_seconds'] is not None):
        raise ValueError('inconsistent first finding')
    counts = ('questions', 'valid', 'false_claims', 'incidental', 'followups',
              'theorem_promotions', 'depth')
    if (any(type(s[k]) is not int or s[k] < 0 for k in counts)
            or s['incidental'] > s['valid'] or s['recovered'] and not s['valid']
            or max(s['valid'], s['followups']) + s['false_claims'] > len(s['claims'])
            or len(s['claims']) > s['questions']):
        raise ValueError('invalid claim counts')
    elapsed, latency = row['seconds'], row['first_seconds']
    if not (isfinite(elapsed) and elapsed >= 0 and
            (latency is None or isfinite(latency) and latency >= 0)):
        raise ValueError('invalid timing')


def _design(records):
    """Reject attrition, duplicate arms and any change in labels between arms."""
    by_arm = {arm: {} for arm in ARMS}
    design = {}
    for row in records:
        i, arm, family = row['index'], row['arm'], row['family']
        if (type(i) is not int or not 0 <= i < N or arm not in by_arm or i in by_arm[arm]
                or type(family) is not str or not family.strip()):
            raise ValueError('invalid or duplicated case')
        s = row['score']
        null = s['recovered'] is None
        if (null and s['concept'] is not None or not null and
                (type(s['concept']) is not bool or type(s['recovered']) is not bool
                 or s['recovered'] and not s['concept'])):
            raise ValueError('inconsistent recovery labels')
        if design.setdefault(i, (family, null)) != (family, null):
            raise ValueError('case labels differ across arms')
        _check_counts(row)
        by_arm[arm][i] = row
    positives = [family for family, null in design.values() if not null]
    if (any(len(rows) != N for rows in by_arm.values())
            or len(positives) != DESIGN['positives'] or N-len(positives) != DESIGN['nulls']
            or len(set(positives)) < DESIGN['min_families']):
        raise ValueError('need all four arms on ten positives in two or more families and five nulls')
    return {arm: [rows[i] for i in range(N)] for arm, rows in by_arm.items()}


def _wilson(hits, n):
    """Two-sided Wilson score interval, descriptive for these small case counts."""
    if not n:
        return None
    z = 1.959963984540054
    center = hits + z*z/2
    radius = z * sqrt(hits * (n-hits) / n + z*z/4)
    return [max(0., (center-radius)/(n+z*z)), min(1., (center+radius)/(n+z*z))]


def _aggregate(rows):
    scores = [r['score'] for r in rows]
    positives = [s for s in scores if s['recovered'] is not None]
    nulls = [s for s in scores if s['recovered'] is None]
    n = len(positives)
    concept = sum(s['concept'] for s in positives)
    recovered = sum(s['recovered'] for s in positives)
    supported = sum(len(s['claims']) for s in nulls)
    false = sum(s['false_claims'] for s in nulls)
    first = [s['first'] for s in scores if s['first'] is not None]
    times = [r['first_seconds'] for r in rows if r['first_seconds'] is not None]
    totals = {key: sum(s[key] for s in scores) for key in (
        'questions', 'valid', 'false_claims', 'incidental', 'followups', 'theorem_promotions', 'gain')}
    return dict(
        positives=n, nulls=len(nulls), concept=concept, recovered=recovered,
        concept_ci95=_wilson(concept, n), recovery_ci95=_wilson(recovered, n),
        supported=sum(len(s['claims']) for s in scores), null_supported=supported,
        null_false_claims=false, null_fdr=false/supported if supported else None,
        null_incidental=sum(s['incidental'] for s in nulls),
        efficiency=totals['valid']/totals['questions'] if totals['questions'] else None,
        findings=len(first), first=fmean(first) if first else None, timed_findings=len(times),
        first_seconds=fmean(times) if times else None, depth=max(s['depth'] for s in scores),
        seconds=sum(r['seconds'] for r in rows),
        peak_bytes=max((r['peak_bytes'] for r in rows if r['peak_bytes'] is not None), default=None),
        candidates=sum(r['candidates'] for r in rows), queries=sum(r['queries'] for r in rows),
        **totals)


def summarize(records: list) -> dict:
    """Pool counts within arms. Keep host timings out of frozen replay comparisons."""
    arms = _design(records)
    families = sorted({r['family'] for r in arms[DESIGN['primary']]})
    return dict(overall={name: _aggregate(rows) for name, rows in arms.items()},
                families={f: {name: _aggregate([r for r in rows if r['family'] == f])
                              for name, rows in arms.items()} for f in families})


def pilot(records: list, withheld=()) -> dict:
    """Only the agenda arm enters the pilot. Family provenance belongs to the evaluator."""
    rows = _design(records)[DESIGN['primary']]
    positives = [r for r in rows if r['score']['recovered'] is not None]
    hidden = set(withheld)
    if isinstance(withheld, str) or not hidden <= {r['family'] for r in positives}:
        raise ValueError('withheld families must identify positive cases')
    found = [r for r in positives if r['score']['recovered']]
    unseen = sum(r['family'] in hidden for r in found) if hidden else None
    followups = sum(r['score']['followups'] for r in positives)
    promotions = sum(r['score']['theorem_promotions'] for r in rows)
    return dict(recovered=len(found), withheld_recovered=unseen, followups=followups,
                theorem_promotions=promotions, indicators=dict(
                    recovery=len(found) >= DESIGN['required_recoveries'],
                    withheld=unseen >= DESIGN['withheld_recoveries'] if hidden else None,
                    followup=followups >= DESIGN['verified_positive_followups'],
                    no_theorems=promotions == DESIGN['unsupported_theorems']))


def _rate(row, metric, interval):
    if not row['positives']:
        return '—'
    lo, hi = row[interval]
    return f"{row[metric]}/{row['positives']} ({lo:.1%}–{hi:.1%})"


def _value(number, spec='.2f'):
    return '—' if number is None else format(number, spec)


def markdown(summary: dict) -> str:
    """Render effect counts with uncertainty and retain missing values explicitly."""
    lines = [
        '## Matched results', '',
        '| Family | Arm | Concept | Invariant | Findings / questions | False / supported | '
        'Incidental | Follow-ups | Depth | Gain |',
        '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    groups = [('All', summary['overall']), *sorted(summary['families'].items())]
    for name, arms in groups:
        family = escape(' '.join(name.split())).replace('|', '&#124;')
        for arm in ARMS:
            row = arms[arm]
            lines.append(
                f"| {family} | {arm} | {_rate(row, 'concept', 'concept_ci95')} | "
                f"{_rate(row, 'recovered', 'recovery_ci95')} | {row['valid']}/{row['questions']} | "
                f"{row['false_claims']}/{row['supported']} | {row['incidental']} | "
                f"{row['followups']} | {row['depth']} | {row['gain']} |")
    lines += [
        '', 'Recovery uses positive cases only. Parentheses show descriptive 95% Wilson '
        'intervals. Related instances can share behavior. Findings count distinct nontrivial '
        'claims within each case. Depth counts verified dependency edges. Gain sums the '
        'compression proxy in units across cases.', '',
        '## Null controls and resources', '',
        '| Arm | False / supported on nulls | Null incidental | Cases with a finding | '
        'First question | Batch seconds | Candidates | Queries | Total seconds | Peak MiB |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for arm in ARMS:
        r = summary['overall'][arm]
        peak = r['peak_bytes']
        lines.append(
            f"| {arm} | {r['null_false_claims']}/{r['null_supported']} ({_value(r['null_fdr'], '.1%')}) "
            f"| {r['null_incidental']} | {r['findings']}/{r['positives']+r['nulls']} | "
            f"{_value(r['first'])} | {_value(r['first_seconds'], '.3f')} | {r['candidates']} | "
            f"{r['queries']} | {r['seconds']:.2f} | {_value(peak / (1 << 20) if peak else peak)} |")
    lines += [
        '', 'First question and batch latency are means for cases with a verified finding '
        'and an available measurement. The learner releases all questions together. '
        'A dash marks an unavailable value. '
        'See [records.json](records.json) for each case and retained misses.', '']
    return '\n'.join(lines)
