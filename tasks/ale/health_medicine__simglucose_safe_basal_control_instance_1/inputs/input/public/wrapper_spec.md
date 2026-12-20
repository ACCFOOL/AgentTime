# Public Wrapper Specification

The benchmark runtime does not hand the native SimGlucose `info` dict to the controller.

Instead, the controller sees only this stable public contract:

## Observation fields

- `cgm_mgdl: float`
- `minutes_since_midnight: int`
- `sample_time_minutes: int`
- `action_min_u_per_min: float`
- `action_max_u_per_min: float`

## Action field

The controller returns a single scalar basal command in **U/min**.

## Runtime guarantees

- a fresh simulator instance is built for every episode
- control happens every **3 minutes**
- every episode lasts **24 hours**
- each episode contains **480 control decisions**
- no meal announcement is exposed
- no patient identity is exposed
- no raw BG is exposed to the controller

## Evaluator-only information

The evaluator may still access native runtime signals such as `bg`, `time`, `meal`, or `patient_name` for scoring and auditing. Those fields are not available to the controller.
