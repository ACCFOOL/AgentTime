"""Guest-only process containment for one supervised SDK worker.

Windows: non-breakaway Job Object, assigned before releasing the worker gate.
Linux: a dedicated supervisor becomes a subreaper, including orphaned/setsid tools.
This is lifecycle containment, not a security boundary against a malicious guest.
"""

import ctypes
import os
import signal
import time
from pathlib import Path


class LinuxScope:
    def __init__(self):
        libc = ctypes.CDLL(None, use_errno=True)
        if libc.prctl(36, 1, 0, 0, 0) != 0:  # PR_SET_CHILD_SUBREAPER
            raise OSError(ctypes.get_errno(), "subreaper setup failed")

    def attach(self, process):
        pass  # Parent is already the subreaper before Popen.

    def children(self):
        # Includes every thread's direct children; adopted orphans are included.
        found = set()
        for entry in Path("/proc/self/task").glob("*/children"):
            try:
                found.update(int(pid) for pid in entry.read_text().split())
            except FileNotFoundError:
                continue
        return found

    def stop(self, process, timeout=10):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for pid in self.children():
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            # Let Popen collect its own child first.
            process.poll()
            while True:
                try:
                    pid, _status = os.waitpid(-1, os.WNOHANG)
                    if pid == 0:
                        break
                except ChildProcessError:
                    break
            if not self.children():
                return True
            time.sleep(0.02)
        return False

    def close(self):
        pass


class WindowsScope:
    def __init__(self):
        from ctypes import wintypes as w

        class Basic(ctypes.Structure):
            _fields_ = [
                ("process_time", ctypes.c_longlong),
                ("job_time", ctypes.c_longlong),
                ("flags", w.DWORD),
                ("min_ws", ctypes.c_size_t),
                ("max_ws", ctypes.c_size_t),
                ("active_limit", w.DWORD),
                ("affinity", ctypes.c_size_t),
                ("priority", w.DWORD),
                ("scheduling", w.DWORD),
            ]

        class IO(ctypes.Structure):
            _fields_ = [
                (name, ctypes.c_ulonglong)
                for name in (
                    "read_ops",
                    "write_ops",
                    "other_ops",
                    "read",
                    "write",
                    "other",
                )
            ]

        class Extended(ctypes.Structure):
            _fields_ = [
                ("basic", Basic),
                ("io", IO),
                ("process_memory", ctypes.c_size_t),
                ("job_memory", ctypes.c_size_t),
                ("peak_process", ctypes.c_size_t),
                ("peak_job", ctypes.c_size_t),
            ]

        class Accounting(ctypes.Structure):
            _fields_ = [
                (name, ctypes.c_longlong)
                for name in ("user", "kernel", "period_user", "period_kernel")
            ] + [
                (name, w.DWORD) for name in ("faults", "total", "active", "terminated")
            ]

        self.accounting = Accounting
        # These APIs exist only on Windows; this class is never selected on Linux.
        self.win_error = getattr(ctypes, "WinError")  # noqa: B009 -- Windows-only dynamic API
        self.last_error = getattr(ctypes, "get_last_error")  # noqa: B009
        self.api = getattr(ctypes, "WinDLL")("kernel32", use_last_error=True)  # noqa: B009
        for name, args, result in (
            ("CreateJobObjectW", [ctypes.c_void_p, w.LPCWSTR], w.HANDLE),
            (
                "SetInformationJobObject",
                [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD],
                w.BOOL,
            ),
            ("AssignProcessToJobObject", [w.HANDLE, w.HANDLE], w.BOOL),
            ("TerminateJobObject", [w.HANDLE, w.UINT], w.BOOL),
            (
                "QueryInformationJobObject",
                [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.c_void_p],
                w.BOOL,
            ),
            ("CloseHandle", [w.HANDLE], w.BOOL),
        ):
            fn = getattr(self.api, name)
            fn.argtypes, fn.restype = args, result
        self.handle = self.api.CreateJobObjectW(None, None)
        if not self.handle:
            raise self.win_error(self.last_error())
        limits = Extended()
        limits.basic.flags = 0x2000  # KILL_ON_JOB_CLOSE; no breakaway flags
        if not self.api.SetInformationJobObject(
            self.handle, 9, ctypes.byref(limits), ctypes.sizeof(limits)
        ):
            self.close()
            raise self.win_error(self.last_error())

    def attach(self, process):
        if not self.api.AssignProcessToJobObject(self.handle, int(process._handle)):
            raise self.win_error(self.last_error())

    def stop(self, process, timeout=10):
        if not self.api.TerminateJobObject(self.handle, 124):
            raise self.win_error(self.last_error())
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            info = self.accounting()
            if not self.api.QueryInformationJobObject(
                self.handle, 1, ctypes.byref(info), ctypes.sizeof(info), None
            ):
                raise self.win_error(self.last_error())
            if info.active == 0:
                process.wait(timeout=1)
                return True
            time.sleep(0.02)
        return False

    def close(self):
        if self.handle:
            self.api.CloseHandle(self.handle)
            self.handle = None


def make_scope():
    if os.name == "nt":
        return WindowsScope()
    if os.name == "posix" and Path("/proc/self/task").is_dir():
        return LinuxScope()
    raise RuntimeError("Only Windows and Linux guests are supported")
