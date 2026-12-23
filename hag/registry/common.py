"""Shared paths, JSON I/O and name matching for the polity registry (docs/05-registry.md)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
from typing import Any
import unicodedata

DEFAULT_DIR = Path(__file__).resolve().parents[2] / "data" / "registry"

# Generic words that do not identify a polity: "Kesultanan Deli" and "Sultanate of Deli" are both "deli".
_GENERIC = frozenset(
    "kerajaan kesultanan kasultanan kesunanan kasunanan keraton kedatuan "
    "kingdom sultanate sultanat principality empire of the".split()
)


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path: Path, doc: Any) -> None:
    """Write whole file or nothing, so an interrupted run keeps the old file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def normalize(name: str) -> str:
    """Matching key: lower case, no diacritics or punctuation, no generic words."""
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return " ".join(w for w in re.findall(r"[a-z0-9]+", text) if w not in _GENERIC)


def slugify(name: str) -> str:
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return "-".join(re.findall(r"[a-z0-9]+", text))
