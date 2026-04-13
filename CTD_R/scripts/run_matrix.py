from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from ctd_r.app.experiment import run_matrix


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python CTD_R/scripts/run_matrix.py <config.yaml>")
    run_matrix(sys.argv[1])
