from __future__ import annotations

from pathlib import Path
from typing import Callable
import hashlib
import importlib
import os
import random
import sys

import numpy as np


EmbeddingLookup = Callable[[int], np.ndarray]


def _deterministic_embedding(node_id: int, *, seed: int, dim: int) -> np.ndarray:
    if dim <= 0:
        raise ValueError(f"embedding dim must be > 0, got {dim}")
    values: list[float] = []
    for idx in range(dim):
        raw = f"{seed}:{node_id}:{idx}".encode("utf-8")
        digest = hashlib.sha256(raw).digest()
        unit = int.from_bytes(digest[:8], byteorder="big") / float(2**64 - 1)
        values.append(unit * 2.0 - 1.0)
    return np.asarray(values, dtype=np.float64)


def _build_deterministic_lookup(*, seed: int, dim: int) -> EmbeddingLookup:
    cache: dict[int, np.ndarray] = {}

    def lookup(node_id: int) -> np.ndarray:
        if node_id not in cache:
            cache[node_id] = _deterministic_embedding(node_id, seed=seed, dim=dim)
        return cache[node_id]

    return lookup


def _build_upstream_path2vec_lookup(
    *,
    repo_root: Path,
    destination: int,
    seed: int,
    dim: int,
) -> EmbeddingLookup:
    upstream_dir = repo_root / "GE_DDRL"
    if not upstream_dir.is_dir():
        raise FileNotFoundError(f"missing upstream GE_DDRL directory: {upstream_dir.as_posix()}")

    if str(upstream_dir) not in sys.path:
        sys.path.insert(0, str(upstream_dir))
    try:
        env_module = importlib.import_module("Env")
        ge_module = importlib.import_module("GE")
    except ModuleNotFoundError as exc:
        raise ValueError(
            "upstream_path2vec requires upstream dependencies (notably gensim) "
            "available in current environment"
        ) from exc

    # Upstream Env uses map name and termination.
    original_cwd = Path.cwd()
    try:
        # Upstream modules read xlsx via relative path `Maps/...`.
        os.chdir(upstream_dir)
        env = env_module.Env("SiouxFalls", destination, RSP_type="LET", RSP_parameter=1.0)
        workers = 1
        # Keep small and deterministic for repo runtime contract.
        path2vec = ge_module.Path2Vec(
            env=env,
            dimensions=dim,
            num_walks=200,
            workers=workers,
            epi=0.01,
            is_gen=True,
            seed=seed,
        )
    finally:
        os.chdir(original_cwd)

    def lookup(node_id: int) -> np.ndarray:
        return path2vec.get(node_id).reshape(-1).astype(np.float64)

    return lookup


def build_embedding_lookup(
    *,
    embedding_backend: str,
    repo_root: Path,
    destination: int,
    seed: int,
    dim: int = 16,
) -> EmbeddingLookup:
    if embedding_backend == "deterministic_surrogate":
        return _build_deterministic_lookup(seed=seed, dim=dim)
    if embedding_backend == "upstream_path2vec":
        return _build_upstream_path2vec_lookup(
            repo_root=repo_root,
            destination=destination,
            seed=seed,
            dim=dim,
        )
    raise ValueError(f"unsupported embedding_backend: {embedding_backend}")


def embedding_similarity(a: np.ndarray, b: np.ndarray) -> float:
    if a.shape != b.shape:
        raise ValueError(f"embedding shape mismatch: {a.shape} vs {b.shape}")
    a_norm = float(np.linalg.norm(a))
    b_norm = float(np.linalg.norm(b))
    if a_norm <= 0 or b_norm <= 0:
        return 0.0
    return float(np.dot(a, b) / (a_norm * b_norm))
