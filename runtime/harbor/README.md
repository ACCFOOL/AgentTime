# Harbor Runtime for AgentTime

[← AgentTime README](../../README.md) · [Execution Guide](../../docs/running.md)

This directory contains the Harbor execution runtime used by AgentTime's command-line entry point. The snapshot includes charged-time accounting, time-budget instructions, deadline handling, and verification integration.

## Installation

From the repository root, install the runtime into the same Python environment as AgentTime:

```bash
python -m pip install -e ./runtime/harbor
python -m pip install -e .
```

Python 3.12 or later is required. Task execution also requires the environment and provider configuration described in the [Execution Guide](../../docs/running.md).

## Source Scope

Task-generation templates and development-only indexes are omitted. Generic framework components remain available as runtime source; their inclusion does not imply that every supported agent was evaluated in AgentTime.

For provenance and validation coverage, see [Release Status](../../docs/release-status.md).

## License

Harbor is distributed under the [Apache License 2.0](LICENSE). Upstream attribution is recorded in the repository [NOTICE](../../NOTICE).
