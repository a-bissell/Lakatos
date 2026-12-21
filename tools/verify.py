"""Local and CI entry points. Each child retains its original verdict."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, '-X', 'utf8']
LEDGER = [*PY, 'check_all.py']
TESTS = ([*PY, '-m', 'pytest', '-q'], r'\b[1-9]\d* passed\b')
EVIDENCE = [
    ([*PY, 'clique_review.py'], r'^Independently replayed witnesses 120$'),
    ([*PY, 'information_certificate.py'], r'^PASS: 1127 nodes, 729 base cases, 10143 transitions$'),
    ([*PY, 'information_adversarial.py'], r'^Incomplete and corrupt covers rejected$'),
    ([*PY, 'formal/generate.py', '--check'], r'^Certificate matches$'),
]
JOBS = {
    'wheel': [([*PY, 'tools/wheel_smoke.py'], r'^WHEEL PASS$')],
    'fast': [TESTS, (LEDGER, r'^CHECK ALL PASS \(52/52,')],
    'windows': [TESTS, ([*LEDGER, '--only', '^(domains/|lakatos )'],
                        r'^CHECK ALL PASS \(4/4,')],
    'replay': [([*LEDGER, '--slow', '--only',
                 '^(clique discovery replay|held-out clique validation)$'],
                r'^CHECK ALL PASS \(2/2,'), *EVIDENCE],
    'full': [
        TESTS, ([*LEDGER, '--slow'], r'^CHECK ALL PASS \(63/63,'),
        ([*PY, '-S', 'paper/adversarial.py'], r'48620 multisets, ADVERSARIAL PASS$'),
        ([*PY, '-S', 'paper/round2-check.py'], r'^437894 graph/gain pairs: signed saturation PASS$'),
        ([*PY, '-S', 'paper/round2_test.py'], r'^7 2097152 229664 3$'),
        *EVIDENCE,
    ],
    'proof': [
        (['lake', 'build'], r'Build completed successfully'),
        (['lake', 'env', 'lean', 'Audit.lean'], r'Audited 12 card theorem dependencies$'),
        (['lake', 'env', 'lean', 'Information.lean'],
         r"^'Penalty.sharpFamily' depends on axioms: \[propext, Classical.choice, Quot.sound\]$"),
        ([*PY, '-S', 'paper/check_lean.py'], r'^THEOREM 3 LEAN PASS$'),
    ],
}


def checked(command, required):
    cwd = ROOT / 'formal' if command[0] == 'lake' else ROOT
    result = subprocess.run(command, cwd=cwd, env=dict(os.environ, PYTHONUTF8='1'),
                            capture_output=True, encoding='utf8', errors='replace')
    print(result.stdout, end='')
    print(result.stderr, end='', file=sys.stderr)
    if result.returncode:
        return result.returncode
    if re.search(r'\bFAIL(?:ED)?\b', result.stdout + '\n' + result.stderr):
        print('Child reported failure', file=sys.stderr)
        return 1
    if not re.search(required, result.stdout, re.M):
        print(f'Missing completion evidence /{required}/', file=sys.stderr)
        return 1
    return 0


def audit_sources():
    runner = (ROOT / 'paper/check_lean.py').read_text(encoding='utf8')
    version = re.search(r"^VERSION = '([^']+)'", runner, re.M).group(1)
    pin = (ROOT / 'formal/lean-toolchain').read_text().strip()
    if pin != 'leanprover/lean4:v' + version:
        raise SystemExit('Lean pins disagree')
    actual = subprocess.check_output(['lake', 'env', 'lean', '--version'],
                                     cwd=ROOT / 'formal', encoding='utf8')
    print(actual)
    if f'version {version},' not in actual:
        raise SystemExit('Incorrect Lean version')
    for folder in ('formal', 'paper'):
        for path in (ROOT / folder).glob('*.lean'):
            if re.search(r'\b(sorry|admit|native_decide)\b|^\s*axiom\b',
                         path.read_text(encoding='utf8'), re.M):
                raise SystemExit(f'Inspect proof placeholder or assumption in {path}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('job', choices=JOBS)
    job = parser.parse_args().job
    if not __debug__:
        parser.error('verification requires assertions')
    if job == 'proof':
        audit_sources()
    for command, required in JOBS[job]:
        start = time.monotonic()
        print('Running', *command, flush=True)
        status = checked(command, required)
        print(f'exit {status} in {time.monotonic()-start:.1f}s', flush=True)
        if status:
            return status
    return 0


if __name__ == '__main__':
    sys.exit(main())
