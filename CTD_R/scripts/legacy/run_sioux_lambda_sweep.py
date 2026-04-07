from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from ctd_r.legacy.sioux_lambda_sweep_config import load_sioux_lambda_sweep_config
from ctd_r.legacy.sioux_lambda_sweep_runner import execute_sioux_lambda_variance_scan, write_graph_summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the CTD Phase 3 Sioux Falls lambda-variance scan.")
    parser.add_argument("config_path", type=Path, help="Path to the Sioux Falls lambda-scan JSON config.")
    args = parser.parse_args()

    config = load_sioux_lambda_sweep_config(args.config_path)
    summary = execute_sioux_lambda_variance_scan(config)
    write_graph_summary(summary, config.output_path)
    print(f"wrote sioux lambda sweep summary to {config.output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
