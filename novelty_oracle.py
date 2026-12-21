"""novelty_oracle.py — a rediscovery FILTER, not a novelty certifier.

It answers one question honestly: "is this candidate's BEHAVIOR one of five
known families?" It matches on the permutation a procedure induces (or, for
Gilbreath, the invariant it preserves) — never on what the code looks like, so
a Gergonne procedure dressed up as something new is still caught.

Two errors, handled asymmetrically (this is the whole point):
  * false NOVEL  (miss a rediscovery)  -> recoverable: refuter/lit-search catch it later
  * false KNOWN  (kill a real result)  -> INVISIBLE & catastrophic
So: recognizers ABSTAIN when unsure rather than declare KNOWN, and every match is
LOGGED with a witness (log-and-suppress) so a false KNOWN is auditable, not lost.

Verdicts:
  MATCHED(family, confidence=exact, witness)   -> suppressed (logged)
  NOT_MATCHED(5 families)                       -> routed onward (not "novel")
  ABSTAIN(reason)                               -> routed onward + surfaced for review
"""
from collections import deque
from deck_sim import (deal_into_piles, gather_position, deal_pile,
                      riffle_merge, down_under_survivor)
# The asymmetric-error POLICY and its audit log live in lakatos.oracle
# (FRAMEWORK.md step 2); this module supplies the card family recognizers and
# the per-candidate RecognizerSet. SuppressedLog is re-exported for callers.
from lakatos.oracle import SuppressedLog, RecognizerSet, classify as _classify


# ---- behavioral signatures (what a family DOES to positions) -----------------

def perm_of(op, N):
    """The permutation an op induces: out[i] = original index now at position i."""
    return tuple(op(list(range(N))))


def gergonne_round_perms(N, b):
    """Every permutation a single Gergonne round with b piles can induce:
    deal into b piles by residue, then reassemble piles as contiguous blocks in
    some order (which pile is the pivot, how many go on top)."""
    piles = deal_into_piles(list(range(N)), b)
    out = set()
    for j in range(b):
        for above in range(b):
            out.add(tuple(gather_position(piles, j, above)))
    return out


def faro_perms(N):
    """Out- and in-faro (perfect interleave). Empty if N is odd."""
    if N % 2:
        return set()
    h = N // 2
    out = [0] * N
    inn = [0] * N
    for k in range(h):
        out[2 * k], out[2 * k + 1] = k, h + k
        inn[2 * k], inn[2 * k + 1] = h + k, k
    return {tuple(out), tuple(inn)}


def down_under_elim_perm(N):
    """Order positions leave in a down-under deal (down=table), survivor last.
    This is the Josephus(k=2, first eliminated) signature."""
    q = deque(range(N))
    order = []
    down = True
    while q:
        c = q.popleft()
        if down:
            order.append(c)
        else:
            q.append(c)
        down = not down
    return tuple(order)


# ---- the oracle --------------------------------------------------------------

class Candidate:
    """Behavior, not code. permutation-kind emits per-round permutations for
    sampled choices; property-kind emits a shuffle op + an invariant period.

    sample_scope (audit fix): 'exhaustive' declares that sample_choices
    covers every card in the packet for every tested choice combination
    (or that the procedure has no free choices). Anything else is
    'partial', and a signature match on a partial sample ABSTAINS instead
    of suppressing — under-sampling was the one residual false-KNOWN
    vector. The scope is a declaration by the candidate's author; it is
    written into the log so a false declaration is auditable."""
    def __init__(self, name, N, kind, round_perms=None, sample_choices=None,
                 shuffle=None, invariant_k=None, sample_scope='partial',
                 quantity=None, arity=2, transport='fixed', radix=None,
                 invariant_rounds=1):
        self.name, self.N, self.kind = name, N, kind
        self.round_perms = round_perms          # choices -> list[tuple]
        self.sample_choices = sample_choices or []
        self.shuffle = shuffle                  # (deck, choices) -> deck
        self.invariant_k = invariant_k
        self.sample_scope = sample_scope
        # invariant kind (generator v2): quantity(positions_tuple) ->
        # hashable at the reference packet N, its arity, the transport the
        # claim asserts per round, and the op radix (pile count) at N
        self.quantity, self.arity = quantity, arity
        self.transport, self.radix = transport, radix
        # The claimed transport applies once per block of this many rounds.
        self.invariant_rounds = invariant_rounds


def _collect_round_perms(cand):
    perms = []
    for ch in cand.sample_choices:
        perms.extend(cand.round_perms(ch))
    return perms


def _match_gergonne(cand):
    """Exact iff every round-perm (over all sampled choices) is a Gergonne round
    for SOME pile count b (b may vary per round -> mixed-radix still counts)."""
    N = cand.N
    cache = {}
    bases_used = set()
    for pi in _collect_round_perms(cand):
        hit = None
        for b in range(2, N):           # b=1 is identity; skip
            cache.setdefault(b, gergonne_round_perms(N, b))
            if pi in cache[b]:
                hit = b
                break
        if hit is None:
            return None
        bases_used.add(hit)
    return {'family': 'Gergonne', 'confidence': 'exact',
            'witness': f'every round is a deal-into-{sorted(bases_used)}-piles + '
                       f'block-gather permutation'}


def _match_faro(cand):
    fp = faro_perms(cand.N)
    if not fp:
        return None
    for pi in _collect_round_perms(cand):
        if pi not in fp:
            return None
    return {'family': 'Faro', 'confidence': 'exact',
            'witness': 'every round is a perfect out/in interleave'}


def _match_josephus(cand):
    sig = down_under_elim_perm(cand.N)
    perms = _collect_round_perms(cand)
    if perms and all(pi == sig for pi in perms):
        return {'family': 'Josephus', 'confidence': 'exact',
                'witness': 'round permutation is the down-under elimination order'}
    return None


def _blocks_complete(final, k):
    return all({c % k for c in final[i:i + k]} == set(range(k))
               for i in range(0, len(final), k))


def _match_gilbreath(cand):
    """Property recognizer. Exact iff the invariant holds across ALL interleavings
    AND is non-vacuous (a control without the deal-off reversal breaks it)."""
    from itertools import product
    N, k = cand.N, cand.invariant_k
    stack = [i for i in range(N)]           # class = i % k on a cyclic stack
    holds = True
    for pat in product((0, 1), repeat=N):
        m = pat.count(0)
        deck = list(range(N))
        out = cand.shuffle(deck, {'m': m, 'pattern': list(pat)})
        if not _blocks_complete(out, k):
            holds = False
            break
    if not holds:
        return None
    # non-vacuity control: same shuffle WITHOUT reversal must break it
    broke = False
    for pat in product((0, 1), repeat=N):
        m = pat.count(0)
        deck = list(range(N))
        pile, rest = deck[:m], deck[m:]     # no reversal
        out = riffle_merge(pile, rest, list(pat))
        if not _blocks_complete(out, k):
            broke = True
            break
    if not broke:
        return {'family': 'Gilbreath?', 'confidence': 'abstain',
                'witness': 'invariant holds but control did not break it — vacuous?'}
    return {'family': 'Gilbreath', 'confidence': 'exact',
            'witness': f'blocks of {k} preserve all residues; control (no reversal) breaks it'}


def _fixed_placement_F(N, b):
    """F[x][a] = new position of the tracked card at position x under
    'gather with a piles above the pointed pile' (pile = x mod b)."""
    markers = list(range(N))
    F = [[None] * b for _ in range(N)]
    for j in range(b):
        for a in range(b):
            d = gather_position(deal_into_piles(markers, b), j, a)
            for x in range(j, N, b):
                F[x][a] = d.index(x)
    return F


def _match_library_targeting(cand):
    """LIBRARY-AS-KNOWN (engine item 2): is the candidate extensionally an
    instance of the library's general-b targeting family (t18-t23) — i.e.
    does SOME fixed relative-placement vector per named target reproduce
    its whole (start, n) -> final map? Catches procedural disguises
    (including adaptive implementations of fixed-reachable maps, the t15
    lesson from the session-6 audit). Requires choices with 'card' (start
    position) and 'n' (named target); returns None otherwise so
    multi-card and target-free procedures route onward."""
    from itertools import product
    pairs = [(ch, cand.round_perms(ch)) for ch in cand.sample_choices]
    if not pairs or any('n' not in ch or 'card' not in ch
                        for ch, _ in pairs):
        return None
    N = cand.N
    r = len(pairs[0][1])
    if any(len(p) != r for _, p in pairs):
        return None
    b = None
    for cand_b in range(2, min(N, 14)):
        if pairs[0][1][0] in gergonne_round_perms(N, cand_b):
            b = cand_b
            break
    if b is None:
        return None
    gset = gergonne_round_perms(N, b)
    if any(p not in gset for _, perms in pairs for p in perms):
        return None
    if b ** r > 20000:
        return {'family': 'LibraryTargeting', 'confidence': 'abstain',
                'witness': f'rounds are {b}-pile gathers but b^r = {b**r} '
                           f'is too large to certify an extensional match'}
    finals = {}
    for ch, perms in pairs:
        pos = ch['card']
        for p in perms:
            pos = p.index(pos)
        finals.setdefault(ch['n'], {})[ch['card']] = pos
    F = _fixed_placement_F(N, b)
    vectors = {}
    for n, fmap in finals.items():
        hit = None
        for vec in product(range(b), repeat=r):
            ok = True
            for start, final in fmap.items():
                pos = start
                for a in vec:
                    pos = F[pos][a]
                if pos != final:
                    ok = False
                    break
            if ok:
                hit = vec
                break
        if hit is None:
            return None
        vectors[n] = hit
    ex_n, ex_v = next(iter(vectors.items()))
    return {'family': 'LibraryTargeting', 'confidence': 'exact',
            'witness': f'extensionally a fixed-placement {b}-pile targeting '
                       f'instance (library general-b-radix-law family): a '
                       f'fixed vector reproduces the full map for each of '
                       f'{len(vectors)} sampled targets, e.g. n={ex_n} -> '
                       f'{ex_v}'}


def _match_hummer(cand):
    """DECLARED, NOT WIRED (audit fix): Hummer/CATO effects live on card
    ORIENTATION (face-up/face-down parity), and this op vocabulary has no
    orientation primitives, so no candidate here can be a Hummer instance.
    The stub is intentionally NOT in any recognizer list: wiring an
    always-abstain recognizer would convert every NOT_MATCHED into ABSTAIN
    and poison the review queue. It exists so the family's absence is a
    documented decision rather than an omission."""
    return None


# ---- the card RecognizerSets + dispatcher (POLICY lives in lakatos.oracle) ------

_PERM_RECOGNIZERS = (_match_gergonne, _match_faro, _match_josephus,
                     _match_library_targeting)
_PROP_RECOGNIZERS = (_match_gilbreath,)

# Hummer is DECLARED but unwired (see _match_hummer): disclosed in every
# NOT_MATCHED so the family's absence is a documented decision, not an omission.
_HUMMER_NOTE = ("Hummer declared but unimplemented (no orientation ops in "
                "vocabulary)")


# ---- library-as-known: committed invariants (theorem #2) --------------------

def _agreement_set(p, q, b, m):
    return frozenset(i for i in range(m)
                     if (p // b ** i) % b == (q // b ** i) % b)


def _rot(A, m, rounds=1):
    return frozenset((i - rounds) % m for i in A)


_TRANSPORTS = {
    'fixed': lambda v: v,
    'cycle-left': lambda v: v[1:] + v[:1],
    'cycle-right': lambda v: v[-1:] + v[:-1],
    'reverse': lambda v: v[::-1],
}


def _match_library_invariant(cand):
    """Factor through all labeled pair agreement sets at the reference N.
    The pair theorem moves every component simultaneously. A consequence
    must be constant on each class and commute with that action.
    """
    from itertools import combinations, permutations

    if cand.kind != 'invariant' or cand.quantity is None or cand.arity not in (2, 3):
        return None
    b, N = cand.radix, cand.N
    rounds = cand.invariant_rounds
    if type(rounds) is not int or rounds < 1:
        return None
    if not isinstance(b, int) or b < 2 or N < cand.arity:
        return None
    m = 0
    while b ** m < N:
        m += 1
    T = _TRANSPORTS.get(cand.transport)
    if b ** m != N or T is None:
        return None
    pairs = tuple(combinations(range(cand.arity), 2))
    classes = {}
    for count, ps in enumerate(permutations(range(N), cand.arity), 1):
        key = tuple(_agreement_set(ps[i], ps[j], b, m) for i, j in pairs)
        value = cand.quantity(ps)
        if classes.setdefault(key, value) != value:
            return None
    for key, value in classes.items():
        moved = tuple(_rot(A, m, rounds) for A in key)
        if cand.transport != 'fixed' and not isinstance(value, tuple):
            return None
        if moved not in classes or classes[moved] != T(value):
            return None
    label = 'pairs' if cand.arity == 2 else 'triples'
    return {'family': 'LibraryInvariant', 'confidence': 'exact',
            'witness': f"base-{b} pair agreement sets {pairs} determine the "
                       f"quantity on all {count} ordered {label} at N={N}; "
                       f"transport '{cand.transport}' commutes with simultaneous "
                       f"rotation by {rounds} round(s) ({len(classes)} classes)"}


_INV_RECOGNIZERS = (_match_library_invariant,)


def _refine_library(exact):
    """Refinement, not ambiguity: a LibraryTargeting instance is per-round
    Gergonne by construction — the more specific verdict wins."""
    if any(h['family'] == 'LibraryTargeting' for h in exact):
        return [h for h in exact if h['family'] == 'LibraryTargeting']
    return exact


def classify(cand, log):
    """Card dispatcher: pick the RecognizerSet for this candidate's kind and
    hand it to the domain-agnostic policy in lakatos.oracle. Permutation-kind
    candidates match on a SAMPLE (subject to the sampling pin); property-kind
    recognizers enumerate their whole domain internally (pin exempt)."""
    if cand.kind == 'permutation':
        rset = RecognizerSet(
            _PERM_RECOGNIZERS,
            ['Gergonne', 'Faro', 'Josephus', 'LibraryTargeting'],
            sampling_pin=True, refine=_refine_library, note=_HUMMER_NOTE)
    elif cand.kind == 'invariant':
        rset = RecognizerSet(_INV_RECOGNIZERS, ['LibraryInvariant'],
                             sampling_pin=True, note=_HUMMER_NOTE)
    else:
        rset = RecognizerSet(_PROP_RECOGNIZERS, ['Gilbreath'],
                             sampling_pin=False, note=_HUMMER_NOTE)
    return _classify(cand, rset, log)


# ---- demonstration -----------------------------------------------------------

if __name__ == '__main__':
    log = SuppressedLog()

    def show(cand):
        v = classify(cand, log)
        tag = v['verdict']
        extra = v.get('family') or v.get('reason') or v.get('note', '')
        print(f"  {cand.name:<34} -> {tag:<12} {extra}")

    # t15: fixed-code 3-pile 5-round targeting (the drift that fooled us)
    def _round_perm(before, after):
        pos = {c: i for i, c in enumerate(before)}
        return tuple(pos[c] for c in after)

    T15_CODE = {20: [0, 2, 1, 2, 1]}
    def t15_rounds(ch):
        d = list(range(52)); perms = []
        for a in T15_CODE[ch['n']]:
            before = list(d)
            piles = deal_into_piles(d, 3)
            j = next(i for i, p in enumerate(piles) if ch['card'] in p)
            d = gather_position(piles, j, a)
            perms.append(_round_perm(before, d))
        return perms

    t15 = Candidate("t15 (adaptive full-deck ACAAN)", 52, 'permutation',
                    round_perms=t15_rounds,
                    sample_choices=[{'card': c, 'n': 20} for c in range(52)],
                    sample_scope='exhaustive')  # all cards, tested target

    # t8: mixed-radix (4 then 13) targeting
    def t8_rounds(ch):
        d = list(range(52)); perms = []
        for b, a in ((4, ch['p1']), (13, ch['p2'])):
            before = list(d)
            piles = deal_into_piles(d, b)
            j = next(i for i, p in enumerate(piles) if ch['card'] in p)
            d = gather_position(piles, j, a)
            perms.append(tuple(_round_perm(before, d)))
        return perms
    t8 = Candidate("t8 (mixed-radix 4x13 ACAAN)", 52, 'permutation',
                   round_perms=t8_rounds,
                   sample_choices=[{'card': c, 'p1': p1, 'p2': p2}
                                   for c in range(52)
                                   for p1, p2 in ((2, 3), (1, 0))],
                   sample_scope='exhaustive')  # all cards, tested placements

    # a faro round
    faro = Candidate("perfect out-faro", 52, 'permutation',
                     round_perms=lambda ch: [perm_of(
                         lambda d: [d[k // 2] if k % 2 == 0 else d[26 + k // 2]
                                    for k in range(52)], 52)],
                     sample_choices=[{}], sample_scope='exhaustive')

    # a down-under deal (Josephus)
    josephus = Candidate("down-under deal", 16, 'permutation',
                         round_perms=lambda ch: [down_under_elim_perm(16)],
                         sample_choices=[{}], sample_scope='exhaustive')

    # t9 Gilbreath (property kind)
    def gilb_shuffle(deck, ch):
        pile, rest = deal_pile(deck, ch['m'])
        return riffle_merge(pile, rest, ch['pattern'])
    gilb = Candidate("t9 (Gilbreath suit divination)", 8, 'property',
                     shuffle=gilb_shuffle, invariant_k=4)

    # a genuinely-outside procedure: full reversal (turn the packet over)
    reversal = Candidate("full reversal (novel-ish)", 52, 'permutation',
                         round_perms=lambda ch: [perm_of(lambda d: d[::-1], 52)],
                         sample_choices=[{}], sample_scope='exhaustive')

    # a Mongean shuffle: also outside the five
    def mongean(d):
        out = deque()
        for i, c in enumerate(d):
            (out.appendleft if i % 2 == 0 else out.append)(c)
        return list(out)
    monge = Candidate("Mongean shuffle (novel-ish)", 52, 'permutation',
                      round_perms=lambda ch: [perm_of(mongean, 52)],
                      sample_choices=[{}], sample_scope='exhaustive')

    print("VERDICTS")
    for c in (t15, t8, faro, josephus, gilb, reversal, monge):
        show(c)

    print("\nSUPPRESSED LOG:", log.summary())
    print("REVIEW QUEUE (uncertain matches a human should check):")
    for e in log.review_queue():
        print(f"  - {e['name']}: {e['family']} [{e['confidence']}] — {e['witness']}")
    if not log.review_queue():
        print("  (none — all suppressions were exact signature matches)")
