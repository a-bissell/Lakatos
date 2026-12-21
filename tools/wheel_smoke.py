"""Build from a temporary source copy and test outside the checkout."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import venv

ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        if ROOT in work.parents or ROOT == work:
            raise SystemExit('Use a temporary directory outside the repository')
        src = work / 'src'
        shutil.copytree(ROOT / 'lakatos', src / 'lakatos',
                        ignore=shutil.ignore_patterns('__pycache__'))
        for name in ('README.md', 'pyproject.toml'):
            shutil.copyfile(ROOT / name, src / name)
        subprocess.run([sys.executable, '-m', 'pip', 'wheel', '--no-deps', str(src)],
                       cwd=work, check=True)
        wheel, = work.glob('lakatos-*.whl')
        venv.create(work / 'env', with_pip=True)
        py = work / 'env' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')

        def run(*args):
            return subprocess.check_output([str(py), '-I', '-X', 'utf8', *args],
                                           cwd=work, encoding='utf8')

        print(run('-m', 'pip', 'install', '--no-index', str(wheel)))
        run('-c', """
import importlib.util, sys, pathlib, lakatos
from lakatos import *
from lakatos.discovery.language import Relation, evaluate, parse
from lakatos.discovery.search import Limits, discover
from lakatos.discovery.macros import verify_promotion
from lakatos.discovery.inquiry import inquire
from lakatos.discovery.representation_search import search
from lakatos.discovery.campaign_store import Store
assert pathlib.Path(sys.argv[1]) not in map(pathlib.Path, sys.path)
assert pathlib.Path(sys.prefix) in pathlib.Path(lakatos.__file__).parents
assert importlib.util.find_spec('sympy') is None
assert importlib.util.find_spec('domains') is None
assert importlib.util.find_spec('public_relations') is None
raw = {'items': ['a', 'b'], 'relation': [['b', 'a']]}
assert evaluate(parse('["count",["items"]]', 0), Relation.from_data(raw)) == 2
assert list(discover([raw], Limits(cost=2)))[-1]['event'] == 'complete'
events = list(discover([raw], Limits(), strategy='optimized'))
assert events[-1]['event'] == 'complete' and events[-1]['stats']['merged'] > 0
rows = [e for e in events if e['event'] == 'concept']
assert verify_promotion(events[-1]['promotions'][0], rows, [Relation.from_data(raw)],
                        10, 6, 100000) == 2
batch = [dict(before=raw, action=[], after=raw)] * 8
limits = dict(cost=7, depth=6, candidates=100, queries=8, steps=1000,
              pilot=4, rounds=5, guards=2, max_period=2)
trace = inquire(batch, limits, 'agenda', 17)
assert trace[-1]['event'] == 'complete' and trace[-1]['stats']['queries'] == 8
assert all(e['scope'] == 'sampled' for e in trace if e['event'] == 'promotion')
tokens = list('abcdefghi')
limits = dict(cost=32, depth=8, steps=4096, candidates=10000, queries=100,
              max_literal=3, max_offset=2, max_iterations=32, max_horizon=32)
results = search([dict(before=tokens, after=tokens[::-1])], limits)
assert results[-1]['event'] == 'complete' and results[-1]['stats']['queries'] == len(tokens)
assert results[-1]['question'] is None
db = pathlib.Path('wheel.db')
job = dict(id='sample')
with Store.create(db, dict(plan=[job], stored_bytes=1 << 20)) as store:
    store.append(job, results[-1], {})
    checkpoint = store.digest
with Store.open(db) as store:
    assert store.count == 1 and store.digest == checkpoint
    assert store.read('sample') == results[-1]
""", str(ROOT))
        report = run('-m', 'lakatos')
        print(report)
        if ('LAKATOS LEDGERS PASS' not in report or report.count('SKIP') != 1
                or 'lakatos.proof_kernel  SKIP (sympy not installed' not in report
                or 'FAIL' in report):
            raise SystemExit('Unexpected plain wheel ledger')
        module = run('-m', 'lakatos', 'refuter')
        print(module)
        if 'lakatos/refuter.py unit checks: PASS' not in module or 'FAIL' in module:
            raise SystemExit('Missing refuter verdict')
        print('WHEEL PASS')


if __name__ == '__main__':
    main()
