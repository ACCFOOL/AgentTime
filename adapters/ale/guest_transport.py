"""Upload/install native SDK without guest internet; shell quoting per guest OS."""

import base64
import hashlib
import json
import shlex
from pathlib import PurePosixPath, PureWindowsPath


def ps_quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def ps_command(script):
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    return (
        r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand "
        + encoded
    )


class GuestTools:
    def __init__(self, environment, os_name, root, python, diagnostics=None):
        if os_name not in {"windows", "linux"}:
            raise ValueError("unsupported guest OS")
        self.environment = environment
        self.os_name = os_name
        self.root = (PureWindowsPath if os_name == "windows" else PurePosixPath)(root)
        self.python = python
        self.diagnostics = diagnostics

    def path(self, *parts):
        return str(self.root.joinpath(*parts))

    def runtime_path(self, *parts):
        # Only the disposable guest filesystem; never a host/global install.
        root = self.root / 'runtime'
        if self.os_name == 'windows':
            token = hashlib.sha256(str(self.root).encode()).hexdigest()[:32]
            root = PureWindowsPath(self.root.anchor) / 'q' / token
        return str(root.joinpath(*parts))

    async def checked(self, command, timeout=60):
        result = await self.environment.exec(command, timeout_sec=timeout)
        if result.return_code:
            if self.diagnostics is not None:
                with self.diagnostics.open("x", encoding="utf-8") as handle:
                    json.dump(
                        {
                            "return_code": result.return_code,
                            "stdout": result.stdout,
                            "stderr": result.stderr,
                        },
                        handle,
                    )
            raise RuntimeError(
                "Guest command failed: "
                + (result.stderr or result.stdout or "")[-1500:]
            )
        return result

    async def argv(self, args, timeout=60, env=None):
        env = env or {}
        if self.os_name == "windows":
            prefix = " ".join(
                "$env:" + key + "=" + ps_quote(value) + ";"
                for key, value in env.items()
            )
            command = ps_command(
                prefix
                + " & "
                + " ".join(ps_quote(arg) for arg in args)
                + "; exit $LASTEXITCODE"
            )
        else:
            command = shlex.join(
                ["env", *(key + "=" + value for key, value in env.items()), *args]
            )
        return await self.checked(command, timeout)

    async def install(self, code, bundle):
        if self.os_name == "windows":
            await self.checked(
                ps_command(
                    "$ErrorActionPreference='Stop'; New-Item -ItemType Directory -Force -Path "
                    + ps_quote(self.path("wheels"))
                    + " | Out-Null"
                )
            )
        else:
            await self.argv(["mkdir", "-p", "--", self.path("wheels")])
        if bundle.is_symlink():
            raise ValueError('symlink bundle')
        await self.environment.upload_file(bundle, self.path(bundle.name))
        for name in (
            "guest_install.py",
            "channel_bridge.py",
            "process_scope.py",
            "guest_worker.py",
            "guest_supervisor.py",
            "dynamic_budget.py",
        ):
            await self.environment.upload_file(code / name, self.path(name))
        result = await self.argv([self.python, self.path('guest_install.py'),
                         self.path(bundle.name), self.runtime_path()], timeout=180)
        return json.loads(result.stdout)

    async def script(self, name, *args, timeout=180):
        return await self.argv(
            [self.python, self.path(name), *args],
            timeout=timeout,
            env={"PYTHONPATH": self.path("packages")},
        )
