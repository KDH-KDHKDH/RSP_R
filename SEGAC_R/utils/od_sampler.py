"""Utilities for sampling OD pairs from a graph.

This module is intentionally simple:
- BFS computes the shortest hop count on the directed graph.
- rejection sampling keeps only reachable OD pairs with enough hop distance.
- formatting helpers print the sampled pairs directly in config-ready YAML.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import random
from typing import Iterable, List, Optional, Sequence, Tuple

from utils.map_info import MapInfo
from utils.torch_utils import set_seed

ODPair = Tuple[int, int]


@dataclass(frozen=True)
class ODSampleStats:
    num_requested: int
    num_sampled: int
    num_tries: int
    num_reject_same: int
    num_reject_unreachable: int
    num_reject_too_close: int
    hop_min: int
    hop_max: int
    hop_mean: float


def shortest_hops(
    map_info: MapInfo,
    origin: int,
    destination: int,
    hop_cap: Optional[int] = None,
) -> Optional[int]:
    """Return the shortest directed hop count, or `None` if unreachable."""

    if origin == destination:
        return 0

    visited = [False] * (int(map_info.n_node) + 1)
    queue = deque([(int(origin), 0)])
    visited[int(origin)] = True

    while queue:
        node, depth = queue.popleft()
        if hop_cap is not None and depth >= int(hop_cap):
            continue
        for next_node in map_info.get_next_nodes(node):
            if visited[next_node]:
                continue
            if next_node == destination:
                return depth + 1
            visited[next_node] = True
            queue.append((next_node, depth + 1))
    return None


def _summarize_hops(hop_values: Sequence[int]) -> tuple[int, int, float]:
    if not hop_values:
        return 0, 0, 0.0
    return min(hop_values), max(hop_values), float(sum(hop_values) / len(hop_values))


def sample_od_pairs(
    map_info: MapInfo,
    num_pairs: int,
    min_hops: int = 0,
    max_tries: int = 200000,
) -> tuple[List[ODPair], ODSampleStats]:
    """Sample unique OD pairs with rejection rules.

    Rules:
    - origin and destination must differ
    - destination must be reachable from origin
    - shortest hop count must be at least `min_hops`
    """

    pair_limit = int(num_pairs)
    min_hops = int(min_hops)
    max_tries = int(max_tries)
    n_node = int(map_info.n_node)

    sampled_pairs: List[ODPair] = []
    sampled_hops: List[int] = []
    seen_pairs: set[ODPair] = set()

    reject_same = 0
    reject_unreachable = 0
    reject_too_close = 0
    tries = 0
    fast_hop_cap = max(min_hops - 1, 0)

    while len(sampled_pairs) < pair_limit and tries < max_tries:
        tries += 1
        origin = random.randint(1, n_node)
        destination = random.randint(1, n_node)
        pair = (origin, destination)

        if origin == destination:
            reject_same += 1
            continue
        if pair in seen_pairs:
            continue

        if min_hops > 0:
            quick_hops = shortest_hops(map_info, origin, destination, hop_cap=fast_hop_cap)
            if quick_hops is not None and quick_hops < min_hops:
                reject_too_close += 1
                continue

        hops = shortest_hops(map_info, origin, destination)
        if hops is None:
            reject_unreachable += 1
            continue
        if hops < min_hops:
            reject_too_close += 1
            continue

        seen_pairs.add(pair)
        sampled_pairs.append(pair)
        sampled_hops.append(hops)

    hop_min, hop_max, hop_mean = _summarize_hops(sampled_hops)
    stats = ODSampleStats(
        num_requested=pair_limit,
        num_sampled=len(sampled_pairs),
        num_tries=tries,
        num_reject_same=reject_same,
        num_reject_unreachable=reject_unreachable,
        num_reject_too_close=reject_too_close,
        hop_min=hop_min,
        hop_max=hop_max,
        hop_mean=hop_mean,
    )
    return sampled_pairs, stats


def split_train_eval(pairs: Sequence[ODPair], n_train: int) -> tuple[List[ODPair], List[ODPair]]:
    """Split sampled pairs into train and eval sections."""

    cut = max(0, int(n_train))
    return list(pairs[:cut]), list(pairs[cut:])


def to_yaml_block(train_pairs: Iterable[ODPair], eval_pairs: Iterable[ODPair]) -> str:
    """Format OD pairs into the config schema used by the project."""

    lines = ["ods:", "  train:"]
    for origin, destination in train_pairs:
        lines.append(f"    - [{origin}, {destination}]")
    lines.append("  eval:")
    for origin, destination in eval_pairs:
        lines.append(f"    - [{origin}, {destination}]")
    return "\n".join(lines)


def main() -> None:
    """Manual sampling helper for building a config block."""

    csv_path = "maps/Anaheim_network.csv"
    is_multi = True
    num_pairs = 100
    min_hops = 20
    max_tries = 200000
    shuffle_pairs = False
    n_train = 50
    seed = 0
    deterministic = False

    set_seed(seed, deterministic=deterministic)
    map_info = MapInfo(csv_path, is_multi=is_multi)
    sampled_pairs, stats = sample_od_pairs(
        map_info=map_info,
        num_pairs=num_pairs,
        min_hops=min_hops,
        max_tries=max_tries,
    )

    if shuffle_pairs:
        random.shuffle(sampled_pairs)
    train_pairs, eval_pairs = split_train_eval(sampled_pairs, n_train=n_train)

    print(f"[od_sampler] csv={csv_path} | n_node={map_info.n_node} | n_edge={map_info.n_edge}")
    print(f"[od_sampler] requested={stats.num_requested} | sampled={stats.num_sampled} | tries={stats.num_tries}")
    print(
        "[od_sampler] "
        f"reject_same={stats.num_reject_same} | "
        f"reject_unreachable={stats.num_reject_unreachable} | "
        f"reject_too_close={stats.num_reject_too_close}"
    )
    print(f"[od_sampler] hop_min={stats.hop_min} | hop_max={stats.hop_max} | hop_mean={stats.hop_mean:.2f}")
    print("\n# ---- paste into config.yaml ----")
    print(to_yaml_block(train_pairs, eval_pairs))


if __name__ == "__main__":
    main()
