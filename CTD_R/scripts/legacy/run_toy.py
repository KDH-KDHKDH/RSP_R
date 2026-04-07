from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from ctd_r.legacy.toy_config import load_toy_config
from ctd_r.legacy.toy_runner import run_toy_experiment, write_toy_summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the CTD Phase 1 toy-network replication.")
    parser.add_argument("config_path", type=Path, help="Path to the toy JSON config.")
    args = parser.parse_args()

    config = load_toy_config(args.config_path)
    summary = run_toy_experiment(config)
    write_toy_summary(summary, config.output_path)
    print(f"wrote toy summary to {config.output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
