"""Extract Nusantara polities from a downloaded Cliopatria release into data/registry/raw/cliopatria.json (R1-03).

Reads a local zip, never the network. Geometry is dropped. Needs raw/wikidata.json for QID matches.
Usage: python -m hag.registry.extract_cliopatria ZIP [--dir D]
Download (47 MB, do not commit):
https://raw.githubusercontent.com/Seshat-Global-History-Databank/cliopatria/v0.2.2/cliopatria.geojson.zip
"""
from __future__ import annotations

import argparse
from collections.abc import Iterable, Iterator
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from typing import Any
import zipfile

from hag.registry.common import DEFAULT_DIR, dump, load, normalize

TAG = "v0.2.2"
SHA256 = "20d8e38baf8ea958d149883bc9b8e10f72c703bfdc79cb655b4fe16534c2f003"
LICENSE = "CC BY 4.0"  # LICENSE.md of the tag, read 2026-12-23
ATTRIBUTION = (
    "Cliopatria v0.2.2, Seshat Global History Databank, "
    "https://github.com/Seshat-Global-History-Databank/cliopatria, https://doi.org/10.1038/s41597-025-04516-9. "
    "Changed: filtered to Nusantara, geometry reduced to bounding boxes, BCE years converted to astronomical years."
)
WEST, SOUTH, EAST, NORTH = 94, -12, 142, 8


def read_features(zip_path: Path) -> Iterator[dict[str, Any]]:
    """Stream features. shortcut: relies on one feature per line, as in v0.2.2; recheck when TAG changes."""
    with zipfile.ZipFile(zip_path) as archive, archive.open("cliopatria.geojson") as lines:
        for line in lines:
            if line.startswith(b'{ "type": "Feature"'):
                yield json.loads(line.rstrip().rstrip(b","))


def _points(coords: Any) -> Iterator[list[float]]:
    if isinstance(coords[0], (int, float)):
        yield coords
    else:
        for part in coords:
            yield from _points(part)


def _inside(lon: float, lat: float) -> bool:
    return WEST <= lon <= EAST and SOUTH <= lat <= NORTH


def _astronomical(year: int) -> int:
    return year + 1 if year < 0 else year  # Cliopatria: -1 = 1 BCE


def extract(features: Iterable[dict[str, Any]], qids: set[str], seed_names: set[str]) -> list[dict[str, Any]]:
    items: dict[tuple[str, str], dict[str, Any]] = {}
    reasons: dict[tuple[str, str], set[str]] = {}
    for feature in features:
        props = feature["properties"]
        if props["Type"] != "POLITY" or not feature["geometry"]:
            continue
        points = list(_points(feature["geometry"]["coordinates"]))
        lons, lats = [p[0] for p in points], [p[1] for p in points]
        bbox = [min(lons), min(lats), max(lons), max(lats)]

        key = (props["Name"], props["Wikidata"] or "")
        item = items.setdefault(key, {
            "name": props["Name"], "qid": props["Wikidata"] or None, "wikipedia": props["Wikipedia"] or None,
            "match": [], "phases": [],
        })
        item["phases"].append({
            "from": _astronomical(props["FromYear"]), "to": _astronomical(props["ToYear"]),
            "bbox": [round(x, 2) for x in bbox],
        })
        found = reasons.setdefault(key, set())
        if _inside((bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2):
            found.add("centroid")
        elif any(_inside(p[0], p[1]) for p in points):
            found.add("overlap")

    kept = []
    for key in sorted(items):
        item, found = items[key], reasons[key]
        if found and item["qid"] in qids:  # without touching the box a hit is a homonym: "Aru" finds Aruba
            found.add("qid")
        if found and normalize(item["name"]) in seed_names:
            found.add("name")
        item["match"] = sorted(found - {"overlap"}) or sorted(found)  # overlap only matters when nothing else matches
        item["phases"].sort(key=lambda p: (p["from"], p["to"], p["bbox"]))
        if item["match"]:
            kept.append(item)
    return kept


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m hag.registry.extract_cliopatria")
    parser.add_argument("zip", type=Path)
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    args = parser.parse_args(argv)
    try:
        sha256 = hashlib.sha256(args.zip.read_bytes()).hexdigest()
        if sha256 != SHA256:
            raise ValueError(f"{args.zip} is not the pinned {TAG} file (sha256 {sha256})")
        wikidata = load(args.dir / "raw" / "wikidata.json")["items"]
        seeds = load(args.dir / "seeds.json")["seeds"]
        items = extract(
            read_features(args.zip),
            {q for i in wikidata for q in (i["qid"], *i["redirected_from"])},
            {normalize(n) for s in seeds if s["kind"] == "polity" for n in (s["name"], *s["variants"])},
        )
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"Extraction failed, nothing written: {exc}", file=sys.stderr)
        return 1
    meta = {
        "fetched_at": datetime.fromtimestamp(args.zip.stat().st_mtime, timezone.utc).date().isoformat(),
        "tag": TAG, "file": args.zip.name, "bytes": args.zip.stat().st_size, "sha256": sha256,
        "license": LICENSE, "attribution": ATTRIBUTION,
    }
    dump(args.dir / "raw" / "cliopatria.json", {"meta": meta, "items": items})
    print({m: sum(m in i["match"] for i in items) for m in ("centroid", "qid", "name", "overlap")}, "items:", len(items))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
