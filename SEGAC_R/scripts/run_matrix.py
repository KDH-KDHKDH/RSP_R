from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
for path in [PROJECT_ROOT / "src", PROJECT_ROOT]:
    path_text = str(path)
    if path_text not in sys.path:
        sys.path.insert(0, path_text)

from segac_r.app.experiment import run_matrix  # noqa: E402


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Run python SEGAC_R/scripts/run_matrix.py <matrix-config>")
    run_matrix(sys.argv[1])


if __name__ == "__main__":
    main()
