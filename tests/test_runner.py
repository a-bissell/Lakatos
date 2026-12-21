import subprocess
import sys

import pytest

import check_all as runner


def child(code):
    return runner.C('control', [sys.executable, '-c', 'import sys; ' + code], r'\bPASS\b')


@pytest.mark.parametrize('code,reason', [
    ("print('PASS')", None),
    ("print('PASS'); sys.exit(7)", 'exit 7'),
    ("print('done')", 'no verdict'),
    ("print('PASS', file=sys.stderr)", 'no verdict'),
    ("print('PASS'); print('FAIL')", 'forbidden marker'),
    ("print('PASS'); print('FAILED', file=sys.stderr)", 'forbidden marker'),
])
def test_child(code, reason):
    result = runner.run(child(code))
    assert result['ok'] == (reason is None)
    if reason:
        assert result['why'].startswith(reason)


@pytest.mark.parametrize('message,ok', [
    ('law FAIL (predicted FAIL)', True),
    ('FAIL over 100 cases', False),
    ('REFUTED', False),
])
def test_frontier(message, ok):
    check = next(c for c in runner.CHECKS if c['name'].startswith('tricks/t22_'))
    code = f"print('GENERAL-b LAW VERIFIED'); print({message!r})"
    assert runner.run(dict(check, argv=child(code)['argv']))['ok'] is ok


def test_timeout():
    result = runner.run(child("print('PASS', flush=True); print('detail', file=sys.stderr, "
                              "flush=True); import time; time.sleep(30)"), timeout=2)
    assert not result['ok'] and result['why'].startswith('timeout')
    assert all(token in result['out'] for token in ('PASS', 'detail', '[TIMEOUT]'))


def test_parent(monkeypatch):
    monkeypatch.setattr(runner, 'CHECKS', [child("print('PASS')"), child("sys.exit(4)")])
    monkeypatch.setattr(sys, 'argv', ['check_all.py', '-j', '2'])
    assert runner.main() == 1


@pytest.mark.parametrize('args,status,message', [
    (['--only', '['], 2, 'invalid selector'),
    (['--only', '^absent$'], 2, 'no checks selected'),
    (['-j', '0'], 2, 'jobs must be positive'),
    (['--only', '^domains/cards', '-j', '1'], 0, 'CHECK ALL PASS (1/1'),
])
def test_cli(args, status, message):
    p = subprocess.run([sys.executable, 'check_all.py', *args], capture_output=True)
    assert p.returncode == status and message.encode() in p.stdout + p.stderr


@pytest.mark.parametrize('args', [['check_all.py'], ['-m', 'lakatos'],
                                  ['-m', 'lakatos.oracle'], ['-S', 'paper/round2_test.py']])
def test_optimized(args):
    p = subprocess.run([sys.executable, '-O', *args], capture_output=True)
    assert p.returncode and b'require assertions' in p.stderr


def test_inventory():
    assert sum(not c['slow'] for c in runner.CHECKS) >= 52
    assert sum(c['slow'] for c in runner.CHECKS) >= 11
    assert {f't{i}' for i in range(2, 28)} <= {
        runner._trick_key(name) for name in runner._TRICK_FILES}


def test_required_proof_cannot_skip():
    check = dict(runner.CHECKS[0], argv=child(
        "print('proof_kernel SKIP'); print('LAKATOS LEDGERS PASS')")['argv'])
    assert runner.run(check)['why'].startswith('forbidden marker')


def test_broken_optional_dependency(monkeypatch, capsys):
    from lakatos import __main__ as cli

    def broken(name):
        if name == 'lakatos.proof_kernel':
            raise ModuleNotFoundError('sympy backend broken', name='sympy.backend')

    monkeypatch.setattr(cli.importlib, 'import_module', broken)
    assert not cli.run_all()
    assert 'FAIL' in capsys.readouterr().out


@pytest.mark.parametrize('code', [
    'pass',
    "print('DONE', file=sys.stderr)",
    "print('DONE'); print('FAIL', file=sys.stderr)",
    "print('DONE'); sys.exit(1)",
])
def test_job_rejects_false_pass(code):
    from tools.verify import checked
    assert checked(child(code)['argv'], '^DONE$') != 0
