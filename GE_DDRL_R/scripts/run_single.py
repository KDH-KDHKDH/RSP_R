from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from ge_ddrl_r.app.runner import run_single  # noqa: E402


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Run python GE_DDRL_R/scripts/run_single.py <run-config>")
    run_single(sys.argv[1])


if __name__ == "__main__":
    main()
