from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from ctd_r.legacy.graph_algorithms import compare_algorithms, write_graph_summary
from ctd_r.legacy.graph_config import load_graph_config


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the CTD Phase 2 small-graph comparison.")
    parser.add_argument("config_path", type=Path, help="Path to the Phase 2 graph JSON config.")
    args = parser.parse_args()

    config = load_graph_config(args.config_path)
    summary = compare_algorithms(config)
    write_graph_summary(summary, config.output_path)
    print(f"wrote comparison summary to {config.output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
