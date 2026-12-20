# AgentTime

Execution code, an **82-task inventory**, and **four short trajectory excerpts** for studying how agents plan and act under time budgets.

**Start with [concrete task examples](docs/task-examples.md).** They explain what an agent must deliver, which choices consume time, and how the same task exposes different time-management decisions. The [trace viewer](examples/index.html) connects these choices to recorded plans, clock checks, and progress messages; download the repository and open it locally.

## Included in this release

- [Execution entry point](src/agenttime/cli.py): prepare, validate, and execute a fixed-budget Harbor job using a separately supplied task package.
- [Harbor runtime source](runtime/harbor): the local execution snapshot with active-time accounting, time-budget instructions, deadline handling, and verification integration.
- [Agent and environment adapter snapshots](adapters): Qwen Max/Flash, DeepSeek, ALE, and domain-specific execution components.
- [Task inventory](tasks/README.md): all 82 selected task IDs, names, and source collections; also available as [CSV](tasks/catalog.csv).
- [Four selected trace excerpts](examples/README.md): plans, a few time-tool returns, and two progress messages per run.
- [Running guide](docs/running.md) and [time-budget protocol](docs/protocol.md).

**Full task assets, complete experiment logs, hidden grader materials, judge ratings, and aggregate or per-task experiment scores are not included.** The four excerpts are illustrative selections, not complete traces or an evaluation dataset.

## Install and check

Use Python 3.12 or newer in an isolated environment:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ./runtime/harbor
python -m pip install -e .
python -m agenttime --help
python -m unittest discover -s tests -v
```

The offline checks do not call a model or run a benchmark task. See [validation and release scope](docs/release-status.md) for what was actually verified.

## Run a supplied task

```bash
python -m agenttime prepare \
  --task /absolute/path/to/your/harbor-task \
  --budget 600 --model YOUR_MODEL_ID \
  --jobs-dir /absolute/path/to/private-runs \
  --name first-run --output /absolute/path/to/private-job.json

python -m agenttime validate --config /absolute/path/to/private-job.json
# After configuring the task environment and provider authentication:
python -m agenttime run --config /absolute/path/to/private-job.json
```

`prepare` only writes a configuration. `run` starts execution and can incur provider fees. The generated configuration uses the included Harbor budget prompt and a basic Docker environment; it does not reconstruct the paper's task-specific images, private verifier or model-only networking. For those requirements, and for the 60→45-minute condition, follow the [running guide](docs/running.md).

## Repository map

```text
src/agenttime/       execution CLI
runtime/harbor/      framework source snapshot
adapters/           execution adapter source snapshots
tasks/             inventory only; no input assets
examples/          four short, selected excerpts and HTML viewer
docs/              task explanations, protocol, running and release scope
tests/             offline entry-point checks
```

Upstream Harbor code retains its Apache-2.0 license. See [NOTICE](NOTICE) for the scope of the source snapshot and attribution. Model clients, task assets and upstream benchmarks retain their own terms and are acquired separately.
