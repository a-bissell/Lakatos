"""Minimum-cost disagreement search over finite experimental designs."""
from collections import Counter


def select_experiment(models, designs, cost, compile_model, choices, predict):
    """Select without any observation callback.

    For each design compile_model returns a comparable representation.
    Equal representations must predict identically for every choice.
    Minimize cost, then worst-case survivors, then input order.
    """
    if len(models) < 2:
        raise ValueError('Need at least two hypotheses')
    audit = []
    best = None
    for design in sorted(designs, key=cost):
        price = cost(design)
        if best is not None and price > best[0][0]:
            break
        compiled = {name: compile_model(model, design) for name, model in models.items()}
        record = dict(design=design, cost=price, evaluated=0, splits=0)
        audit.append(record)
        if len(set(compiled.values())) == 1:
            record['reason'] = 'IDENTICAL_REPRESENTATIONS'
            continue
        for choice in choices(design):
            predictions = {name: predict(expr, choice) for name, expr in compiled.items()}
            record['evaluated'] += 1
            sizes = Counter(predictions.values())
            if len(sizes) < 2:
                continue
            record['splits'] += 1
            rank = (price, max(sizes.values()))
            if best is None or rank < best[0]:
                best = rank, design, choice, predictions
    if best is None:
        return dict(status='NO_SPLIT_IN_BOUNDS', audit=audit)
    rank, design, choice, predictions = best
    return dict(status='PLANNED', cost=rank[0], worst_remaining=rank[1],
                design=design, choice=choice, predictions=predictions, audit=audit)
