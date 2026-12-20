# Submission Format

A valid **submission directory** must contain:

- `controller.py`
- `metadata.json`

By convention, local runs may use a directory named `submission/`, but the evaluator accepts **any directory path** that contains those two files.

## controller.py requirement

`controller.py` must expose either:

- `build_controller()`, returning an object with `reset()` and `act(obs)`, or
- a `SubmissionController` class implementing `reset()` and `act(obs)`

The evaluator creates a **fresh controller instance per episode**.

## metadata.json required fields

- `method_name`
- `authoring_strategy`
- `uses_learning`
- `external_dependencies`
- `notes`

`external_dependencies` must be a JSON list.
`uses_learning` must be a JSON boolean.

## Optional files

- `assets/*`
- `report.md`
- `training_code/*`

The hidden evaluator does **not** install extra packages beyond the pinned runtime. Any extra code needed by `controller.py` should be vendored into the submission directory or otherwise available in the pinned environment.
