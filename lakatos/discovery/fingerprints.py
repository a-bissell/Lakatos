"""Refine sampled behavior classes without losing any candidate or its lineage."""
from lakatos.selection import select_experiment
from .language import Relation


class Fingerprints:
    """An incremental partition. A full value tuple is a key, never a proof.

    IDs refer to immutable concept events, including their original ASTs.
    Each observation refines the previous partition. Keeping every member
    allows a later input to separate even two non-representatives.
    """

    def __init__(self, signatures: dict):
        buckets = {}
        for cid, arity in signatures.items():
            if type(cid) is not int or type(arity) is not int or arity < 0:
                raise ValueError('invalid concept signature')
            buckets.setdefault(arity, []).append(cid)
        self._arities = dict(signatures)
        self._classes = list(buckets.values())

    def observe(self, vectors: dict):
        """Add one observation for every member, aligned by argument position."""
        if vectors.keys() != self._arities.keys():
            raise ValueError('observation must include all shadows')
        refined, widths = [], {}
        for members in self._classes:
            buckets = {}
            for cid in members:
                vector = tuple(vectors[cid])
                arity = self._arities[cid]
                if (len(vector) != widths.setdefault(arity, len(vector))
                        or any(type(v) is not int for v in vector)):
                    raise ValueError('misaligned or non-integer observation')
                buckets.setdefault(vector, []).append(cid)
            refined.extend(buckets.values())
        self._classes = refined

    def groups(self) -> list:
        return [dict(arity=self._arities[head], representative=head, shadows=tail,
                     scope='sampled') for head, *tail in self._classes]


def summarize(concepts: list[dict], states: list[Relation]) -> dict:
    """Replay charged training predictions. Select a split before refinement.

    Work in enumeration order. Within the first separable pilot group, choose
    a minimum-size serialized state, then minimize the worst surviving class.
    A state costs one record plus one per carrier element and relation row.
    Argument positions use the same Cartesian product order as the learner.
    No additional interpreter or simulator calls are made here.
    """
    if not states:
        raise ValueError('missing pilot')
    signatures = {row['id']: row['arity'] for row in concepts}
    if len(signatures) != len(concepts):
        raise ValueError('duplicate concept id')
    index = Fingerprints(signatures)
    spans = {}
    for row in concepts:
        arity = row['arity']
        if arity not in spans:
            offsets = [0]
            for state in states:
                offsets.append(offsets[-1] + len(state.items)**arity)
            spans[arity] = [slice(a, b) for a, b in zip(offsets, offsets[1:])]
        if len(row['values']) != spans[arity][-1].stop:
            raise ValueError('wrong number of predictions')
    records = {row['id']: row for row in concepts}

    def vector(row, design):
        return tuple(row['values'][spans[row['arity']][design]])

    def observe(design):
        index.observe({cid: vector(row, design) for cid, row in records.items()})

    def price(i):
        return 1 + len(states[i].items) + len(states[i].relation)

    observe(0)
    pilot = index.groups()
    split = None
    for group in pilot:
        if not group['shadows']:
            continue
        head = group['representative']
        models = {cid: records[cid] for cid in (head, *group['shadows'])}
        plan = select_experiment(
            models, range(1, len(states)), price, vector,
            lambda i: range(len(states[i].items)**group['arity']),
            lambda outputs, choice: outputs[choice])
        if plan['status'] == 'PLANNED':
            values = plan.pop('predictions')
            other = next(cid for cid, value in values.items() if value != values[head])
            split = dict(plan, arity=group['arity'], representative=head, separated=[head, other],
                         predictions=[dict(id=cid, value=v) for cid, v in values.items()])
            observe(plan['design'])
            break
    for i in range(1, len(states)):
        if split is None or i != split['design']:
            observe(i)
    return dict(scope='sampled', deferred=len(concepts) - len(pilot), pilot_groups=pilot,
                split=split, final_groups=index.groups())
