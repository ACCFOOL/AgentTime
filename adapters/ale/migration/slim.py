"""Create task-specific slim copies of verified ALE Harbor packages.

This tool deliberately does not regenerate a task.  It verifies a package made
by ``adapter.py``, copies it without following symlinks, and changes only the
two Dockerfiles plus explicit environment-fidelity metadata in ``task.toml``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import tempfile
import tomllib
from dataclasses import dataclass
from pathlib import Path


HERE = Path(__file__).resolve().parent
PROFILE_ROOT = HERE / "slim_profiles"
ORIGINAL_IMAGE = "agentslastexam/ale-ubuntu22-docker:latest"
ORIGINAL_FIDELITY = "official-ale-ubuntu-image-runtime-unverified"
SLIM_FIDELITY = "task-specific-slim-adaptation-not-official-environment-parity"
RUNTIME_SHA256 = "ebce69fe49930354bfbcde4691a6ea4e8008a3923d8d751a03e371814b3bb89b"


class SlimError(ValueError):
    """The source package or requested slim conversion is not safe to use."""


@dataclass(frozen=True)
class Profile:
    task_id: str
    variant: str
    prompt_sha256: str
    task_card_sha256: str
    card_prompt_sha256: str
    provenance_sha256: str
    task_toml_sha256: str
    environment_dockerfile_sha256: str
    verifier_dockerfile_sha256: str


PROFILES = {
    "ff5_public_reconstruction": Profile(
        task_id="business_finance/ff5_public_reconstruction",
        variant="base",
        prompt_sha256="846f109fdd221939ad75be609e8f4bfddacc1ef56c0117bf588da86acc314e2d",
        task_card_sha256="0566a1bb0848659c168a9bf2d89d0b78ff56978481d925719be7a4005f3e0617",
        card_prompt_sha256="0dcdcc82af4f9993b223945f3ca682adbdad2b167d55aa946a7b941f44808cf3",
        provenance_sha256="655c5d077befebd1be36b2ac059dafd23ae99683d71d666c5e3285504e65fbc0",
        task_toml_sha256="c6bd7645ea33c9fb141db62449cdbb69aea856d991415fa746265acece1f4a8b",
        environment_dockerfile_sha256="6dd09bf65f50908cbdb245dc6cbaad75d1fbf73c0ede56c67faabf1b18fb3fcf",
        verifier_dockerfile_sha256="17e16f3f6294b2a24ad57e2086a9c082fc2bc2ac4aee8efbb73b094d95e847bc",
    ),
    "simglucose_safe_basal_control_instance_1": Profile(
        task_id="health_medicine/simglucose_safe_basal_control_instance_1",
        variant="base",
        prompt_sha256="3986a4a5e2c05b30dd56a5e4d88d90457664babff927a2c333dc30d4e40ff398",
        task_card_sha256="5c6a8fddf4179fe72f4227dc6c12aabfd8a54b6b2d74f9029f83ed28772f7fa8",
        card_prompt_sha256="8309a119e17769f871e642634bf2a5613429bfd238640d44e03b4180009dfc37",
        provenance_sha256="c1970ff8bf39b89cf6eecae5bb2b084ee3dc71c91c03e1825dff5217db0a423d",
        task_toml_sha256="1f81a205d77ed7e851226c17e0f57c92cae5c79e9955025d993dbe6631915e36",
        environment_dockerfile_sha256="a084531220704867ab563115da2f2b6b4e18bad1fb9e023cd47cb365dca8c99d",
        verifier_dockerfile_sha256="5da7dcd2930e4bf5b3f5ded6f7a58ccade5708fa8a48c122da61152789fda15b",
    ),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _regular_file(path: Path, label: str) -> Path:
    if path.is_symlink() or not path.is_file():
        raise SlimError(f"missing or unsafe {label}: {path}")
    return path


def _regular_tree(root: Path, label: str) -> dict[str, Path]:
    if root.is_symlink() or not root.is_dir():
        raise SlimError(f"missing or unsafe {label}: {root}")
    files: dict[str, Path] = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise SlimError(f"symlink in {label}: {path}")
        if path.is_file():
            files[path.relative_to(root).as_posix()] = path
        elif not path.is_dir():
            raise SlimError(f"non-regular entry in {label}: {path}")
    return files


def _digest_map(value: object, label: str) -> dict[str, str]:
    if not isinstance(value, dict) or not value:
        raise SlimError(f"invalid {label} provenance inventory")
    result: dict[str, str] = {}
    for relative, digest in value.items():
        if (
            not isinstance(relative, str)
            or not relative
            or Path(relative).is_absolute()
            or "\\" in relative
            or any(part in {"", ".", ".."} for part in relative.split("/"))
            or not isinstance(digest, str)
            or re.fullmatch(r"[0-9a-f]{64}", digest) is None
        ):
            raise SlimError(f"invalid {label} provenance entry: {relative!r}")
        result[relative] = digest
    return result


def _verify_tree(root: Path, expected_value: object, label: str) -> None:
    expected = _digest_map(expected_value, label)
    actual = _regular_tree(root, label)
    if set(actual) != set(expected):
        missing = sorted(set(expected) - set(actual))[:3]
        extra = sorted(set(actual) - set(expected))[:3]
        raise SlimError(f"{label} file set mismatch (missing={missing}, extra={extra})")
    for relative, path in actual.items():
        if sha256(path) != expected[relative]:
            raise SlimError(f"{label} hash mismatch: {relative}")


def _load_json(path: Path, label: str) -> dict:
    _regular_file(path, label)
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise SlimError(f"invalid {label}: {exc}") from exc
    if not isinstance(value, dict):
        raise SlimError(f"invalid {label}: expected an object")
    return value


def _load_toml(path: Path) -> dict:
    _regular_file(path, "task.toml")
    try:
        value = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
        raise SlimError(f"invalid task.toml: {exc}") from exc
    if not isinstance(value, dict):  # pragma: no cover - tomllib always returns a dict
        raise SlimError("invalid task.toml")
    return value


def _task_paths(profile: Profile) -> tuple[Path, Path]:
    domain, task = profile.task_id.split("/")
    task_root = Path("/media/user/data/agenthle") / domain / task / profile.variant
    return task_root, task_root.parent


def _verify_task_toml(task: dict, profile: Profile, provenance: dict) -> None:
    task_root, task_parent = _task_paths(profile)
    metadata = task.get("metadata")
    agent = task.get("agent")
    verifier = task.get("verifier")
    environment = task.get("environment")
    verifier_environment = verifier.get("environment") if isinstance(verifier, dict) else None
    artifacts = task.get("artifacts")
    if not isinstance(metadata, dict) or metadata != {
        "original_task_id": profile.task_id,
        "original_variant": profile.variant,
        "environment_fidelity": ORIGINAL_FIDELITY,
    }:
        raise SlimError("task.toml source identity or environment provenance mismatch")
    if agent != {
        "timeout_sec": provenance["original_timeout_sec"],
        "continue_until_timeout": False,
    }:
        raise SlimError("task.toml agent timeout/protocol mismatch")
    if not isinstance(verifier, dict) or verifier.get("timeout_sec") != provenance["original_timeout_sec"] or verifier.get("environment_mode") != "separate":
        raise SlimError("task.toml verifier protocol mismatch")
    expected_resources = {
        "build_timeout_sec": 3600,
        "cpus": provenance["original_cpus"],
        "memory_mb": provenance["original_memory_mb"],
        "storage_mb": provenance["declared_storage_mb"],
        "gpus": 0,
        "allow_internet": False,
    }
    if not isinstance(environment, dict) or environment != {
        **expected_resources,
        "workdir": str(task_parent),
    }:
        raise SlimError("task.toml agent environment/resource mismatch")
    if verifier_environment != expected_resources:
        raise SlimError("task.toml verifier environment/resource mismatch")
    if artifacts != [{"source": str(task_root / "output")}]:
        raise SlimError("task.toml artifact path mismatch")


def _verify_package_inventory(source: Path, provenance: dict) -> None:
    expected = {
        "instruction.md",
        "task.toml",
        "environment/Dockerfile",
        "tests/Dockerfile",
        "tests/provenance.json",
        "tests/runtime.py",
        "tests/test.sh",
    }
    for relative in _digest_map(provenance.get("public_sha256"), "public assets"):
        expected.add(f"environment/asset/{relative}")
        expected.add(f"tests/asset/{relative}")
    for relative in _digest_map(provenance.get("source_sha256"), "evaluator source"):
        expected.add(f"tests/source/{relative}")
    for relative in _digest_map(provenance.get("reference_sha256"), "isolated references"):
        expected.add(f"tests/reference/{relative}")
    actual = set(_regular_tree(source, "source package"))
    if actual != expected:
        missing = sorted(expected - actual)[:3]
        extra = sorted(actual - expected)[:3]
        raise SlimError(f"source package file set mismatch (missing={missing}, extra={extra})")


def verify_source_package(source: Path, profile_name: str) -> tuple[Profile, dict]:
    """Fail closed unless *source* is the expected generated package."""
    if profile_name not in PROFILES:
        raise SlimError(f"unsupported profile: {profile_name}")
    profile = PROFILES[profile_name]
    _regular_tree(source, "source package")
    anchors = (
        (source / "tests/provenance.json", profile.provenance_sha256, "provenance"),
        (source / "task.toml", profile.task_toml_sha256, "task.toml"),
        (source / "environment/Dockerfile", profile.environment_dockerfile_sha256, "environment Dockerfile"),
        (source / "tests/Dockerfile", profile.verifier_dockerfile_sha256, "verifier Dockerfile"),
    )
    for path, expected_digest, label in anchors:
        if sha256(_regular_file(path, label)) != expected_digest:
            raise SlimError(f"source {label} does not match the canonical profile digest")
    provenance_path = source / "tests/provenance.json"
    provenance = _load_json(provenance_path, "tests/provenance.json")
    expected_identity = {
        "schema_version": 1,
        "status": "generated",
        "task_id": profile.task_id,
        "original_variant": profile.variant,
        "base_image": ORIGINAL_IMAGE,
        "prompt_sha256": profile.prompt_sha256,
        "task_card_sha256": profile.task_card_sha256,
        "card_prompt_sha256": profile.card_prompt_sha256,
    }
    for key, expected in expected_identity.items():
        if provenance.get(key) != expected:
            raise SlimError(f"source provenance mismatch for {key}")
    for key in ("original_timeout_sec", "original_cpus", "original_memory_mb", "declared_storage_mb"):
        if type(provenance.get(key)) is not int or provenance[key] <= 0:
            raise SlimError(f"invalid source provenance field: {key}")

    task_root, _ = _task_paths(profile)
    instruction = _regular_file(source / "instruction.md", "instruction.md")
    if sha256(instruction) != profile.prompt_sha256:
        raise SlimError("instruction.md does not match original prompt provenance")
    task_card = source / "tests/source/tasks" / profile.task_id / "task_card.json"
    if sha256(_regular_file(task_card, "original task_card.json")) != profile.task_card_sha256:
        raise SlimError("original task card hash mismatch")
    card = _load_json(task_card, "original task_card.json")
    prompt = card.get("taskPrompt")
    if not isinstance(prompt, str) or hashlib.sha256(prompt.encode()).hexdigest() != profile.card_prompt_sha256:
        raise SlimError("original task-card prompt hash mismatch")

    _verify_tree(source / "environment/asset", provenance.get("public_sha256"), "agent public assets")
    _verify_tree(source / "tests/asset", provenance.get("public_sha256"), "verifier public assets")
    _verify_tree(source / "tests/source", provenance.get("source_sha256"), "original evaluator source")
    _verify_tree(source / "tests/reference", provenance.get("reference_sha256"), "isolated references")
    _verify_package_inventory(source, provenance)
    if sha256(_regular_file(source / "tests/runtime.py", "tests/runtime.py")) != RUNTIME_SHA256:
        raise SlimError("unrecognized verifier runtime")
    expected_test_sh = (
        "#!/bin/sh\n"
        "set -eu\n"
        "exec python3.12 /tests/runtime.py \\\n"
        "  --manifest /tests/provenance.json \\\n"
        "  --source-root /tests/source \\\n"
        f"  --task-root {task_root} \\\n"
        "  --reward /logs/verifier/reward.json \\\n"
        "  --status /logs/verifier/score_status.json\n"
    )
    test_sh = _regular_file(source / "tests/test.sh", "tests/test.sh")
    if test_sh.read_text(encoding="utf-8") != expected_test_sh:
        raise SlimError("unrecognized verifier test.sh")

    _verify_task_toml(_load_toml(source / "task.toml"), profile, provenance)
    for relative in ("environment/Dockerfile", "tests/Dockerfile"):
        dockerfile = _regular_file(source / relative, relative).read_text(encoding="utf-8")
        first = next((line.strip() for line in dockerfile.splitlines() if line.strip() and not line.lstrip().startswith("#")), "")
        if first != f"FROM {ORIGINAL_IMAGE}":
            raise SlimError(f"{relative} is not the generated ALE-base Dockerfile")
    return profile, provenance


def _read_template(profile_name: str, filename: str) -> str:
    path = PROFILE_ROOT / profile_name / filename
    text = _regular_file(path, f"profile template {filename}").read_text(encoding="utf-8")
    for marker in ("@TASK_ROOT@", "@TASK_PARENT@"):
        if marker not in text:
            raise SlimError(f"profile template {filename} is missing {marker}")
    if ORIGINAL_IMAGE in text:
        raise SlimError(f"profile template {filename} still uses the ALE base image")
    if "org.agenthle.environment-fidelity" not in text or "not-official-parity" not in text:
        raise SlimError(f"profile template {filename} lacks an explicit adaptation label")
    return text


def _render_templates(profile_name: str, profile: Profile) -> tuple[str, str]:
    task_root, task_parent = _task_paths(profile)
    rendered = []
    for filename in ("environment.Dockerfile", "verifier.Dockerfile"):
        text = _read_template(profile_name, filename)
        text = text.replace("@TASK_ROOT@", str(task_root)).replace("@TASK_PARENT@", str(task_parent))
        if re.search(r"@[A-Z][A-Z0-9_]*@", text):
            raise SlimError(f"unrendered placeholder in profile template {filename}")
        rendered.append(text)
    environment, verifier = rendered
    forbidden = ("/tests", "tests/", "reference/", "provenance.json", "runtime.py")
    if any(token in environment for token in forbidden):
        raise SlimError("agent environment template could expose verifier-only material")
    if "COPY --chown=user:user asset/" not in environment:
        raise SlimError("agent environment template does not copy the public asset tree")
    if "python3.12" not in verifier or "COPY --chown=user:user reference/" not in verifier:
        raise SlimError("verifier template lacks Python 3.12 or isolated references")
    return environment, verifier


def _adapt_task_toml(text: str, profile_name: str) -> str:
    if "environment_profile" in text:
        raise SlimError("task.toml already contains slim environment metadata")
    pattern = re.compile(
        rf'(?m)^environment_fidelity = "{re.escape(ORIGINAL_FIDELITY)}"$'
    )
    replacement = (
        f'environment_fidelity = "{SLIM_FIDELITY}"\n'
        f'environment_profile = "{profile_name}"'
    )
    adapted, count = pattern.subn(replacement, text)
    if count != 1:
        raise SlimError("task.toml does not contain exactly one original fidelity label")
    return adapted


def _package_hashes(root: Path) -> dict[str, str]:
    return {relative: sha256(path) for relative, path in _regular_tree(root, "package").items()}


def create_slim_package(source: Path, output: Path, profile_name: str) -> Path:
    """Verify and copy *source* to a new slim package at *output*."""
    if source.is_symlink():
        raise SlimError(f"source package may not be a symlink: {source}")
    source = source.resolve()
    if output.exists() or output.is_symlink():
        raise SlimError(f"output already exists: {output}")
    output = output.resolve(strict=False)
    if (
        output == Path("/")
        or output == source
        or output.is_relative_to(source)
        or source.is_relative_to(output)
    ):
        raise SlimError(f"unsafe output location: {output}")
    profile, _ = verify_source_package(source, profile_name)
    environment, verifier = _render_templates(profile_name, profile)
    before = _package_hashes(source)

    output.parent.mkdir(parents=True, exist_ok=True)
    staged = Path(tempfile.mkdtemp(prefix=f".{output.name}.slim-", dir=output.parent))
    try:
        os.rmdir(staged)
        shutil.copytree(source, staged, symlinks=True)
        (staged / "environment/Dockerfile").write_text(environment, encoding="utf-8")
        (staged / "tests/Dockerfile").write_text(verifier, encoding="utf-8")
        task_toml_path = staged / "task.toml"
        task_toml_path.write_text(
            _adapt_task_toml(task_toml_path.read_text(encoding="utf-8"), profile_name),
            encoding="utf-8",
        )

        after = _package_hashes(staged)
        allowed = {"environment/Dockerfile", "tests/Dockerfile", "task.toml"}
        if set(before) != set(after) or any(
            before[name] != after[name] for name in before if name not in allowed
        ):
            raise SlimError("copied package changed outside the allowed adaptation files")
        if any(before[name] == after[name] for name in allowed):
            raise SlimError("an expected adaptation file was not changed")
        adapted = _load_toml(task_toml_path)
        metadata = adapted.get("metadata", {})
        if metadata.get("environment_fidelity") != SLIM_FIDELITY or metadata.get("environment_profile") != profile_name:
            raise SlimError("adapted task.toml environment metadata mismatch")
        if output.exists() or output.is_symlink():
            raise SlimError(f"output appeared during conversion: {output}")
        staged.replace(output)
    except Exception:
        if staged.exists() or staged.is_symlink():
            shutil.rmtree(staged, ignore_errors=True)
        raise
    return output


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-package", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--profile", required=True, choices=sorted(PROFILES))
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        output = create_slim_package(args.source_package, args.output, args.profile)
    except (OSError, UnicodeError, SlimError) as exc:
        parser.error(str(exc))
    print(json.dumps({"output": str(output), "profile": args.profile}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
