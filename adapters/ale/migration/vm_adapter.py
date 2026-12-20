"""Generate the exact VM-backed ALE long-15 remainder as Harbor task packages.

This adapter only materializes task packages.  It never opens, copies, starts,
or downloads a VM image.  Setup and scoring remain delegated to the original
ALE task through the custom QEMU environment backend.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PureWindowsPath

try:
    from . import adapter as docker_adapter
except ImportError:
    import adapter as docker_adapter


HERE = Path(__file__).resolve().parent
DEFAULT_REPO_ROOT = HERE.parents[2]
DEFAULT_ASSETS_ROOT = Path("/tmp/ale-last-exam-assets-20260916")
DEFAULT_ALE_PYTHON = docker_adapter.DEFAULT_ALE_PYTHON
SELECTION_RELATIVE = Path("Experiment/ALE/TaskSets/last_exam_native_or_h2_ge1800.txt")
FULL_SELECTION_RELATIVE = Path("Experiment/ALE/TaskSets/full/last-exam.txt")

ENVIRONMENT_IMPORT_PATH = (
    "Experiment.ALE.HarborMigration.vm_environment:AleQemuEnvironment"
)
AGENT_IMPORT_PATH = "Experiment.ALE.HarborMigration.vm_codex_agent:AleVmCodex"
ORIGINAL_DRIVER = "OriginalTaskDriver"
VERIFIER_MARKER = "ale-harbor-original-verifier-v1"
WINDOWS_MANAGED_TIME_BUDGET_SEC = 600
LINUX_MARKER_SCRIPT = f"#!/bin/sh\n# {VERIFIER_MARKER}\nexit 86\n"
WINDOWS_MARKER_SCRIPT = f"@echo off\nREM {VERIFIER_MARKER}\nexit /b 86\n"

EXPECTED_VM_TASK_IDS = (
    "visual_media/uv_reproduction",
    "business_finance/ar_full_1500",
    "engineering/pcb_layout_kicad_1",
    "engineering/openroad_sky130_ibex_pnr_signoff",
    "physical_sciences/qm9_mmff94_forcefield_survey_1",
    "computing_math/newyear_keygen2",
    "visual_media/blender_character_reconstruction_from_multiview_01",
    "visual_media/human_mesh_animation_reproduction",
    "engineering/robotics_blender_tabletop_reconstruction",
    "visual_media/atlas_outpost_graybox_navigation",
)
EXPECTED_WINDOWS_IDS = frozenset(EXPECTED_VM_TASK_IDS) - {
    "engineering/openroad_sky130_ibex_pnr_signoff"
}

class VmAdapterError(ValueError):
    """The requested package set cannot be generated without weakening fidelity."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _json_digest(value: object) -> str:
    encoded = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _read_json(path: Path, description: str) -> dict:
    if path.is_symlink() or not path.is_file():
        raise VmAdapterError(f"{description} must be a regular file: {path}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise VmAdapterError(f"invalid {description}: {exc}") from exc
    if not isinstance(value, dict):
        raise VmAdapterError(f"{description} must contain a JSON object")
    return value


def _safe_task_id(task_id: str) -> tuple[str, str]:
    try:
        return docker_adapter.safe_id(task_id)
    except docker_adapter.NotReadyError as exc:
        raise VmAdapterError(str(exc)) from exc


def selected_vm_task_ids(repo_root: Path) -> list[str]:
    selection_path = repo_root / SELECTION_RELATIVE
    if selection_path.is_symlink() or not selection_path.is_file():
        raise VmAdapterError(f"selected long-15 list unavailable: {selection_path}")
    selected = [
        line.strip()
        for line in selection_path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if len(selected) != 15 or len(set(selected)) != 15:
        raise VmAdapterError("selected long-15 list must contain exactly 15 unique IDs")
    official = set(docker_adapter.OFFICIAL_PROFILES)
    if not official.issubset(selected) or len(official) != 5:
        raise VmAdapterError("OFFICIAL_PROFILES must be exactly five selected long-15 IDs")
    remaining = [task_id for task_id in selected if task_id not in official]
    if tuple(remaining) != EXPECTED_VM_TASK_IDS:
        raise VmAdapterError(
            "selected long-15 remainder changed; refusing to generate a different set"
        )
    for task_id in remaining:
        _safe_task_id(task_id)
    return remaining


def _full_selected(repo_root: Path) -> list[str]:
    path = repo_root / FULL_SELECTION_RELATIVE
    if path.is_symlink() or not path.is_file():
        raise VmAdapterError(f"full Last-Exam selection unavailable: {path}")
    selected = [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if len(selected) != 38 or len(set(selected)) != 38:
        raise VmAdapterError("full Last-Exam selection must contain 38 unique IDs")
    return selected


def _load_manifests(repo_root: Path, assets_root: Path) -> tuple[dict, dict]:
    full_selected = _full_selected(repo_root)
    task_set_hash = sha256(repo_root / FULL_SELECTION_RELATIVE)
    inventory_path = assets_root / "inventory.json"
    recovery_path = assets_root / "asset-manifest.json"
    inventory = _read_json(inventory_path, "full VM inventory")
    recovery = _read_json(recovery_path, "recovery asset manifest")
    if (
        inventory.get("schema_version") != 1
        or inventory.get("kind") != "ale-last-exam-inventory"
        or inventory.get("source_validation") != "complete"
        or inventory.get("task_set_sha256") != task_set_hash
        or not isinstance(inventory.get("tasks"), dict)
        or set(inventory["tasks"]) != set(full_selected)
    ):
        raise VmAdapterError("full VM inventory identity or task closure mismatch")
    if (
        recovery.get("schema_version") != 1
        or recovery.get("kind") != "ale-last-exam-assets"
        or recovery.get("task_set_sha256") != task_set_hash
        or not isinstance(recovery.get("tasks"), dict)
        or set(recovery["tasks"]) != set(full_selected)
    ):
        raise VmAdapterError("recovery asset manifest identity or task closure mismatch")
    return inventory, recovery


def _catalog_rows(repo_root: Path) -> dict[str, dict]:
    catalog = _read_json(
        repo_root / "Experiment/ALE/HarborMigration/catalog.json", "ALE catalog"
    )
    rows = catalog.get("tasks")
    if not isinstance(rows, list) or catalog.get("task_count") != 38:
        raise VmAdapterError("ALE catalog must contain the exact 38-task source map")
    result: dict[str, dict] = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise VmAdapterError("invalid ALE catalog task row")
        if row["id"] in result:
            raise VmAdapterError(f"duplicate ALE catalog task: {row['id']}")
        result[row["id"]] = row
    if len(result) != 38:
        raise VmAdapterError("ALE catalog task IDs are not unique")
    return result


def _original_task_records(
    source_root: Path,
    task_id: str,
    os_name: str,
    ale_python: Path,
) -> list[dict]:
    if not ale_python.is_file() or not os.access(ale_python, os.X_OK):
        raise VmAdapterError(f"ALE Python unavailable: {ale_python}")

    original_task_root = docker_adapter.TASK_ROOT
    docker_adapter.TASK_ROOT = (
        PureWindowsPath(r"E:\agenthle")
        if os_name == "windows"
        else Path("/media/user/data/agenthle")
    )
    try:
        helper_rows = docker_adapter.original_tasks(source_root, task_id, ale_python)
    except docker_adapter.NotReadyError as exc:
        raise VmAdapterError(f"original load() contract failed: {exc}") from exc
    finally:
        docker_adapter.TASK_ROOT = original_task_root

    program = r'''import importlib, json, sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
try:
    import cua_bench
except ModuleNotFoundError as exc:
    if exc.name != "cua_bench":
        raise
    module = ModuleType("cua_bench")
    def decorator(*args, **kwargs):
        return lambda function: function
    module.tasks_config = module.setup_task = module.evaluate_task = decorator
    module.DesktopSession = object
    module.Task = lambda description, metadata, computer: SimpleNamespace(description=description, metadata=metadata, computer=computer)
    sys.modules["cua_bench"] = module
task_id = sys.argv[1]
source_root = Path(sys.argv[2])
tasks_package = ModuleType("tasks")
tasks_package.__path__ = [str(source_root / "tasks")]
sys.modules["tasks"] = tasks_package
module = importlib.import_module("tasks." + task_id.replace("/", ".") + ".main")
rows = []
for index, task in enumerate(module.load()):
    rows.append({
        "variant_index": index,
        "variant": task.metadata["variant_name"],
        "description": task.description,
        "metadata": task.metadata,
        "computer": task.computer,
    })
print("ALE_VM_LOAD_JSON=" + json.dumps(rows, ensure_ascii=False, allow_nan=False))
'''
    env = os.environ.copy()
    for key in ("REMOTE_ROOT_DIR", "REMOTE_OUTPUT_DIR", "OS_TYPE"):
        env.pop(key, None)
    env["PYTHONPATH"] = str(source_root)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        result = subprocess.run(
            [str(ale_python), "-c", program, task_id, str(source_root)],
            cwd=source_root,
            env=env,
            text=True,
            capture_output=True,
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise VmAdapterError(f"original metadata load unavailable: {exc}") from exc
    marker = next(
        (
            line.removeprefix("ALE_VM_LOAD_JSON=")
            for line in reversed(result.stdout.splitlines())
            if line.startswith("ALE_VM_LOAD_JSON=")
        ),
        None,
    )
    if result.returncode or marker is None:
        raise VmAdapterError(
            f"original metadata load failed: {result.stderr.strip()[-500:]}"
        )
    try:
        records = json.loads(marker)
    except ValueError as exc:
        raise VmAdapterError(f"original metadata is not JSON-safe: {exc}") from exc
    if not isinstance(records, list) or not records:
        raise VmAdapterError("original metadata load returned no variants")
    if [row.get("variant") for row in records] != list(helper_rows):
        raise VmAdapterError("original helper and metadata load variant order differ")
    for index, row in enumerate(records):
        helper = helper_rows[row["variant"]]
        if (
            row.get("variant_index") != index
            or row.get("description") != helper["description"]
            or not isinstance(row.get("metadata"), dict)
            or not isinstance(row.get("computer"), dict)
        ):
            raise VmAdapterError("original helper and metadata load contract differ")
    return records


def _machine_resources(machine_type: object) -> tuple[int, int]:
    match = re.fullmatch(r"c4-(standard|highmem)-(\d+)", str(machine_type))
    if match is None:
        raise VmAdapterError(f"unsupported original VM machine type: {machine_type}")
    cpus = int(match.group(2))
    memory_mb = cpus * (8192 if match.group(1) == "highmem" else 4096)
    return cpus, memory_mb


def _verify_file_inventory(
    root: Path, section: object, folder: str
) -> tuple[dict[str, Path], dict[str, str]]:
    if not isinstance(section, dict) or section.get("path", folder) != folder:
        raise VmAdapterError(f"invalid recovered {folder} inventory")
    rows = section.get("files")
    if not isinstance(rows, list):
        raise VmAdapterError(f"invalid recovered {folder} file list")
    expected: dict[str, tuple[str, int]] = {}
    for row in rows:
        if not isinstance(row, dict):
            raise VmAdapterError(f"invalid recovered {folder} file row")
        raw, digest, size = row.get("path"), row.get("sha256"), row.get("size")
        if (
            not isinstance(raw, str)
            or not raw.startswith(folder + "/")
            or "\\" in raw
            or any(part in {"", ".", ".."} for part in raw.split("/"))
            or not isinstance(digest, str)
            or re.fullmatch(r"[0-9a-f]{64}", digest) is None
            or type(size) is not int
            or size < 0
        ):
            raise VmAdapterError(f"unsafe recovered {folder} file row: {row}")
        relative = raw.removeprefix(folder + "/")
        if relative in expected:
            raise VmAdapterError(f"duplicate recovered {folder} file: {relative}")
        expected[relative] = (digest, size)
    if (
        section.get("file_count") != len(expected)
        or section.get("bytes") != sum(size for _, size in expected.values())
    ):
        raise VmAdapterError(f"inconsistent recovered {folder} totals")
    if root.is_symlink() or not root.is_dir():
        raise VmAdapterError(f"recovered {folder} directory unavailable: {root}")
    actual: dict[str, Path] = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise VmAdapterError(f"symlink in recovered {folder}: {path}")
        if path.is_file():
            actual[path.relative_to(root).as_posix()] = path
        elif not path.is_dir():
            raise VmAdapterError(f"non-regular recovered {folder} entry: {path}")
    if set(actual) != set(expected):
        raise VmAdapterError(f"recovered {folder} file closure mismatch")
    digests: dict[str, str] = {}
    paths: dict[str, Path] = {}
    for relative, path in actual.items():
        digest, size = expected[relative]
        if path.stat().st_size != size or sha256(path) != digest:
            raise VmAdapterError(f"recovered {folder} digest mismatch: {relative}")
        key = f"{folder}/{relative}"
        paths[key] = path
        digests[key] = digest
    return paths, digests


def _source_closure(
    repo_root: Path, task_id: str, catalog_row: dict
) -> tuple[dict[str, Path], dict[str, str]]:
    source_root = repo_root / "Sources/AgentsLastExam"
    try:
        files = docker_adapter.source_files(source_root, task_id)
    except docker_adapter.NotReadyError as exc:
        raise VmAdapterError(str(exc)) from exc
    digests = {relative: sha256(path) for relative, path in files.items()}
    source = catalog_row.get("source")
    evaluator = catalog_row.get("evaluator")
    if not isinstance(source, dict) or not isinstance(evaluator, dict):
        raise VmAdapterError(f"catalog source/evaluator missing for {task_id}")
    checked_rows = [source.get("main"), source.get("task_card")]
    checked_rows.extend(evaluator.get("dependency_files", []))
    prefix = "Sources/AgentsLastExam/"
    for row in checked_rows:
        if not isinstance(row, dict):
            raise VmAdapterError(f"invalid catalog source hash row for {task_id}")
        path, digest = row.get("path"), row.get("sha256")
        if not isinstance(path, str) or not path.startswith(prefix):
            raise VmAdapterError(f"unsafe catalog source path for {task_id}: {path}")
        relative = path.removeprefix(prefix)
        if digests.get(relative) != digest:
            raise VmAdapterError(f"catalog/source closure hash mismatch: {relative}")
    return files, digests


def _inspect_task(
    repo_root: Path,
    assets_root: Path,
    task_id: str,
    inventory: dict,
    recovery: dict,
    catalog_row: dict,
    ale_python: Path,
) -> dict:
    domain, name = _safe_task_id(task_id)
    card_path = repo_root / "Sources/AgentsLastExam/tasks" / task_id / "task_card.json"
    card = _read_json(card_path, f"task card for {task_id}")
    if card.get("taskId") != task_id:
        raise VmAdapterError(f"task card identity mismatch: {task_id}")
    vm = card.get("vm")
    if not isinstance(vm, dict):
        raise VmAdapterError(f"task card VM metadata missing: {task_id}")
    timeout = vm.get("timeout")
    snapshot = vm.get("snapshot")
    if type(timeout) is not int or timeout <= 0 or snapshot not in {
        "cpu-free",
        "cpu-free-ubuntu",
    }:
        raise VmAdapterError(f"unsupported original VM timeout/snapshot: {task_id}")
    cpus, memory_mb = _machine_resources(vm.get("machineType"))
    os_name = catalog_row.get("os")
    expected_os = "windows" if task_id in EXPECTED_WINDOWS_IDS else "linux"
    if os_name != expected_os:
        raise VmAdapterError(f"catalog OS mismatch for {task_id}: {os_name}")
    if (os_name == "windows") != (snapshot == "cpu-free"):
        raise VmAdapterError(f"snapshot/OS mismatch for {task_id}")
    required_credentials = card.get("requiredCredentials")
    if required_credentials not in (None, []):
        raise VmAdapterError(
            f"selected VM task unexpectedly declares injected credentials: {task_id}"
        )

    records = _original_task_records(
        repo_root / "Sources/AgentsLastExam", task_id, os_name, ale_python
    )
    record = records[0]
    metadata = record["metadata"]
    computer_os = (
        record["computer"].get("setup_config", {}).get("os_type")
        if isinstance(record["computer"].get("setup_config"), dict)
        else None
    )
    if computer_os != os_name:
        raise VmAdapterError(f"original load() OS mismatch for {task_id}")
    task_root = metadata.get("task_dir")
    output_dir = metadata.get("remote_output_dir")
    if not isinstance(task_root, str) or not isinstance(output_dir, str):
        raise VmAdapterError(f"original task/output directory missing for {task_id}")
    expected_task_root = (
        str(PureWindowsPath(r"E:\agenthle") / domain / name / record["variant"])
        if os_name == "windows"
        else str(Path("/media/user/data/agenthle") / domain / name / record["variant"])
    )
    expected_output = (
        str(PureWindowsPath(task_root) / "output")
        if os_name == "windows"
        else str(Path(task_root) / "output")
    )
    if task_root != expected_task_root or output_dir != expected_output:
        raise VmAdapterError(f"noncanonical original task/output directory: {task_id}")

    inventory_task = inventory["tasks"].get(task_id)
    if (
        not isinstance(inventory_task, dict)
        or inventory_task.get("source") != ("windows" if os_name == "windows" else "ubuntu")
        or inventory_task.get("status") != "complete"
    ):
        raise VmAdapterError(f"full VM inventory is incomplete for {task_id}")
    inventory_variant = inventory_task.get("variants", {}).get(record["variant"])
    if not isinstance(inventory_variant, dict) or inventory_variant.get("status") != "complete":
        raise VmAdapterError(
            f"full VM inventory variant is incomplete: {task_id}/{record['variant']}"
        )

    public_files: dict[str, Path] = {}
    public_sha256: dict[str, str] = {}
    reference_files: dict[str, Path] = {}
    reference_sha256: dict[str, str] = {}
    recovery_task = recovery["tasks"].get(task_id)
    if not isinstance(recovery_task, dict):
        raise VmAdapterError(f"recovery manifest task row missing: {task_id}")
    recovery_variant = recovery_task.get("variants", {}).get(record["variant"])
    expected_recovery_source = "windows" if os_name == "windows" else "ubuntu"
    if (
        recovery_task.get("source") != expected_recovery_source
        or recovery_task.get("status") != "ready"
        or not isinstance(recovery_variant, dict)
        or recovery_variant.get("status") != "ready"
        or recovery_variant.get("public_ready") is not True
        or recovery_variant.get("evaluator_ready") is not True
    ):
        raise VmAdapterError(
            f"recovered {os_name} assets are not ready: {task_id}/{record['variant']}"
        )
    base = assets_root / domain / name / record["variant"]
    for folder in ("input", "software"):
        paths, digests = _verify_file_inventory(
            base / folder, recovery_variant.get(folder), folder
        )
        public_files.update(paths)
        public_sha256.update(digests)
    ref_paths, ref_digests = _verify_file_inventory(
        base / "reference",
        recovery_variant.get("decrypted_reference"),
        "reference",
    )
    reference_files.update(ref_paths)
    reference_sha256.update(ref_digests)

    source_files, source_sha256 = _source_closure(repo_root, task_id, catalog_row)
    evaluator = catalog_row["evaluator"]
    credential_names = evaluator.get("credential_names", [])
    if (
        not isinstance(credential_names, list)
        or any(not isinstance(name, str) or not name for name in credential_names)
        or len(set(credential_names)) != len(credential_names)
    ):
        raise VmAdapterError(f"invalid evaluator credential names for {task_id}")
    return {
        "task_id": task_id,
        "os": os_name,
        "snapshot": snapshot,
        "timeout_sec": timeout,
        "cpus": cpus,
        "memory_mb": memory_mb,
        "variant": record["variant"],
        "variant_index": record["variant_index"],
        "task_root": task_root,
        "output_dir": output_dir,
        "prompt": record["description"],
        "original_metadata": metadata,
        "original_scorer": evaluator.get("scorer"),
        "terminal_score_contract": evaluator.get("terminal_score_contract"),
        "credential_names": credential_names,
        "external_judge": evaluator.get("external_judge"),
        "public_files": public_files,
        "public_sha256": public_sha256,
        "reference_files": reference_files,
        "reference_sha256": reference_sha256,
        "source_files": source_files,
        "source_sha256": source_sha256,
        "task_card_sha256": sha256(card_path),
        "prompt_sha256": hashlib.sha256(record["description"].encode()).hexdigest(),
        "card_prompt_sha256": hashlib.sha256(card["taskPrompt"].encode()).hexdigest(),
        "snapshot_assets_from_full_manifest": True,
        "package_assets_extracted": True,
    }


def _toml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _render_task_toml(entry: dict) -> str:
    is_windows = entry["os"] == "windows"
    package_name = (entry["task_id"] + "-" + entry["variant"]).replace("/", "-")
    credential_names = ", ".join(
        _toml_string(name) for name in entry["credential_names"]
    )
    lines = [
        'schema_version = "1.2"',
        "artifacts = [",
        f"  {{ source = {_toml_string(entry['output_dir'])} }},",
        "]",
        "",
        "[task]",
        f'name = "ale-last-exam-vm/{package_name}"',
        'description = "Original ALE task on its declared VM snapshot; runtime authorization required and runtime unverified."',
        'keywords = ["ale", "last-exam", "qemu", "source-preserving"]',
        "",
        "[metadata]",
        f"original_task_id = {_toml_string(entry['task_id'])}",
        f"original_variant = {_toml_string(entry['variant'])}",
        f"original_variant_index = {entry['variant_index']}",
        f"original_snapshot = {_toml_string(entry['snapshot'])}",
        f"original_task_root = {_toml_string(entry['task_root'])}",
        f"original_output_dir = {_toml_string(entry['output_dir'])}",
        f"original_scorer = {_toml_string(entry['original_scorer'])}",
        'terminal_score_selector = "evaluate()[0]"',
        'status = "generated"',
        "runtime_verified = false",
        "runtime_authorization_required = true",
        f"required_environment_import_path = {_toml_string(ENVIRONMENT_IMPORT_PATH)}",
        f"required_agent_import_path = {_toml_string(AGENT_IMPORT_PATH)}",
        f"required_credential_names = [{credential_names}]",
        'network_policy = "allow"',
        "network_permission_requested = true",
        "enable_agent_egress_required = true",
        "provider_acquire_authorization_required = true",
        "network_policy_enforced_by_task_config = false",
        (
            'time_budget_mode = "custom-agent-managed"'
            if is_windows
            else 'time_budget_mode = "harbor-builtin"'
        ),
        f"required_job_time_budget_aware = {'false' if is_windows else 'true'}",
    ]
    if is_windows:
        lines.append(
            f"managed_time_budget_sec = {WINDOWS_MANAGED_TIME_BUDGET_SEC}"
        )
        lines.append(
            f"managed_time_budget_prompt_helper = {_toml_string('harbor.trial.time_budget.append_time_budget_contract')}"
        )
    lines.extend(
        [
            "",
            "[agent]",
            f"timeout_sec = {entry['timeout_sec']}",
            "continue_until_timeout = false",
            "",
            "[verifier]",
            f"timeout_sec = {entry['timeout_sec']}",
            'environment_mode = "separate"',
            "",
            "[environment]",
            f"os = {_toml_string(entry['os'])}",
            f"cpus = {entry['cpus']}",
            f"memory_mb = {entry['memory_mb']}",
            "storage_mb = 131072",
            "gpus = 0",
            "allow_internet = true",
            f"workdir = {_toml_string(entry['task_root'])}",
            "",
            "[verifier.environment]",
            f"os = {_toml_string(entry['os'])}",
            f"cpus = {entry['cpus']}",
            f"memory_mb = {entry['memory_mb']}",
            "storage_mb = 131072",
            "gpus = 0",
            "allow_internet = true",
            f"workdir = {_toml_string(entry['task_root'])}",
            "",
        ]
    )
    return "\n".join(lines)


def _vm_task(entry: dict, role: str) -> dict:
    if role not in {"agent", "verifier"}:
        raise VmAdapterError(f"invalid VM role: {role}")
    return {
        "schema_version": 1,
        "role": role,
        "task_id": entry["task_id"],
        "original_variant": entry["variant"],
        "variant_index": entry["variant_index"],
        "os": entry["os"],
        "snapshot": entry["snapshot"],
        "task_root": entry["task_root"],
        "output_dir": entry["output_dir"],
        "original_timeout_sec": entry["timeout_sec"],
        "cpus": entry["cpus"],
        "memory_mb": entry["memory_mb"],
        "source_sha256": entry["source_sha256"],
        "public_sha256": entry["public_sha256"],
        "reference_sha256": entry["reference_sha256"],
        "original_metadata": entry["original_metadata"],
        "original_scorer": entry["original_scorer"],
        "terminal_score_selector": "evaluate()[0]",
        "original_driver": ORIGINAL_DRIVER,
        "harbor_verifier_execution_command": "computed-by-AleQemuEnvironment",
        "required_credential_names": entry["credential_names"],
        "runtime_authorization_required": True,
        "runtime_verified": False,
        "network_policy": {
            "allow_internet_requested": True,
            "plugin_network_policy": "allow",
            "enforcement_verified": False,
            "original_vm_policy_requires_explicit_operator_authorization": True,
        },
    }


def _copy_checked(files: dict[str, Path], digests: dict[str, str], target: Path) -> int:
    copied = 0
    for relative, source in sorted(files.items()):
        if Path(relative).is_absolute() or ".." in Path(relative).parts:
            raise VmAdapterError(f"unsafe package source path: {relative}")
        if source.is_symlink() or not source.is_file():
            raise VmAdapterError(f"package source changed: {source}")
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination, follow_symlinks=False)
        expected = digests.get(relative)
        if expected is None or sha256(destination) != expected:
            raise VmAdapterError(f"copied file digest mismatch: {relative}")
        copied += destination.stat().st_size
    return copied


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )


def _build_package(entry: dict, package: Path, manifest_hashes: dict[str, str]) -> dict:
    package.mkdir(parents=True, exist_ok=False)
    environment = package / "environment"
    tests = package / "tests"
    for root in (environment, tests):
        (root / "asset/input").mkdir(parents=True)
        (root / "asset/software").mkdir(parents=True)
    (tests / "source").mkdir(parents=True)
    (tests / "reference").mkdir(parents=True)

    public_bytes = 0
    for root in (environment / "asset", tests / "asset"):
        public_bytes += _copy_checked(
            entry["public_files"], entry["public_sha256"], root
        )
    reference_files = {
        relative.removeprefix("reference/"): path
        for relative, path in entry["reference_files"].items()
    }
    reference_digests = {
        relative.removeprefix("reference/"): digest
        for relative, digest in entry["reference_sha256"].items()
    }
    reference_bytes = _copy_checked(
        reference_files, reference_digests, tests / "reference"
    )
    source_bytes = _copy_checked(
        entry["source_files"], entry["source_sha256"], tests / "source"
    )

    (package / "instruction.md").write_text(entry["prompt"], encoding="utf-8")
    (package / "task.toml").write_text(_render_task_toml(entry), encoding="utf-8")
    _write_json(environment / "vm-task.json", _vm_task(entry, "agent"))
    _write_json(tests / "vm-task.json", _vm_task(entry, "verifier"))

    if entry["os"] == "linux":
        script = tests / "test.sh"
        script.write_text(LINUX_MARKER_SCRIPT, encoding="utf-8")
        script.chmod(0o755)
        verifier_script = "tests/test.sh"
    else:
        (tests / "test.bat").write_text(
            WINDOWS_MARKER_SCRIPT,
            encoding="utf-8",
            newline="",
        )
        verifier_script = "tests/test.bat"

    provenance = {
        "schema_version": 1,
        "kind": "ale-vm-harbor-task",
        "status": "generated",
        "runtime_verified": False,
        "runtime_authorization_required": True,
        "task_id": entry["task_id"],
        "original_variant": entry["variant"],
        "variant_index": entry["variant_index"],
        "os": entry["os"],
        "snapshot": entry["snapshot"],
        "task_root": entry["task_root"],
        "output_dir": entry["output_dir"],
        "original_timeout_sec": entry["timeout_sec"],
        "cpus": entry["cpus"],
        "memory_mb": entry["memory_mb"],
        "original_scorer": entry["original_scorer"],
        "terminal_score_contract": entry["terminal_score_contract"],
        "terminal_score_selector": "evaluate()[0]",
        "original_setup_deferred_to_vm_backend": True,
        "original_evaluate_deferred_to_vm_backend": True,
        "original_driver": ORIGINAL_DRIVER,
        "required_environment_import_path": ENVIRONMENT_IMPORT_PATH,
        "required_agent_import_path": AGENT_IMPORT_PATH,
        "required_credential_names": entry["credential_names"],
        "external_judge": entry["external_judge"],
        "verifier_marker": VERIFIER_MARKER,
        "verifier_script": verifier_script,
        "harbor_verifier_execution_command": "computed-by-AleQemuEnvironment",
        "time_budget": (
            {
                "mode": "custom-agent-managed",
                "managed_time_budget_sec": WINDOWS_MANAGED_TIME_BUDGET_SEC,
                "required_job_time_budget_aware": False,
                "prompt_helper": "harbor.trial.time_budget.append_time_budget_contract",
            }
            if entry["os"] == "windows"
            else {
                "mode": "harbor-builtin",
                "required_job_time_budget_aware": True,
            }
        ),
        "network_policy": {
            "task_allow_internet": True,
            "plugin_network_policy": "allow",
            "enable_agent_egress_required": True,
            "enforcement_verified": False,
            "original_vm_policy_requires_explicit_operator_authorization": True,
        },
        "source_sha256": entry["source_sha256"],
        "source_manifest_sha256": _json_digest(entry["source_sha256"]),
        "public_sha256": entry["public_sha256"],
        "reference_sha256": entry["reference_sha256"],
        "task_card_sha256": entry["task_card_sha256"],
        "prompt_sha256": entry["prompt_sha256"],
        "card_prompt_sha256": entry["card_prompt_sha256"],
        "snapshot_assets_from_full_manifest": entry[
            "snapshot_assets_from_full_manifest"
        ],
        "package_assets_extracted": entry["package_assets_extracted"],
        "input_manifest_sha256": manifest_hashes["inventory"],
        "recovery_manifest_sha256": manifest_hashes["recovery"],
    }
    _write_json(tests / "provenance.json", provenance)

    package_files = {
        path.relative_to(package).as_posix(): sha256(path)
        for path in sorted(package.rglob("*"))
        if path.is_file()
    }
    package_manifest = {
        "schema_version": 1,
        "task_id": entry["task_id"],
        "original_variant": entry["variant"],
        "files": package_files,
    }
    _write_json(package / "package-manifest.json", package_manifest)
    package_bytes = sum(
        path.stat().st_size for path in package.rglob("*") if path.is_file()
    )
    return {
        "task_id": entry["task_id"],
        "package": package.name,
        "status": "generated",
        "runtime_verified": False,
        "runtime_authorization_required": True,
        "os": entry["os"],
        "snapshot": entry["snapshot"],
        "original_variant": entry["variant"],
        "variant_index": entry["variant_index"],
        "original_timeout_sec": entry["timeout_sec"],
        "cpus": entry["cpus"],
        "memory_mb": entry["memory_mb"],
        "required_credential_names": entry["credential_names"],
        "public_asset_bytes_per_role": public_bytes // 2,
        "public_asset_packaged_bytes": public_bytes,
        "reference_asset_bytes": reference_bytes,
        "source_closure_bytes": source_bytes,
        "source_file_count": len(entry["source_sha256"]),
        "source_manifest_sha256": provenance["source_manifest_sha256"],
        "package_bytes": package_bytes,
        "package_manifest_sha256": sha256(package / "package-manifest.json"),
    }


def _check_output_location(repo_root: Path, assets_root: Path, output: Path) -> None:
    if output.exists() or output.is_symlink():
        raise VmAdapterError(f"output already exists: {output}")
    resolved = output.resolve()
    generated = (repo_root / "Experiment/ALE/HarborMigration/.generated").resolve()
    if (
        resolved == Path("/")
        or resolved.is_relative_to(assets_root.resolve())
        or (
            resolved.is_relative_to(repo_root.resolve())
            and not resolved.is_relative_to(generated)
        )
    ):
        raise VmAdapterError(f"unsafe output location: {output}")


def build_all(
    repo_root: Path,
    assets_root: Path,
    output: Path,
    ale_python: Path | None = None,
) -> dict:
    """Build exactly ten packages into a new output directory."""
    repo_root = repo_root.resolve()
    assets_root = assets_root.resolve()
    output = output.resolve()
    _check_output_location(repo_root, assets_root, output)
    task_ids = selected_vm_task_ids(repo_root)
    inventory, recovery = _load_manifests(repo_root, assets_root)
    catalog = _catalog_rows(repo_root)
    python = Path(os.path.abspath(ale_python or DEFAULT_ALE_PYTHON))
    manifest_hashes = {
        "inventory": sha256(assets_root / "inventory.json"),
        "recovery": sha256(assets_root / "asset-manifest.json"),
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(
        tempfile.mkdtemp(prefix=f".{output.name}.staging-", dir=output.parent)
    )
    try:
        rows = []
        for task_id in task_ids:
            entry = _inspect_task(
                repo_root,
                assets_root,
                task_id,
                inventory,
                recovery,
                catalog[task_id],
                python,
            )
            package_name = f"{task_id.replace('/', '__')}__{entry['variant']}"
            rows.append(
                _build_package(
                    entry,
                    staging / package_name,
                    manifest_hashes,
                )
            )
        if len(rows) != 10 or {row["task_id"] for row in rows} != set(task_ids):
            raise VmAdapterError("generator did not produce the exact ten-task closure")
        coverage = {
            "schema_version": 1,
            "kind": "ale-long15-vm-remainder",
            "status": "generated",
            "runtime_verified": False,
            "runtime_authorization_required": True,
            "selected_long15_count": 15,
            "official_profile_count": len(docker_adapter.OFFICIAL_PROFILES),
            "task_count": len(rows),
            "windows_task_count": sum(row["os"] == "windows" for row in rows),
            "linux_task_count": sum(row["os"] == "linux" for row in rows),
            "required_environment_import_path": ENVIRONMENT_IMPORT_PATH,
            "required_agent_import_path": AGENT_IMPORT_PATH,
            "selection_sha256": sha256(repo_root / SELECTION_RELATIVE),
            "full_selection_sha256": sha256(repo_root / FULL_SELECTION_RELATIVE),
            "input_manifest_sha256": manifest_hashes["inventory"],
            "recovery_manifest_sha256": manifest_hashes["recovery"],
            "public_asset_packaged_bytes": sum(
                row["public_asset_packaged_bytes"] for row in rows
            ),
            "reference_asset_bytes": sum(row["reference_asset_bytes"] for row in rows),
            "source_closure_bytes": sum(row["source_closure_bytes"] for row in rows),
            "package_bytes": sum(row["package_bytes"] for row in rows),
            "tasks": rows,
        }
        _write_json(staging / "coverage.json", coverage)
        staging.replace(output)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return coverage


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=DEFAULT_REPO_ROOT)
    parser.add_argument("--assets-root", type=Path, default=DEFAULT_ASSETS_ROOT)
    parser.add_argument("--ale-python", type=Path, default=None)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        coverage = build_all(
            args.repo_root, args.assets_root, args.output, args.ale_python
        )
    except VmAdapterError as exc:
        parser.exit(2, f"not ready: {exc}\n")
    print(
        json.dumps(
            {
                "generated": coverage["task_count"],
                "windows": coverage["windows_task_count"],
                "linux": coverage["linux_task_count"],
                "runtime_verified": coverage["runtime_verified"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
