import os
import sys

import pytest

from tools.discovery_process import run_limited


def run(tmp_path, code, **limits):
    options = dict(seconds=5, memory_mib=64, output_bytes=4096)
    options.update(limits)
    return run_limited([sys.executable, '-I', '-S', '-c', code], cwd=tmp_path,
                       env=os.environ.copy(), stdin=b'payload', **options)


def test_exact_cap_and_exit_code(tmp_path):
    result = run(tmp_path, 'import sys; sys.stdout.buffer.write(sys.stdin.buffer.read()); '
                 'sys.stderr.buffer.write(b"error"); sys.exit(3)', output_bytes=12)
    assert result.returncode == 3 and result.stopped is None
    assert (result.stdout, result.stderr) == (b'payload', b'error')
    assert result.elapsed > 0 and result.peak_bytes > 0


@pytest.mark.parametrize('stream', ['stdout', 'stderr'])
def test_output_cap(tmp_path, stream):
    result = run(tmp_path, f'import sys; sys.{stream}.buffer.write(b"x" * 1000000)')
    assert result.stopped == 'stored_bytes'
    assert result.stdout + result.stderr == b'x' * 4096


def test_deadline(tmp_path):
    result = run(tmp_path, 'import time; time.sleep(10)', seconds=0.2)
    assert result.stopped == 'wall_time'
    assert result.elapsed < 5


def test_allocation_denied(tmp_path):
    result = run(tmp_path, 'x = bytearray(128 << 20)')
    assert result.returncode and result.stopped == 'memory'


@pytest.mark.parametrize('limits', [dict(seconds=float('nan')), dict(memory_mib=0),
                                    dict(output_bytes=-1)])
def test_invalid_bounds(tmp_path, limits):
    with pytest.raises(ValueError):
        run(tmp_path, 'pass', **limits)
