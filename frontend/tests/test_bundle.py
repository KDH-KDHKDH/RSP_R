from __future__ import annotations

import json
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from rsp_frontend.bundle import load_map_configs


def test_load_map_configs_lists_maintained_maps() -> None:
    configs = load_map_configs()
    map_ids = {config.map_id for config in configs}
    assert "siouxfalls" in map_ids
    assert "anaheim" in map_ids


def test_map_configs_use_official_eval_refs() -> None:
    configs = {config.map_id: config for config in load_map_configs(include_disabled=True)}
    assert configs["siouxfalls"].exposed_ods_refs == ("shared_train_10", "shared_eval_10")
    assert configs["anaheim"].exposed_ods_refs == (
        "ge_ddrl_anaheim_dest30_train_19",
        "ge_ddrl_anaheim_dest30_eval_18",
    )


def test_checked_in_bundle_exists_for_enabled_map() -> None:
    bundle_path = PROJECT_ROOT / "web" / "data" / "result_explorer_bundle.json"
    payload = json.loads(bundle_path.read_text(encoding="utf-8"))
    map_ids = [item["map_id"] for item in payload["maps"]]
    assert map_ids == ["siouxfalls", "anaheim"]
