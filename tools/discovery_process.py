"""Bound a trusted, single-worker Python command in the public harness.

Windows charges committed memory to a job (including the venv launcher).
Linux limits address space and reports peak resident bytes via wait4. The
metrics are intentionally host metadata and are not comparable across OSes.
The POSIX launcher requires a single-threaded supervisor. It relies on
the audited workers to avoid spawning additional processes.
"""
from dataclasses import dataclass
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
from typing import Optional


@dataclass(frozen=True)
class Result:
    returncode: int
    stdout: bytes
    stderr: bytes
    elapsed: float
    peak_bytes: Optional[int]
    stopped: Optional[str]


if os.name == 'nt':
    import ctypes as ct
    from ctypes import wintypes as win

    kernel = ct.WinDLL('kernel32', use_last_error=True)
    kernel.CreateJobObjectW.restype = win.HANDLE
    # Popen closes the primary thread handle, so ResumeThread is unavailable.
    # Resolve the native call before creating any suspended child.
    resume_process = ct.WinDLL('ntdll').NtResumeProcess

    class _JobLimits(ct.Structure):
        """JOBOBJECT_EXTENDED_LIMIT_INFORMATION, including the two inlines."""
        _fields_ = [
            ('cpu', ct.c_int64 * 2), ('flags', win.DWORD),
            ('working_set', ct.c_size_t * 2), ('active', win.DWORD),
            ('affinity', ct.c_size_t), ('priority', win.DWORD),
            ('scheduling', win.DWORD), ('io', ct.c_uint64 * 6),
            ('process_bytes', ct.c_size_t), ('job_bytes', ct.c_size_t),
            ('process_peak', ct.c_size_t), ('peak', ct.c_size_t),
        ]

    def _start_worker(process, limit):
        # JobMemoryLimit | KillOnJobClose. Assign before Python starts,
        # including when the first executable is a Windows venv redirector.
        info = _JobLimits(flags=0x200 | 0x2000, job_bytes=limit)
        job = win.HANDLE(kernel.CreateJobObjectW(None, None))
        if not job:
            raise ct.WinError(ct.get_last_error())
        try:
            handle = win.HANDLE(int(process._handle))
            if not (kernel.SetInformationJobObject(job, 9, ct.byref(info), ct.sizeof(info))
                    and kernel.AssignProcessToJobObject(job, handle)):
                raise ct.WinError(ct.get_last_error())
            if resume_process(handle) != 0:
                raise RuntimeError('Could not resume bounded worker')
            return job
        except BaseException:
            kernel.CloseHandle(job)
            raise

    def _peak(job):
        info = _JobLimits()
        if kernel.QueryInformationJobObject(job, 9, ct.byref(info), ct.sizeof(info), None):
            return info.peak
        return None

else:
    import resource

    def _address_limit(limit):
        _, hard = resource.getrlimit(resource.RLIMIT_AS)
        if hard != resource.RLIM_INFINITY:
            limit = min(limit, hard)
        resource.setrlimit(resource.RLIMIT_AS, (limit, limit))


def run_limited(command: list[str], *, cwd: Path, env: dict, stdin: bytes,
                seconds: float, memory_mib: int, output_bytes: int) -> Result:
    """Capture at most output_bytes combined, never buffering unbounded pipes."""
    if (not math.isfinite(seconds) or seconds <= 0 or type(memory_mib) is not int
            or memory_mib <= 0 or type(output_bytes) is not int or output_bytes < 0):
        raise ValueError('Invalid process bounds')
    limit = memory_mib << 20
    options = ({'creationflags': 0x4} if os.name == 'nt'  # CREATE_SUSPENDED
               else {'preexec_fn': lambda: _address_limit(limit)})
    started = time.monotonic()
    deadline = started + seconds
    stopped = peak = job = None
    out, err = bytearray(), bytearray()
    full = threading.Event()
    lock = threading.Lock()

    def drain(stream, target):
        while chunk := stream.read1(65536):
            with lock:
                remaining = output_bytes - len(out) - len(err)
                target.extend(chunk[:remaining])
                if len(chunk) > remaining:
                    full.set()
                    return

    # Spool the known input so an unresponsive worker cannot block a write
    # in the supervisor. The file is closed and discarded at process exit.
    with tempfile.TemporaryFile() as source:
        source.write(stdin)
        source.seek(0)
        with subprocess.Popen(command, cwd=cwd, env=env, stdin=source,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              **options) as worker:
            try:
                if os.name == 'nt':
                    job = _start_worker(worker, limit)
                readers = [threading.Thread(target=drain, args=(pipe, data))
                           for pipe, data in ((worker.stdout, out), (worker.stderr, err))]
                for thread in readers:
                    thread.start()
                while True:
                    if os.name == 'nt':
                        if worker.poll() is not None:
                            break
                    else:
                        pid, status, usage = os.wait4(worker.pid, os.WNOHANG)
                        if pid:
                            worker.returncode = os.waitstatus_to_exitcode(status)
                            peak = usage.ru_maxrss * (1 if sys.platform == 'darwin' else 1024)
                            break
                    remaining = deadline - time.monotonic()
                    if remaining <= 0 or full.is_set():
                        stopped = 'stored_bytes' if full.is_set() else 'wall_time'
                        worker.kill()
                        worker.wait()
                        break
                    full.wait(min(remaining, 0.01))
                if job:
                    peak = _peak(job)
                    # Windows may include a denied allocation in the high
                    # water mark. Never publish that as measured consumption.
                    if peak is not None and peak > limit:
                        stopped, peak = 'memory', None
            finally:
                if job:
                    kernel.CloseHandle(job)
                if worker.returncode is None:
                    worker.kill()
            for thread in readers:
                thread.join()
    if full.is_set():
        stopped = 'stored_bytes'
    elif not stopped and worker.returncode and (
            b'MemoryError' in err or b'Cannot allocate memory' in err or
            worker.returncode in (97, 0xC0000017, 0xC000012D)):
        stopped = 'memory'
    return Result(worker.returncode, bytes(out), bytes(err),
                  time.monotonic() - started, peak, stopped)
