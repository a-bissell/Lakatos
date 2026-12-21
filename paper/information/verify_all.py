"""Check the manuscript computations (Python only). Python 3.9+."""
import argparse
import ast
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
LAYERS = (9, 81, 539, 1191, 1320, 1413, 1163, 1058, 751, 794, 718, 788, 718)
CURVES = {39: (7, 8, 9, 10, 10), 13: (8, 9, 10, 11, 11), 22: (8, 9, 9, 10, 10)}
GAPS = [(1, 168), (2, 750), (3, 720)]
def require(test, reason):
    if not test:
        raise ValueError(reason)


# Run the real Appendix A program in a bounded child. Its final sets are
# retained by runpy. A private copy of the transition function's globals
# restricts ONLY the loop over candidate ranks in the regression test.
WITNESS = r"""
import runpy, types
data = runpy.run_path('check.py', run_name='__main__')
assert data['layer'] == data['saved'] and data['n'] == 13
below = data['below']
ranks = (0, 1, 2)
x, y = 0, 27
u, v = x, y
places = [(u, v)]
for rank in ranks:
    assert u % 3 == v % 3
    u, v = 26*rank + u//3, 26*rank + v//3
    places.append((u, v))
assert places == [(0,27),(0,9),(26,29),(60,61)]
assert (77-x,77-y) == (77,50)
sign = -1
w = v + sign*39
def digit(z,i):
    return z // 3**i % 3
def subtract(z):
    h = [None,0]
    for i,a in enumerate(ranks,1):
        raw = digit(z,i)-a+h[i]
        h.append(raw//3)
    return h,raw
h,c = subtract(x)
j,d = subtract(y)
def add(raw,shift):
    carry,low = divmod(raw,3)
    carries = [None,carry]
    trits = [low]
    for a in ranks:
        carry,trit = divmod(a+carry+shift,3)
        carries.append(carry)
        trits.append(trit)
    assert carry == 0
    return carries,trits
al,L = add(c,0)
be,R = add(d,sign)
assert u==60 and w==22
assert L[::-1]==[2,0,2,0] and R[::-1]==[0,2,1,1]
assert all(i != j for i,j in zip(L,R))
states = []
prev = None
for i in (3,2,1):
    a = ranks[i-1]
    letter = (digit(x,i),digit(y,i))
    state = (c//3,d//3,sign,h[i],j[i],al[i],be[i],True)
    assert state in below(prev,*letter)
    fn = below.__wrapped__
    restricted = types.FunctionType(fn.__code__,dict(fn.__globals__,digits=((a,a),)))
    assert state in restricted(prev,*letter)
    states.append(state)
    prev = state
assert states == [(-1,-1,-1,-1,-1,0,-1,True),(-1,-1,-1,0,0,-1,-1,True),
                  (-1,-1,-1,0,0,-1,-1,True)]
def end(s,bit):
    C,D,sign,h,j,u,w,E = s
    return h==j==0 and u==C and w==D and E==bit
bit = x%3 == y%3
assert bit and end(prev,bit) and not end(prev,not bit)
print("Full closure and rank-restricted diagram path checked")
"""

MEMORY = r"""
import runpy,sys
data = runpy.run_path("referee_check.py",run_name="__main__")
print("Loop measurement",len(data["seen"]),len(data["layer"]))
try:
    if sys.platform == "win32":
        import ctypes as c
        class Counters(c.Structure):
            _fields_ = [("cb",c.c_uint32),("faults",c.c_uint32),("peak",c.c_size_t),
                        ("rest",c.c_size_t*7)]
        x = Counters()
        x.cb = c.sizeof(x)
        if not c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(-1),c.byref(x),x.cb):
            raise OSError("GetProcessMemoryInfo")
        print("Peak working set (bytes)",x.peak)
    else:
        import resource
        print("Peak RSS (platform units)",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
except (ImportError,OSError,AttributeError) as e:
    print("Memory unavailable",e)
"""


def job(label, args, timeout, cwd=ROOT, source=None):
    start = time.monotonic()
    print("Running", label, flush=True)
    result = subprocess.run(args, cwd=cwd, timeout=timeout, input=source,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            encoding="utf8", errors="replace", env=dict(os.environ, PYTHONUTF8="1"))
    print(f"{label} exited {result.returncode} in {time.monotonic()-start:.2f}s", flush=True)
    require(result.returncode == 0, label + "\n" + result.stdout[-2000:])
    return result.stdout.strip()


def python_checks(args):
    py = [sys.executable, "-I", "-B"]
    out = job("check.py and diagram", py+["-c", WITNESS], args.timeout)
    lines = out.splitlines()
    require(lines == [f"{i} {n}" for i,n in enumerate(LAYERS,1)] +
            ["verified","Full closure and rank-restricted diagram path checked"],
            "Layer cardinality or witness mismatch\n" + out)
    print("13 layers, full sets 11 = 13, three diagram ranks and both low-bit tests verified")
    out = job("examples.py", py+["examples.py"], args.timeout)
    rows = [(int(b), tuple(ast.literal_eval(row))) for b,row in
            (line.split(" ",1) for line in out.splitlines())]
    require(rows == list(CURVES.items()), "Incorrect example curves\n" + out)
    print(out)
    if not args.exhaustive:
        return
    out = job("referee_v3.py", py+["referee_v3.py"], args.timeout)
    lines = out.splitlines()
    for b,row in CURVES.items():
        require(f"(0, {b}) {row}" in lines, "Forward curve mismatch")
    require("All targets 6006 eligible 1638" in lines and
            f"Eligible gaps {GAPS}" in lines, "Target count or gap mismatch\n" + out)
    print(out)
    out = job("referee_check.py", py+["-c", MEMORY], args.timeout)
    lines = out.splitlines()
    require("3 722 0" in lines and "total and new: 1949211 0" in lines and
            "Loop measurement 1949211 0" in lines and "Unpruned closure verified" in lines,
            "Unpruned closure mismatch\n" + out[-500:])
    print("\n".join(lines[-4:]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exhaustive",action="store_true",help="also run both referee scripts")
    parser.add_argument("--timeout",type=int,default=1200,help="seconds per command (default 1200)")
    args = parser.parse_args()
    start = time.monotonic()
    try:
        require(__debug__ and sys.flags.optimize == 0, "Assertions must be enabled")
        require(sys.version_info >= (3,9), "Python 3.9+ required")
        require(args.timeout > 0, "Timeout must be positive")
        python_checks(args)
    except FileNotFoundError as e:
        print("BLOCKED: missing file or executable",e,file=sys.stderr)
        return 2
    except (ValueError, OSError, subprocess.SubprocessError, IndexError, SyntaxError) as e:
        print("FAIL:",e,file=sys.stderr)
        return 1
    print("Exhaustive" if args.exhaustive else "Standard",
          f"Python verification succeeded in {time.monotonic()-start:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
