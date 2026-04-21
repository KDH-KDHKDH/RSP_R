from __future__ import annotations

import argparse
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from rsp_frontend import write_bundle


def main() -> int:
    parser = argparse.ArgumentParser(description="Serve the static frontend explorer.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-build", action="store_true", help="Skip rebuilding the JSON bundle before serving.")
    args = parser.parse_args()

    web_root = PROJECT_ROOT / "web"
    bundle_path = web_root / "data" / "result_explorer_bundle.json"
    if not args.no_build:
        write_bundle(bundle_path)

    os.chdir(web_root)
    server = ThreadingHTTPServer((args.host, args.port), SimpleHTTPRequestHandler)
    print(f"http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        return 0
    finally:
        server.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
