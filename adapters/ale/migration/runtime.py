"""Run an unchanged ALE evaluate() against Harbor's separate verifier filesystem."""

from __future__ import annotations

import argparse
import asyncio
import errno
import hashlib
import importlib
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from types import ModuleType, SimpleNamespace


class VerifierNotReadyError(RuntimeError):
    """Scoring infrastructure is incomplete; no reward may be published."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def checked_tree(root: Path, expected: dict[str, str], *, exact: bool = False) -> None:
    if root.is_symlink() or not root.is_dir():
        raise VerifierNotReadyError(f"missing verifier tree: {root}")
    for relative, digest in expected.items():
        path = root / relative
        if Path(relative).is_absolute() or ".." in Path(relative).parts:
            raise VerifierNotReadyError(f"unsafe provenance path: {relative}")
        if path.is_symlink() or not path.is_file() or sha256(path) != digest:
            raise VerifierNotReadyError(f"missing or changed original file: {relative}")
    if exact:
        actual = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file() and "__pycache__" not in path.parts}
        if actual != set(expected):
            raise VerifierNotReadyError("unexpected verifier source/reference files")


def _cua_import_fallback() -> None:
    try:
        importlib.import_module("cua_bench")
    except ModuleNotFoundError as exc:
        if exc.name != "cua_bench":
            raise
        module = ModuleType("cua_bench")

        def decorator(*_args, **_kwargs):
            return lambda function: function

        module.tasks_config = decorator
        module.setup_task = decorator
        module.evaluate_task = decorator
        module.DesktopSession = object
        module.Task = lambda description, metadata, computer: SimpleNamespace(
            description=description, metadata=metadata, computer=computer
        )
        sys.modules["cua_bench"] = module


class LocalSession:
    """Filesystem and shell methods used by ALE's Linux evaluate hooks."""

    def __init__(self, task_root: Path):
        self.task_root = task_root
        self.interface = self
        self.infra_failures: list[str] = []

    def _fail(self, reason: str) -> None:
        self.infra_failures.append(reason)
        raise VerifierNotReadyError(reason)

    def _path(self, raw: str) -> Path:
        path = Path(raw)
        if not path.is_absolute() or ".." in path.parts:
            self._fail(f"unsafe evaluator path: {raw}")
        if not (path.is_relative_to(self.task_root) or path.is_relative_to(Path("/tmp"))):
            self._fail(f"path outside task/verifier workspace: {raw}")
        current = path
        while current != current.parent:
            if current.is_symlink():
                self._fail(f"symlink in evaluator path: {raw}")
            current = current.parent
        return path

    def _record_io_failure(self, target: Path, action: str, exc: OSError) -> None:
        # Missing/wrong-type output and agent-set permissions belong to the
        # original scorer. EIO and other filesystem faults invalidate a zero.
        submitted_path_error = target.is_relative_to(self.task_root / "output") and exc.errno in {
            errno.ENOENT, errno.ENOTDIR, errno.EISDIR, errno.EACCES, errno.EPERM,
        }
        if not submitted_path_error:
            self.infra_failures.append(f"evaluator {action} failure: {target}: {exc}")

    async def file_exists(self, path: str) -> bool:
        return self._path(path).exists()

    async def directory_exists(self, path: str) -> bool:
        return self._path(path).is_dir()

    async def read_bytes(self, path: str) -> bytes:
        target = self._path(path)
        try:
            return target.read_bytes()
        except OSError as exc:
            self._record_io_failure(target, "read", exc)
            raise

    async def read_file(self, path: str) -> str:
        return (await self.read_bytes(path)).decode("utf-8")

    async def write_file(self, path: str, content: str) -> None:
        target = self._path(path)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        except OSError as exc:
            self._record_io_failure(target, "write", exc)
            raise

    async def write_bytes(self, path: str, content: bytes) -> None:
        target = self._path(path)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        except OSError as exc:
            self._record_io_failure(target, "write", exc)
            raise

    async def create_dir(self, path: str) -> None:
        target = self._path(path)
        try:
            target.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            self._record_io_failure(target, "mkdir", exc)
            raise

    async def list_dir(self, path: str) -> list[str]:
        directory = self._path(path)
        try:
            return sorted(child.name for child in directory.iterdir())
        except OSError as exc:
            self._record_io_failure(directory, "list", exc)
            raise

    async def run_command(self, command: str, *, check: bool = True) -> dict:
        try:
            result = subprocess.run(
                command,
                shell=True,
                executable="/bin/bash",
                cwd=self.task_root,
                text=True,
                capture_output=True,
                check=False,
            )
        except OSError as exc:
            self._fail(f"evaluator command could not run: {exc}")
        if result.returncode == 127:
            self._fail(f"evaluator command missing dependency: {command}")
        if result.returncode and any(marker in result.stderr for marker in ("ModuleNotFoundError:", "ImportError:", "command not found", "can't open file")):
            self._fail(f"evaluator dependency failure: {result.stderr[-500:]}")
        if check and result.returncode:
            raise RuntimeError(
                f"Command failed with return code {result.returncode}.\n"
                f"Command: {command}\nStdout: {result.stdout}\nStderr: {result.stderr}"
            )
        return {"success": result.returncode == 0, "return_code": result.returncode,
                "stdout": result.stdout, "stderr": result.stderr}


def evaluate(manifest: dict, source_root: Path, task_root: Path) -> float:
    task_id = manifest["task_id"]
    parts = task_id.split("/")
    if len(parts) != 2 or any(not p or p in {".", ".."} for p in parts):
        raise VerifierNotReadyError("invalid task ID in provenance")
    checked_tree(source_root, manifest["source_sha256"], exact=True)
    checked_tree(task_root, manifest["public_sha256"])
    checked_tree(task_root / "reference", manifest["reference_sha256"], exact=True)
    if task_root.is_symlink() or not task_root.is_dir():
        raise VerifierNotReadyError("missing task root")
    if task_root.name != manifest["original_variant"] or task_root.parent.name != parts[1] or task_root.parent.parent.name != parts[0]:
        raise VerifierNotReadyError("task root does not match provenance")
    output = task_root / "output"
    if output.exists():
        if output.is_symlink() or not (output.is_dir() or output.is_file()):
            raise VerifierNotReadyError("unsafe output directory")
        if output.is_dir():
            for path in output.rglob("*"):
                if path.is_symlink() or not (path.is_file() or path.is_dir()):
                    raise VerifierNotReadyError(f"unsafe output entry: {path}")
    _cua_import_fallback()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(source_root))
    for name in list(sys.modules):
        if name == "tasks" or name.startswith("tasks."):
            del sys.modules[name]
    tasks_package = ModuleType("tasks")
    tasks_package.__path__ = [str(source_root / "tasks")]
    sys.modules["tasks"] = tasks_package
    module = importlib.import_module(f"tasks.{parts[0]}.{parts[1]}.main")
    variant = manifest["original_variant"]
    choices = [task for task in module.load() if task.metadata.get("variant_name") == variant
               and task.metadata.get("domain_name") == parts[0]
               and task.metadata.get("task_name") == parts[1]]
    if len(choices) != 1:
        raise VerifierNotReadyError("original load() did not select exactly one requested variant")
    session = LocalSession(task_root)
    result = asyncio.run(module.evaluate(choices[0], session))
    if session.infra_failures:
        raise VerifierNotReadyError("; ".join(session.infra_failures))
    if not isinstance(result, (list, tuple)) or not result:
        raise VerifierNotReadyError("original evaluate() did not return a score sequence")
    score = result[0]
    if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(float(score)) or not 0 <= float(score) <= 1:
        raise VerifierNotReadyError("original evaluate() returned an invalid terminal score")
    return float(score)


def publish(manifest_path: Path, source_root: Path, task_root: Path, reward: Path, status: Path) -> float:
    reward.unlink(missing_ok=True)
    status.unlink(missing_ok=True)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    score = evaluate(manifest, source_root, task_root)
    status.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=status.parent, delete=False) as stream:
        json.dump({"status": "scored", "source": "original_evaluate_result_0"}, stream)
        stream.write("\n")
        staged_status = Path(stream.name)
    staged_status.replace(status)
    reward.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=reward.parent, delete=False) as stream:
        json.dump({"reward": score}, stream)
        stream.write("\n")
        staged_reward = Path(stream.name)
    staged_reward.replace(reward)
    return score


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--task-root", type=Path, required=True)
    parser.add_argument("--reward", type=Path, required=True)
    parser.add_argument("--status", type=Path, required=True)
    args = parser.parse_args()
    try:
        score = publish(args.manifest, args.source_root, args.task_root, args.reward, args.status)
    except Exception as exc:
        args.reward.unlink(missing_ok=True)
        parser.exit(2, f"verifier not ready: {type(exc).__name__}: {exc}\n")
    print(f"original evaluate()[0]={score}")


if __name__ == "__main__":
    main()
