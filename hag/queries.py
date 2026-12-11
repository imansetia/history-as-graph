"""Gallery query loader, parameter validator, and runner for History as Graph (R-10..R-12)."""
from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime
import json
from pathlib import Path
from typing import Any

from hag.validate import ERAS, ID_RE, ISO_DATE_RE

REPO_ROOT = Path(__file__).resolve().parent.parent
QUERIES_DIR = REPO_ROOT / "queries"
GALLERY_PATH = QUERIES_DIR / "gallery.json"


def _validate_param(name: str, param_type: str, value: Any) -> str:
    if not isinstance(value, str):
        raise ValueError(f"Parameter '{name}' must be a string")
    if param_type == "date":
        if not ISO_DATE_RE.match(value):
            raise ValueError(f"Parameter '{name}' must be an ISO date YYYY-MM-DD, got {value!r}")
        try:
            date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError(f"Parameter '{name}' is not a valid calendar date: {value!r}") from exc
        return value
    if param_type == "qid":
        if not ID_RE.match(value):
            raise ValueError(
                f"Parameter '{name}' must match ^Q\\d+$ or ^cur:[a-z0-9-]+$, got {value!r}"
            )
        return value
    if param_type == "era":
        if value not in ERAS:
            raise ValueError(f"Parameter '{name}' must be one of {sorted(ERAS)}, got {value!r}")
        return value
    raise ValueError(f"Unsupported parameter type {param_type!r} for '{name}'")


def _jsonify(value: Any) -> Any:
    """Recursively convert date/datetime objects to ISO strings for JSON serialization."""
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, list):
        return [_jsonify(item) for item in value]
    if isinstance(value, dict):
        return {k: _jsonify(v) for k, v in value.items()}
    return value


def load_gallery(
    gallery_path: Path = GALLERY_PATH,
    queries_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Load gallery.json entries and attach the Cypher source text from each .cypher file."""
    gallery_path = Path(gallery_path)
    base_dir = Path(queries_dir) if queries_dir is not None else gallery_path.parent
    raw_entries = json.loads(gallery_path.read_text(encoding="utf-8"))

    entries: list[dict[str, Any]] = []
    for item in raw_entries:
        cypher_path = base_dir / item["file"]
        entry = dict(item)
        entry["cypher"] = cypher_path.read_text(encoding="utf-8")
        entries.append(entry)
    return entries


def run_query(
    db: Any,
    gid: str,
    params: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Validate parameters, execute a gallery query by id, and return JSON-ready row dicts."""
    if not isinstance(gid, str) or not gid.strip():
        raise ValueError(f"Invalid gallery query id: {gid!r}")
    norm_gid = gid.strip().lower()

    gallery = {entry["id"].lower(): entry for entry in load_gallery()}
    if norm_gid not in gallery:
        raise ValueError(f"Unknown gallery query id: {gid!r}")
    entry = gallery[norm_gid]

    param_specs: dict[str, dict[str, Any]] = entry.get("params", {})
    supplied = dict(params) if params is not None else {}

    unknown = sorted(set(supplied) - set(param_specs))
    if unknown:
        raise ValueError(f"Unknown parameter(s) for {norm_gid}: {', '.join(unknown)}")

    validated: dict[str, Any] = {}
    for pname, spec in param_specs.items():
        raw_val = supplied[pname] if pname in supplied and supplied[pname] is not None else spec["default"]
        validated[pname] = _validate_param(pname, spec["type"], raw_val)

    rows = db.execute(entry["cypher"], validated) if validated else db.execute(entry["cypher"])
    return [_jsonify(row.to_dict()) for row in rows]
