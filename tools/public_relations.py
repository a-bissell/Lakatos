"""Separate public adapter and scorer. Only raw training objects cross to the learner."""
import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys


VARIANTS = ('standard', 'renamed', 'unrelated')
LABELS = ('tu', 'ra', 've', 'li', 'zo')
ALIASES = ('mi', 'se', 'ka', 'ob', 'yu')


def graphs(order: int, renamed: bool):
    """One bit per unordered pair, two directed rows per selected bit."""
    labels = (ALIASES if renamed else LABELS)[:order]
    pairs = tuple(combinations(labels, 2))
    for mask in range(1 << len(pairs)):
        rows = []
        for bit, (a, b) in enumerate(pairs):
            if mask & (1 << bit):
                rows.extend(([a, b], [b, a]))
        yield {'items': list(labels[::-1] if renamed else labels),
               'relation': rows[::-1] if renamed else rows}


def divisibility(numbers: tuple) -> dict:
    """Only the ordered strict-divisibility relation is observable."""
    labels = dict(zip(numbers, LABELS))
    return {'items': list(labels.values()),
            'relation': [[labels[x], labels[y]] for x, y in product(numbers, repeat=2)
                         if x != y and y % x == 0]}


def cases(variant: str, fresh: bool) -> list:
    if variant == 'unrelated':
        samples = ([(6, 2, 12, 3, 5), (8, 1, 4, 2, 16), (7, 5, 13, 17, 3)] if fresh
                   else [(), (3,), (2, 3), (6, 3), (2, 3, 6), (4, 2, 8), (3, 2, 9, 4)])
        return [divisibility(row) for row in samples]
    renamed = variant == 'renamed'
    orders = (5,) if fresh else range(5)
    result = [raw for order in orders for raw in graphs(order, renamed)]
    return result[::-1] if renamed else result


def complete_split(rows: list, orders) -> bool:
    """Check fixed labels at each order, simplicity, uniqueness and full cardinality."""
    labels, seen = {}, {n: set() for n in orders}
    for row in rows:
        atoms = frozenset(row['items'])
        n = len(atoms)
        if n not in seen or labels.setdefault(n, atoms) != atoms or n != len(row['items']):
            return False
        edges = frozenset(map(tuple, row['relation']))
        if (edges in seen[n] or len(edges) != len(row['relation']) or
                any(x == y or x not in atoms or (y, x) not in edges for x, y in edges)):
            return False
        seen[n].add(edges)
    return all(len(group) == 1 << (n * (n - 1) // 2) for n, group in seen.items())


def reference(raw: dict, directed: bool) -> dict:
    """Independent answers from raw rows. Test both orientations and the diagonal."""
    atoms, rows = raw['items'], raw['relation']
    out = {x: {b for a, b in rows if a == x} for x in atoms}
    counts = {(x,): len(out[x]) for x in atoms}
    if directed:
        return {'multiples': counts,
                'divisors': {(x,): sum(b == x for _, b in rows) for x in atoms}}
    return {
        'vertex_count': {(): len(atoms)},
        'edge_count': {(): len({frozenset(pair) for pair in rows})},
        'degree_sum': {(): sum(counts.values())},
        'degree': counts,
        'common_neighbors': {(x, y): len(out[x] & out[y]) for x, y in product(atoms, repeat=2)},
    }


def operations(expr) -> set:
    result = {expr.op}
    for child in expr.args:
        result.update(operations(child))
    return result


def independent(fit: dict, matches: dict, ops: dict) -> bool:
    """Require distinct constructions and exact coefficients in either orientation."""
    edge, total = fit['left'], fit['right']
    factor = Fraction(fit['slope'])
    if edge in matches['degree_sum']:
        edge, total = total, edge
        factor = 1 / factor if factor else 0
    return (edge in matches['edge_count'] and total in matches['degree_sum']
            and factor == 2 and Fraction(fit['intercept']) == 0
            and {'pairs', 'rel'} <= ops[edge] and 'items' not in ops[edge]
            and 'pairs' not in ops[total]
            and {'items', 'rel', 'sum'} <= ops[total])


def load_concepts(frozen: dict):
    from lakatos.discovery.language import parse, prepare, validate

    limits = frozen.get('limits', {})
    bounds = (limits.get('cost', 10), limits.get('depth', 6))
    programs, ops, concepts = {}, {}, {}
    for row in frozen['concepts']:
        cid, arity = row['id'], row['arity']
        expr = parse(json.dumps(row['ast']), arity, *bounds)
        if type(cid) is not int or cid in concepts or validate(expr, arity, *bounds) != 'int':
            raise ValueError('invalid concept')
        ops[cid] = operations(expr)
        if not frozen.get('pairs', True) and 'pairs' in ops[cid]:
            raise ValueError('disabled primitive in frozen program')
        programs[cid] = prepare(expr, arity, *bounds, max_steps=limits.get('steps', 100_000))
        concepts[cid] = row
    return programs, ops, concepts


def score(frozen: dict, training: list, holdout: list, directed: bool) -> dict:
    from lakatos.discovery.language import Relation
    from lakatos.discovery.macros import verify_promotion

    if not training or not holdout:
        raise ValueError('empty split')
    digest = sha256(json.dumps(training, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    if frozen.get('training_sha256', digest) != digest:
        raise ValueError('training split mismatch')
    programs, ops, concepts = load_concepts(frozen)
    splits = {'training': training, 'holdout': holdout}
    objects = {key: [Relation.from_data(raw) for raw in rows] for key, rows in splits.items()}
    macro_checks = 0
    for record in frozen.get('promotions', []):
        limits = frozen['limits']
        macro_checks += verify_promotion(record, frozen['concepts'],
                                         objects['training'] + objects['holdout'],
                                         limits['cost'], limits['depth'], limits['steps'])
    answers = {key: [reference(raw, directed) for raw in rows] for key, rows in splits.items()}
    arities = (dict(multiples=1, divisors=1) if directed
               else dict(vertex_count=0, edge_count=0, degree_sum=0, degree=1, common_neighbors=2))
    witnesses = {'fits': [], 'targets': [], 'controls': [], 'cases': {}}

    def witness(split, i, **detail):
        key = f'{split}/{i}'
        witnesses['cases'][key] = splits[split][i]
        return dict(case=key, **detail)

    # Reconstruct the fitted observations. Never use the learner's reported values as truth.
    fits = frozen['fits']
    endpoints = {fit[side] for fit in fits for side in ('left', 'right')}
    vectors = {}
    for cid in sorted(endpoints):
        vectors[cid] = {k: [programs[cid](obj) for obj in rows] for k, rows in objects.items()}
        if vectors[cid]['training'] != concepts[cid]['values']:
            raise ValueError('fit inputs disagree with replay')

    def mismatch(cid, target, split):
        for i, expected in enumerate(answers[split]):
            for args, want in expected[target].items():
                value = (vectors[cid][split][i] if cid in endpoints
                         else programs[cid](objects[split][i], args))
                if value != want:
                    return i, dict(concept=cid, target=target, args=args, actual=value, expected=want)
        return None

    # Reject on the first disagreeing argument. A match must pass *both* entire splits.
    matches = {name: [] for name in arities}
    for name, arity in arities.items():
        example = None
        for cid, row in concepts.items():
            if row['arity'] != arity:
                continue
            miss = mismatch(cid, name, 'training')
            if miss:
                example = example or miss
                continue
            miss = mismatch(cid, name, 'holdout')
            if miss:
                i, detail = miss
                witnesses['targets'].append(witness('holdout', i, **detail))
            else:
                matches[name].append(cid)
        if not matches[name] and example:
            i, detail = example
            witnesses['targets'].append(witness('training', i, **detail))

    handshakes = []
    for index, fit in enumerate(fits):
        left, right = vectors[fit['left']], vectors[fit['right']]
        slope, offset = Fraction(fit['slope']), Fraction(fit['intercept'])
        # Clear denominators to check every point using integer arithmetic.
        d = slope.denominator * offset.denominator
        a, b = int(d * slope), int(d * offset)
        bad = next(((s, i, x, y) for s in splits
                    for i, (x, y) in enumerate(zip(left[s], right[s])) if a*x + b != d*y), None)
        if bad:
            s, i, x, y = bad
            witnesses['fits'].append(witness(s, i, fit=index, x=x, y=y, predicted=str(slope*x+offset)))
        elif not directed and independent(fit, matches, ops):
            handshakes.append(index)

    # Decoy labels are assigned here only. A wrong comparison must be distinguishable.
    source, decoy = ('multiples', 'divisors') if directed else ('degree_sum', 'edge_count')
    if matches[source]:
        miss = mismatch(matches[source][0], decoy, 'holdout')
        if miss:
            i, detail = miss
            witnesses['controls'].append(witness('holdout', i, source=source, **detail))
    counts = dict(training=len(training), holdout=len(holdout),
                  vertices=sum(len(obj.items) for obj in objects['holdout']))
    if not directed:
        counts.update(ordered_pairs=sum(len(obj.items)**2 for obj in objects['holdout']),
                      diagonal=counts['vertices'],
                      empty=sum(not obj.relation for obj in objects['holdout']),
                      complete=sum(len(obj.relation) == len(obj.items) * (len(obj.items) - 1)
                                   for obj in objects['holdout']))
    passed = all(matches.values()) and bool(witnesses['controls']) and (directed or bool(handshakes))
    orders = sorted({len(row['items']) for row in holdout})
    exhaustive = not directed and complete_split(holdout, orders)
    missing = [name for name in matches if not matches[name]]
    ablation = None
    if not directed and not frozen.get('pairs', True):
        ablation = missing == ['edge_count'] and not handshakes and bool(witnesses['controls'])
    return dict(passed=passed, counts=counts, scope='exhaustive' if exhaustive else 'sampled',
                orders=orders, ablation_passed=ablation, matches=matches, missing=missing,
                macro_checks=macro_checks,
                handshakes=handshakes, fits_checked=len(fits), fits_failed=len(witnesses['fits']),
                counterexamples=witnesses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('train', 'score'))
    parser.add_argument('variant', choices=VARIANTS)
    parser.add_argument('frozen', type=Path, nargs='?')
    args = parser.parse_args()
    result = cases(args.variant, fresh=False)
    if args.action == 'score':
        if not args.frozen:
            parser.error('score requires a frozen result')
        frozen = json.loads(args.frozen.read_text(encoding='utf8'))
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        holdout = cases(args.variant, fresh=True)
        directed = args.variant == 'unrelated'
        if not directed and not (complete_split(result, range(5)) and complete_split(holdout, [5])):
            raise ValueError('incomplete public graph splits')
        result = score(frozen, result, holdout, directed)
    print(json.dumps(result, sort_keys=True, separators=(',', ':')))


if __name__ == '__main__':
    main()
