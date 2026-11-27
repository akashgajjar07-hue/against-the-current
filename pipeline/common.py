"""Shared helpers: repo-relative paths, JSON envelope, hashing, timestamps.

No absolute paths: everything resolves from this file's location.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
SNAPSHOT_DIR = DATA_DIR / "snapshots"
EVIDENCE_SRC_DIR = DATA_DIR / "evidence"
GEO_RAW_DIR = DATA_DIR / "geo" / "raw"
SITE_DATA = REPO_ROOT / "site" / "data"
SIGNAL_OUT = SITE_DATA / "signal"
GEO_OUT = SITE_DATA / "geo"
EVIDENCE_OUT = SITE_DATA / "evidence"

MAX_SITE_FILE_BYTES = 500 * 1024  # CONTRACTS section 3


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def utc_today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path: Path) -> str:
    """Repo-relative POSIX path for manifests and meta fields."""
    try:
        return Path(path).resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return Path(path).name


def envelope(
    file_id: str,
    provenance: str,
    generator: str,
    source: str,
    data: Any,
    notes: list[str] | None = None,
    **extra_meta: Any,
) -> dict:
    meta = {
        "id": file_id,
        "provenance": provenance,
        "generated_at": utc_now_iso(),
        "generator": generator,
        "source": source,
        "notes": list(notes or []),
    }
    meta.update(extra_meta)
    return {"meta": meta, "data": data}


def write_json(path: Path, obj: Any, max_bytes: int | None = MAX_SITE_FILE_BYTES, indent: int | None = None) -> int:
    """Atomic JSON write. Compact by default (site files have a size budget)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if indent is None:
        text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    else:
        text = json.dumps(obj, ensure_ascii=False, indent=indent, allow_nan=False)
    size = len(text.encode("utf-8"))
    if max_bytes is not None and size > max_bytes:
        raise ValueError(f"{rel(path)} would be {size} bytes (> {max_bytes}); refusing to write")
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp_", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)
    return size


def read_json(path: Path) -> Any:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)
