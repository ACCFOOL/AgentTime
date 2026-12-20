"""Task-bound public input mount, alongside the existing isolated snapshot provider."""

from pathlib import Path

from task3_full46_environment import Full46ArtifactEnvironment

from registry import BASE, TASK_INFO


class PathologyEnvironment(Full46ArtifactEnvironment):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        task = self.environment_dir.parent.name
        if not self._snapshot_agent or TASK_INFO.get(task, {}).get('kind') != 'path':
            raise ValueError(
                "Public slide mount is restricted to the selected Agent task"
            )
        INPUT = BASE / 'inputs' / task
        if INPUT.resolve() != INPUT or {p.name for p in INPUT.iterdir()} != {
            "slide.tif",
            "manifest.json",
        }:
            raise ValueError("Unexpected public slide directory contents")
        if any(p.is_symlink() or not p.is_file() for p in INPUT.iterdir()):
            raise ValueError("Slide input must contain regular files only")
        if any(m["target"].startswith("/data") for m in self._mounts):
            raise ValueError("Conflicting public data mount")
        self._mounts.append(
            {
                "type": "bind",
                "source": str(INPUT),
                "target": "/data/slide/current",
                "read_only": True,
            }
        )
