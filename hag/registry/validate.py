"""Validator for the polity registry (R1-01, docs/05-registry.md).

Usage: python -m hag.registry.validate [--dir D]
"""
from __future__ import annotations

import argparse
from collections.abc import Callable
from datetime import date
from pathlib import Path
import re
import sys
from typing import Any

from hag.registry.common import DEFAULT_DIR, load
from hag.registry.extract_cliopatria import LICENSE, SHA256, TAG

REGIONS = frozenset(
    {"sumatra", "jawa", "bali-nusa-tenggara", "kalimantan", "sulawesi", "maluku-papua", "perbatasan"}
)
TYPES = frozenset(
    {"kingdom", "sultanate", "kedatuan", "principality", "port-polity", "federation", "customary", "other"}
)
EVIDENCE = frozenset({"confirmed", "limited", "tradition", "conjecture"})
SOURCE_KINDS = frozenset({"primary", "academic", "reference", "wiki", "dataset", "other"})
STRONG_KINDS = frozenset({"primary", "academic", "reference"})
STATUSES = frozenset({"unreviewed", "promoted", "duplicate", "rejected", "reference"})
MATCHES = frozenset({"centroid", "qid", "name", "overlap"})
CLAIMS = ("region", "type", "start", "end")

Check = Callable[[Any], bool]


def _str(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())


def _int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _iso(v: Any) -> bool:
    if not isinstance(v, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
        return False
    try:
        date.fromisoformat(v)
    except ValueError:
        return False
    return True


def _null(check: Check) -> Check:
    return lambda v: v is None or check(v)


def _list(check: Check, minimum: int = 0) -> Check:
    return lambda v: isinstance(v, list) and len(v) >= minimum and all(check(x) for x in v)


def _in(allowed: Any) -> Check:
    return lambda v: isinstance(v, str) and v in allowed


def _re(pattern: str) -> Check:
    return lambda v: isinstance(v, str) and re.fullmatch(pattern, v) is not None


def _obj(**fields: Check) -> Check:
    return lambda v: isinstance(v, dict) and set(v) == set(fields) and all(c(v[k]) for k, c in fields.items())


def _numbers(n: int) -> Check:
    return lambda v: isinstance(v, list) and len(v) == n and all(_num(x) for x in v)


def _bbox(v: Any) -> bool:
    return _numbers(4)(v) and v[0] <= v[2] and v[1] <= v[3]


_QID = _re(r"Q[1-9]\d*")
_SEED = _re(r"seed:[a-z0-9-]+")
_SRC = _re(r"src:[a-z0-9-]+")
_COORD = _numbers(2)
_WD_TIME = _obj(time=_re(r"[+-]\d+-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z"), precision=_int)
_RAW_YEARS = _obj(earliest=_int, latest=_int, via=_in({"wikidata", "cliopatria"}))
_YEARS = _obj(
    earliest=_int, latest=_int, precision=_in({"year", "decade", "century", "range"}), source=_SRC, note=_null(_str)
)
_LABELS: Check = lambda v: isinstance(v, dict) and all(map(_str, v.values()))
_ALIASES: Check = lambda v: isinstance(v, dict) and all(map(_list(_str), v.values()))

SEED = {
    "id": _re(r"(seed|group):[a-z0-9-]+"), "kind": _in({"polity", "group"}), "name": _str,
    "variants": _list(_str), "region": _in(REGIONS),
}
WIKIDATA_META = {
    "fetched_at": _iso, "endpoints": _list(_str, 1), "query_version": _int, "queries": _LABELS, "license": _in({"CC0"}),
    "counts": lambda v: isinstance(v, dict) and all(_int(x) for x in v.values()),
}
WIKIDATA = {
    "qid": _QID, "redirected_from": _list(_QID), "labels": _LABELS, "aliases": _ALIASES,
    "p31": _list(_QID), "is_polity_class": lambda v: isinstance(v, bool),
    "start": _null(_WD_TIME), "end": _null(_WD_TIME), "coord": _null(_COORD), "found_by": _list(_str, 1),
}
CLIOPATRIA_META = {
    "fetched_at": _iso, "tag": _in({TAG}), "file": _str, "bytes": _int, "sha256": _in({SHA256}),
    "license": _in({LICENSE}), "attribution": _str,
}
CLIOPATRIA = {
    "name": _str, "qid": _null(_QID), "wikipedia": _null(_str), "match": _list(_in(MATCHES), 1),
    "phases": _list(_obj(**{"from": _int, "to": _int, "bbox": _bbox}), 1),
}
CANDIDATE = {
    "id": _re(r"wd:Q[1-9]\d*|(clio|seed):[a-z0-9-]+"),
    "names": _list(_obj(text=_str, lang=_null(_str)), 1), "qid": _null(_QID), "qid_aliases": _list(_QID),
    "discovered_via": _list(_str, 1), "seed_refs": _list(_SEED), "region_guess": _null(_in(REGIONS)),
    "start_raw": _null(_RAW_YEARS), "end_raw": _null(_RAW_YEARS), "coord": _null(_COORD),
    "status": _in(STATUSES), "status_ref": _null(_str), "status_reason": _null(_str), "reviewed": _null(_iso),
}
POLITY = {
    "id": _re(r"pol:[a-z0-9-]+"), "level": lambda v: _int(v) and v == 1, "name": _str,
    "names": _list(_obj(text=_str, lang=_null(_str), source=_SRC)),
    "region": _in(REGIONS), "other_regions": _list(_in(REGIONS)), "scope": _in({"core", "border"}),
    "type": _in(TYPES), "type_notes": _null(_str), "evidence_status": _in(EVIDENCE),
    "start": _null(_YEARS), "end": _null(_YEARS),
    "external_ids": lambda v: isinstance(v, dict) and all(_str(x) for x in v.values())
    and ("wikidata" not in v or _QID(v["wikidata"])),
    "sources": _list(
        _obj(
            id=_SRC, citation=_str, url=_null(_re(r"https?://\S+")), locator=_null(_str), accessed=_iso,
            kind=_in(SOURCE_KINDS), supports=_list(_in({"name", *CLAIMS})),
        ),
        1,
    ),
    "gaps": _list(_in(CLAIMS)), "notes": _null(_str), "audited": _iso,
}


def _shape(item: Any, spec: dict[str, Check], ctx: str, errors: list[str]) -> bool:
    if not isinstance(item, dict):
        errors.append(f"{ctx}: must be an object")
        return False
    before = len(errors)
    errors += [f"{ctx}: missing '{k}'" for k in spec if k not in item]
    errors += [f"{ctx}: unknown field '{k}'" for k in item if k not in spec]
    errors += [f"{ctx}: invalid '{k}': {item[k]!r}" for k, check in spec.items() if k in item and not check(item[k])]
    return len(errors) == before


def _items(doc: Any, key: str, spec: dict[str, Check], name: str, errors: list[str]) -> list[dict[str, Any]]:
    """Return the well-formed entries; malformed ones are reported and left out of cross checks."""
    if not isinstance(doc, dict) or not isinstance(doc.get(key), list):
        errors.append(f"{name}: '{key}' must be a list")
        return []
    ok, seen = [], set()
    for i, item in enumerate(doc[key]):
        ident = item.get("id", item.get("qid")) if isinstance(item, dict) else None
        ctx = f"{name} {key}[{i}] ({ident})"
        if _shape(item, spec, ctx, errors):
            ok.append(item)
        if isinstance(ident, str) and name != "cliopatria":  # Cliopatria items have no id of their own
            if ident in seen:
                errors.append(f"{ctx}: duplicate id")
            seen.add(ident)
    return ok


def _check_years(years: dict[str, Any], ctx: str, errors: list[str]) -> None:
    lo, hi, precision = years["earliest"], years["latest"], years.get("precision")
    if lo > hi:
        errors.append(f"{ctx}: earliest > latest")
    elif precision == "year" and lo != hi:
        errors.append(f"{ctx}: precision 'year' needs earliest = latest")
    elif precision == "century" and (hi - lo != 99 or lo % 100 != 1):
        errors.append(f"{ctx}: precision 'century' needs a full century, e.g. 1201-1300")
    elif precision == "decade" and hi - lo not in (8, 9):  # 8: the decades next to year 0
        errors.append(f"{ctx}: precision 'decade' needs a full decade")


def _check_order(start: Any, end: Any, ctx: str, errors: list[str]) -> None:
    if start and end and start["earliest"] > end["latest"]:
        errors.append(f"{ctx}: start.earliest is after end.latest")


def _check_polity(p: dict[str, Any], ctx: str, errors: list[str]) -> None:
    if (p["region"] == "perbatasan") != (p["scope"] == "border"):
        errors.append(f"{ctx}: region 'perbatasan' and scope 'border' go together")
    if p["region"] in p["other_regions"]:
        errors.append(f"{ctx}: other_regions repeats region")
    if p["type"] == "other" and not p["notes"]:
        errors.append(f"{ctx}: type 'other' needs notes")

    sources = {s["id"]: s for s in p["sources"]}
    if len(sources) != len(p["sources"]):
        errors.append(f"{ctx}: duplicate source id")
    for name in p["names"]:
        if name["source"] not in sources:
            errors.append(f"{ctx}: name {name['text']!r} cites unknown source {name['source']}")
        elif "name" not in sources[name["source"]]["supports"]:
            errors.append(f"{ctx}: source {name['source']} does not support 'name'")
    for field in ("start", "end"):
        years = p[field]
        if years is None:
            if field not in p["gaps"]:
                errors.append(f"{ctx}: '{field}' is null but not in gaps")
            continue
        _check_years(years, f"{ctx} {field}", errors)
        source = sources.get(years["source"])
        if source is None:
            errors.append(f"{ctx}: {field} cites unknown source {years['source']}")
        elif field not in source["supports"]:
            errors.append(f"{ctx}: source {source['id']} does not support '{field}'")
    _check_order(p["start"], p["end"], ctx, errors)

    def supported(kinds: frozenset[str]) -> set[str]:
        return {claim for s in p["sources"] if s["kind"] in kinds for claim in s["supports"]}

    for claim in CLAIMS:
        if claim not in p["gaps"] and claim not in supported(SOURCE_KINDS - {"dataset"}):
            errors.append(f"{ctx}: '{claim}' has no supporting source and is not in gaps")
        if claim in p["gaps"] and p[claim] is not None and claim in supported(SOURCE_KINDS - {"dataset"}):
            errors.append(f"{ctx}: '{claim}' is filled in and supported, so it is not a gap")
    read = [set(s["supports"]) for s in p["sources"] if s["kind"] not in ("dataset", "other")]
    if not any("name" in claims and len(claims) > 1 for claims in read):
        errors.append(f"{ctx}: level 1 needs one read source for both name and another field (dataset/other do not count)")
    strong = supported(STRONG_KINDS)
    if p["evidence_status"] == "confirmed" and ("name" not in strong or len(strong) < 2):
        errors.append(f"{ctx}: 'confirmed' needs a primary, academic or reference source for name and one more field")


def guess_region(seed_refs: list[str], regions: dict[str, str]) -> str | None:
    found = {regions[s] for s in seed_refs if s in regions}
    return found.pop() if len(found) == 1 else None


def _check_candidate(
    c: dict[str, Any], ctx: str, statuses: dict[str, str], polity_ids: set[str], regions: dict[str, str], errors: list[str]
) -> None:
    status, ref = c["status"], c["status_ref"]
    for seed in c["seed_refs"]:
        if seed not in regions:
            errors.append(f"{ctx}: unknown seed {seed}")
    if c["reviewed"] is None and c["region_guess"] != guess_region(c["seed_refs"], regions):
        errors.append(f"{ctx}: region_guess must be the single region of its seeds, or null")
    for field in ("start_raw", "end_raw"):
        if c[field]:
            _check_years(c[field], f"{ctx} {field}", errors)
    if status == "unreviewed":
        if ref:
            errors.append(f"{ctx}: 'unreviewed' cannot have a status_ref")
        return
    if not c["reviewed"]:
        errors.append(f"{ctx}: '{status}' needs a 'reviewed' date")
    if status in ("rejected", "reference") and ref:
        errors.append(f"{ctx}: '{status}' cannot have a status_ref")
    if status in ("duplicate", "rejected", "reference") and not c["status_reason"]:
        errors.append(f"{ctx}: '{status}' needs status_reason")
    if status == "promoted" and ref not in polity_ids:
        errors.append(f"{ctx}: promoted to unknown polity {ref}")
    elif status == "duplicate" and (ref == c["id"] or ref not in statuses):
        errors.append(f"{ctx}: duplicate must point to another candidate, got {ref}")
    elif status == "duplicate" and statuses[ref] == "duplicate":
        errors.append(f"{ctx}: duplicate points to {ref}, which is itself a duplicate")


def validate(
    seeds: Any, candidates: Any, polities: Any, wikidata: Any = None, cliopatria: Any = None
) -> list[str]:
    """Return a list of error strings (empty = valid). The raw files are optional."""
    errors: list[str] = []
    if not isinstance(seeds, dict) or not _obj(origin=_str, note=_str)(seeds.get("meta")):
        errors.append("seeds: 'meta' needs origin and note")
    seed_items = _items(seeds, "seeds", SEED, "seeds", errors)
    for s in seed_items:
        if s["id"].startswith("group:") != (s["kind"] == "group"):
            errors.append(f"seeds ({s['id']}): id prefix does not match kind '{s['kind']}'")

    for name, doc, meta, spec in (
        ("wikidata", wikidata, WIKIDATA_META, WIKIDATA), ("cliopatria", cliopatria, CLIOPATRIA_META, CLIOPATRIA)
    ):
        if doc is None:
            continue
        _shape(doc.get("meta") if isinstance(doc, dict) else None, meta, f"{name} meta", errors)
        items = _items(doc, "items", spec, name, errors)
        keys = [int(i["qid"][1:]) if name == "wikidata" else (i["name"], i["qid"] or "") for i in items]
        if any(a >= b for a, b in zip(keys, keys[1:])):
            errors.append(f"{name}: items must be sorted and unique")
        for item in items:
            for phase in item.get("phases", []):
                if phase["from"] > phase["to"]:
                    errors.append(f"{name} ({item['name']}): phase from > to")

    polity_items = _items(polities, "polities", POLITY, "polities", errors)
    for p in polity_items:
        _check_polity(p, f"polities ({p['id']})", errors)

    candidate_items = _items(candidates, "candidates", CANDIDATE, "candidates", errors)
    statuses = {c["id"]: c["status"] for c in candidate_items}
    polity_ids = {p["id"] for p in polity_items}
    regions = {s["id"]: s["region"] for s in seed_items if s["kind"] == "polity"}
    for c in candidate_items:
        _check_candidate(c, f"candidates ({c['id']})", statuses, polity_ids, regions, errors)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m hag.registry.validate")
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    folder = parser.parse_args(argv).dir
    try:
        docs = [load(folder / f"{n}.json") for n in ("seeds", "candidates", "polities")]
        docs += [load(p) if p.exists() else None for p in (folder / "raw" / f"{n}.json" for n in ("wikidata", "cliopatria"))]
    except (OSError, ValueError) as exc:
        print(f"Error reading registry: {exc}", file=sys.stderr)
        return 1
    errors = validate(*docs)
    for err in errors:
        print(err, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
