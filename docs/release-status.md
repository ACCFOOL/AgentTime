# Release scope and validation

This initial release contains execution source, a task-name inventory, brief task explanations and four selected trajectory excerpts. It does not contain full task assets, complete logs, model responses from the full experiment, hidden reference answers, judge ratings or experiment scores.

The framework comes from the local Harbor execution source. Qwen/DeepSeek components come from the local deployment adapter source; ALE components were read from the corresponding server deployment. This is a curated snapshot, not an immutable manifest proving that every historical trial used exactly these bytes. Private host paths were replaced with `/srv/agenttime` and `/srv/agenttime-host`; credentials and deployment result/config files were not copied.

Validation performed for this release:

- Python syntax parsing of every shipped Python source.
- Import of the vendored `harbor.job.Job`, config schema and budget helper in the existing experiment Python environment.
- Offline entry-point tests for config preparation, no implicit execution, overwrite refusal, missing task rejection and rejection of a fixed 45-minute substitute for the dynamic scenario.
- Inventory reconciliation: 40 LHTB + 12 ALE + 30 domain-collection task IDs, all unique.
- Verification that each trace excerpt is a selected record from an archived full, uncompressed input, with its source hash and record IDs retained.
- Screening for credentials, private server addresses, full experiment result files and unintended dataset assets.

No new paid model calls, Docker/VM benchmark execution, full clean-machine install, or end-to-end numerical reproduction was performed for this release. The adapter snapshots still need their runtime distributions, private control receipts, site integration and task assets. The running guide makes these prerequisites explicit.
