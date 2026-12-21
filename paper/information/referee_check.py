"""Referee cross-check. Independent local equations and an unpruned search."""
from itertools import product, permutations
from functools import lru_cache

trits = range(3)
letters = list(product(trits, repeat=2))
B = (-1, 0)
states = list(product(B, B, (-1, 1), B, B, B, (-1, 0, 1), range(2)))
index = {p:i for i,p in enumerate(states)}
root = 1 << len(states)
stop = [0,0]
# Build upward, using ordinary division to compute all outgoing carries.
edges = [[0]*(len(states)+1) for _ in letters]
for n,(C,D,s,h,j,u,w,e) in enumerate(states):
    if (h,j,u,w)==(0,0,C,D):
        stop[e] |= 1 << n
    for a,b in letters:
        if (a == b) != e:
            continue
        U,L = divmod(a+u,3)
        W,R = divmod(b+w+s,3)
        if L == R:
            continue
        for z,(x,y) in enumerate(letters):
            H,X = divmod(x+h-a,3)
            J,Y = divmod(y+j-b,3)
            higher = (C,D,s,H,J,U,W,X == Y)
            edges[z][index[higher]] |= 1 << n
            if (H,J,U,W)==(C,D,0,0) and X != Y:
                edges[z][-1] |= 1 << n

# Combine the nine output masks in disjoint fields, sharing partial unions.
width = len(states)
field = root-1
block = 24
packed = [sum(edge[i] << (width*z) for z,edge in enumerate(edges))
          for i in range(width+1)]

@lru_cache(65536)
def part(i,bits):
    out = 0
    while bits:
        low = bits & -bits
        out |= packed[i+low.bit_length()-1]
        bits -= low
    return out

flags_for = [(x==y)+2*(x==2)+4*(y==2) for x,y in letters]

def children(v):
    flags,mask = v
    out = 0
    for i in range(0,width+1,block):
        out |= part(i,mask & ((1<<block)-1))
        mask >>= block
    for test in flags_for:
        yield flags & test,out & field
        out >>= width

def passes(v):
    flags,mask = v
    return bool(flags & 6 or (mask & stop[0] and (flags & 1 or mask & stop[1])))

def compare_with_play(k):
    # Positive positions. Inspect every start, including the boundary k=2.
    P = 3**k
    N = 3*(P-1)
    def success(x, y):
        for w in (y-N//2, y+N//2):
            if 0 <= w < 3*P and all(x//3**i%3 != w//3**i%3 for i in range(k+1)):
                return True
        return False
    starts = set(permutations(range(N),2))
    good = {(x,y) for x,y in starts if success(x,y)}
    # Invert each positive gather to take one step back from good pairs.
    moves = [[3*(u%(P-1)) + pi[u//(P-1)] for u in range(N)]
             for pi in permutations(trits)]
    for _ in range(k):
        good = {(m[x],m[y]) for m in moves for x,y in good}
    for x,y in starts:
        mask = root
        for i in range(k,0,-1):
            letter = 3*(x//3**i%3) + y//3**i%3
            mask = list(children((0,mask)))[letter][1]
        if bool(mask & stop[x%3 == y%3]) != ((x,y) in good):
            raise RuntimeError((k,x,y))
    print("Preparation", k, len(good), "of", len(starts), "missing", sorted(starts-good))

compare_with_play(2)
compare_with_play(3)

# Once depth three is reached, collect all descendants to a fixed point.
layer = {(7,root)}
for k in range(1,4):
    layer = {w for v in layer for w in children(v)}
    print(k, len(layer), sum(not passes(v) for v in layer))
seen = set()
while layer:
    if not all(map(passes, layer)):
        raise RuntimeError("terminal failure")
    seen.update(layer)
    layer = {w for v in layer for w in children(v)} - seen
    print("total and new:",len(seen), len(layer), flush=True)

print("Unpruned closure verified")
