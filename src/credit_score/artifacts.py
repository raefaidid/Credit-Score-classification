"""Artifact manifest, hashes and persisted results."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from credit_score import config


def data_hash(frame: pd.DataFrame) -> str:
    hashed = pd.util.hash_pandas_object(frame, index=True).to_numpy()
    return hashlib.sha256(hashed.tobytes()).hexdigest()[:16]


def load_manifest(manifest_path: Path | None = None) -> dict:
    path = manifest_path or config.MANIFEST_PATH
    if not path.exists():
        return {"artifacts": []}
    return json.loads(path.read_text(encoding="utf-8"))


def record_artifact(
    stage: str,
    path: Path | str,
    params: dict,
    *,
    seed: int,
    rows: int,
    columns: int,
    manifest_path: Path | None = None,
) -> dict:
    manifest_file = manifest_path or config.MANIFEST_PATH
    manifest_file.parent.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest(manifest_file)
    entry = {
        "stage": stage,
        "path": str(path),
        "params": params,
        "seed": seed,
        "rows": rows,
        "columns": columns,
        "created_at": datetime.now(UTC).isoformat(),
    }
    manifest.setdefault("artifacts", []).append(entry)
    manifest_file.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return entry


def save_result(key: str, payload: dict, path: Path | str) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return destination


def load_result(path: Path | str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def cache_key(stage: str, frame: pd.DataFrame, params: dict, seed: int) -> str:
    payload = json.dumps({"stage": stage, "hash": data_hash(frame), "params": params, "seed": seed})
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
