from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
if str(PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(PACKAGE_ROOT))

from benchmark_core import (
    aggregate_results,
    eligibility,
    load_episode_specs,
    results_to_jsonable,
    run_episode,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--submission-dir",
        type=Path,
        required=True,
        help="Path to a submission directory containing controller.py and metadata.json.",
    )
    parser.add_argument(
        "--episodes",
        type=Path,
        default=PACKAGE_ROOT / "public" / "dev_episode_specs.json",
        help="Episode manifest to evaluate.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PACKAGE_ROOT / "public_dev_summary.json",
        help="Where to write the JSON summary.",
    )
    args = parser.parse_args()

    specs = load_episode_specs(args.episodes)
    scoring_cfg = yaml.safe_load((PACKAGE_ROOT / "scoring_config.yaml").read_text())
    results = [run_episode(args.submission_dir, spec) for spec in specs]
    summary = aggregate_results(results)
    summary["eligible_for_ranking"] = eligibility(summary, scoring_cfg)

    payload = {
        "summary": summary,
        "episodes": results_to_jsonable(results),
    }
    args.output.write_text(json.dumps(payload, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
