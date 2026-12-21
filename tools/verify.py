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
JOBS = {
    'wheel': [[*PY, 'tools/wheel_smoke.py']],
    'fast': [[*PY, '-m', 'pytest', '-q'], LEDGER],
    'windows': [[*PY, '-m', 'pytest', '-q'],
                [*LEDGER, '--only', '^(domains/|lakatos )']],
    'replay': [[*LEDGER, '--slow', '--only',
                '^(clique discovery replay|held-out clique validation)$']],
    'full': [[*PY, '-m', 'pytest', '-q'], [*LEDGER, '--slow'],
             [*PY, '-S', 'paper/round2-check.py'], [*PY, '-S', 'paper/round2_test.py']],
    'proof': [['lake', 'build'], ['lake', 'env', 'lean', 'Information.lean'],
              [*PY, '-S', 'paper/check_lean.py']],
}
for job in ('replay', 'full'):
    JOBS[job].extend([*PY, script] for script in (
        'clique_review.py', 'information_certificate.py',
        'information_adversarial.py'))
    JOBS[job].append([*PY, 'formal/generate.py', '--check'])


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
    for command in JOBS[job]:
        start = time.monotonic()
        print('Running', *command, flush=True)
        cwd = ROOT / 'formal' if command[0] == 'lake' else ROOT
        result = subprocess.run(command, cwd=cwd, env=dict(os.environ, PYTHONUTF8='1'))
        print(f'exit {result.returncode} in {time.monotonic()-start:.1f}s', flush=True)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == '__main__':
    sys.exit(main())
