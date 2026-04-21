from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from rsp_frontend import write_bundle


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the static frontend explorer bundle from official benchmark results.")
    parser.add_argument(
        "--output",
        default=str(PROJECT_ROOT / "web" / "data" / "result_explorer_bundle.json"),
        help="Output JSON bundle path.",
    )
    parser.add_argument(
        "--map",
        action="append",
        dest="maps",
        help="Optional map id filter. Repeat to build more than one map.",
    )
    args = parser.parse_args()

    bundle = write_bundle(args.output, map_ids=args.maps)
    print(Path(args.output).resolve())
    print(f"maps={len(bundle['maps'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
