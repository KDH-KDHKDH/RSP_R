from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from gp4_r.app.runner import run_matrix  # noqa: E402


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Run python GP4_R/scripts/run_matrix.py <matrix-config>")
    run_matrix(sys.argv[1])


if __name__ == "__main__":
    main()
