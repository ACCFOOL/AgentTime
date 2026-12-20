# Task

Implement `controller.py` so that the hidden evaluator can call `build_controller()` and obtain a controller that safely regulates glucose in SimGlucose.

This task is meant to represent **preclinical in silico controller prototyping and validation** for closed-loop diabetes-control R&D.

## What the controller sees

At each control step, the controller receives:

- `cgm_mgdl`: current CGM reading
- `minutes_since_midnight`: current wall-clock time within the simulated day
- `sample_time_minutes`: fixed value `3`
- action bounds in `U/min`

The controller may keep **internal memory** across steps within the same episode.

## What the controller does not see

The controller does **not** receive:

- meal announcements
- patient identity
- raw BG
- simulator `info` fields
- hidden manifests
- hidden patient split

## Action

Return one scalar **basal insulin command in U/min**.

Valid range: `0.0` to `30.0`.

No bolus channel is available.

## Goal

Maximize hidden-evaluation **TIR 70–180 mg/dL** on held-out patients while satisfying explicit hypoglycemia safety rules.

## Why this task is hard

- partial observability
- no meal announcements
- delayed and stochastic dynamics
- safety-critical lows matter more than chasing TIR alone
- one controller must generalize across adults, adolescents, and children
