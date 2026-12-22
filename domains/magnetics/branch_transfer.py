"""Composition-only branch selection. All rows, including small moments, enter each fold."""
from dataclasses import asdict, dataclass
from typing import Optional, Union

from .branches import ANCHOR, EVEN, masks
from .pilot import BAND
from .records import UNIT


FIELDS = ("Nv", "X", "Y", "Z")


@dataclass(frozen=True)
class Switch:
    anchor: int
    alternative: Optional[Union[int, str]] = None  # an even integer, or 'zero' in a separate control
    field: str = "all"
    op: str = ""
    threshold: int = 0

    def choose(self, features):
        if self.alternative is None:
            return self.anchor
        if self.field == "all":
            return self.alternative
        value = features[FIELDS.index(self.field)]
        use = value <= self.threshold if self.op == "<=" else value >= self.threshold
        return self.alternative if use else self.anchor


def splits(rows):
    """Enumerate observed-cutpoint splits. The same rule is applied out of sample."""
    features = [row.features for row in rows]
    yield "all", "", 0, (1 << len(rows)) - 1
    for i, name in enumerate(FIELDS):
        values = [f[i] for f in features]
        levels = sorted(set(values))
        for op in ("<=", ">="):
            for cut in (levels[:-1] if op == "<=" else levels[1:]):
                mask = sum(1 << j for j, v in enumerate(values)
                           if (v <= cut if op == "<=" else v >= cut))
                yield name, op, cut, mask


def learn_all(rows, anchor=ANCHOR, zero=False):
    """Maximize hits, minimize losses relative to anchor, then minimize switches.

    A constant-zero alternative competes separately against the same anchor.
    The anchor wins a tie with any split. Keep all remaining co-optimal rules.
    """
    if not rows:
        raise ValueError("no training observations")
    table = masks(rows)
    baseline = table[anchor]
    if zero:
        table = {"zero": sum(1 << i for i, r in enumerate(rows) if r.moment <= BAND)}
    best, score = [Switch(anchor)], (0, 0, 0)
    for field, op, bound, eligible in splits(rows):
        for offset, hit in table.items():
            if offset == anchor:
                continue
            lost = (eligible & baseline & ~hit).bit_count()
            gained = (eligible & hit & ~baseline).bit_count()
            rank = (gained - lost, -lost, -eligible.bit_count())
            if rank > score:
                best, score = [], rank
            if rank == score:
                best.append(Switch(anchor, offset, field, op, bound))
    return best


def matches(row, branch):
    prediction = 0 if branch == "zero" else abs(row.nv - branch) * UNIT
    return abs(row.moment - prediction) <= BAND


def fold(rows, axis, label, anchor=ANCHOR, zero=False):
    training = [r for r in rows if r.elements[axis] != label]
    test = [r for r in rows if r.elements[axis] == label]
    if not test:
        raise ValueError("empty held-out family")
    tied = learn_all(training, anchor, zero)
    model = tied[0]
    scores = [sum(matches(r, m.choose(r.features)) for r in test) for m in tied]
    wins, losses = [], []
    baseline = switched = 0
    for row in test:
        branch = model.choose(row.features)
        switched += branch != anchor
        before, after = matches(row, anchor), matches(row, branch)
        baseline += before
        if before != after:
            (wins if after else losses).append(row.formula)
    return dict(held_out=label, test=len(test), rule=asdict(model), switched=switched,
                ties=len(tied), low=min(scores), high=max(scores),
                baseline=baseline, hits=baseline + len(wins) - len(losses),
                gains=wins, losses=losses)


def grouped(rows, axis, anchor=ANCHOR, zero=False):
    labels = sorted({r.elements[axis] for r in rows})
    if len(labels) < 2 or len({r.formula for r in rows}) != len(rows):
        raise ValueError("need multiple families with unique formulas")
    folds = [fold(rows, axis, label, anchor, zero) for label in labels]
    return dict(axis="XYZ"[axis], folds=folds,
                gains=sum(len(f["gains"]) for f in folds),
                losses=sum(len(f["losses"]) for f in folds),
                **{key: sum(f[key] for f in folds)
                   for key in ("test", "baseline", "switched", "hits", "low", "high")})
