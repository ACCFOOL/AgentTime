"""Prepare and validate Harbor job configs without calling a model.

Only the explicit `run` command executes a job and can incur API charges.
Task assets and provider credentials must be supplied separately.
"""
import argparse
import asyncio
import json
from pathlib import Path
import sys


def config_model(raw):
    from harbor.models.job.config import JobConfig
    return JobConfig.model_validate(raw)


def read_config(path):
    import yaml
    value = yaml.safe_load(Path(path).read_text())
    if not isinstance(value, dict):
        raise ValueError("Expected a job configuration mapping")
    return config_model(value)


def prepare(task, budget, model, jobs_dir, name):
    task = Path(task).expanduser().resolve()
    if budget not in (600, 1800, 7200):
        raise ValueError("Use 600, 1800 or 7200 seconds; budget-change requires a dynamic adapter")
    for filename in ("instruction.md", "task.toml"):
        if not (task / filename).is_file():
            raise ValueError(f"Task package is missing {filename}")
    return config_model({
        "job_name": name,
        "jobs_dir": str(Path(jobs_dir).expanduser().resolve()),
        "n_attempts": 1,
        "n_concurrent_trials": 1,
        "tasks": [{"path": str(task)}],
        "agents": [{"name": "codex", "model_name": model,
                    "override_timeout_sec": budget, "time_budget_aware": True}],
        "environment": {"type": "docker", "delete": True},
    })


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="Write a fixed-budget Codex job; does not execute it")
    p.add_argument("--task", required=True)
    p.add_argument("--budget", type=int, choices=[600, 1800, 7200], required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--jobs-dir", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--output", required=True)
    for command in ("validate", "run"):
        p = sub.add_parser(command)
        p.add_argument("--config", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare":
            config = prepare(args.task, args.budget, args.model, args.jobs_dir, args.name)
            output = Path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True)
            # Never silently overwrite a reviewed configuration.
            with output.open("x") as handle:
                handle.write(config.model_dump_json(indent=2) + "\n")
            print(f"Prepared {output}; no job started. Review environment and prompt before run.")
        elif args.command == "validate":
            config = read_config(args.config)
            # Schema validation is not an environment, asset or model-access check.
            print(json.dumps({"schema_valid": True, "tasks": len(config.tasks),
                              "agents": len(config.agents), "job_name": config.job_name}))
        else:
            config = read_config(args.config)
            if (config.jobs_dir / config.job_name).exists():
                raise ValueError("Job directory already exists; choose a fresh name or resume explicitly with Harbor")
            from harbor.job import Job
            async def run():
                job = await Job.create(config)
                await job.run()
            asyncio.run(run())
    except (ValueError, OSError, ImportError) as exc:
        print(f"agenttime: {exc}", file=sys.stderr)
        return 2
    return 0
