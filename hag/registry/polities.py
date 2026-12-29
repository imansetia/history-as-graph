"""Rules for data/registry/polities.json: field shapes, dates, and what each source supports."""
from __future__ import annotations

from collections.abc import Callable
from datetime import date
import re
from typing import Any

REGIONS = frozenset(
    {"sumatra", "jawa", "bali-nusa-tenggara", "kalimantan", "sulawesi", "maluku-papua", "perbatasan"}
)
TYPES = frozenset(
    {"kingdom", "sultanate", "kedatuan", "principality", "port-polity", "federation", "customary", "other"}
)
EVIDENCE = frozenset({"confirmed", "limited", "tradition", "conjecture"})
SOURCE_KINDS = frozenset({"primary", "academic", "reference", "wiki", "dataset", "other"})
STRONG_KINDS = frozenset({"primary", "academic", "reference"})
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


_QID = _re(r"Q[1-9]\d*")
_SRC = _re(r"src:[a-z0-9-]+")
_YEARS = _obj(
    earliest=_int, latest=_int, precision=_in({"year", "decade", "century", "range"}), source=_SRC, note=_null(_str)
)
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
    "gaps": _list(_in(CLAIMS)), "notes": _null(_str),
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


def validate_polities(doc: Any, extra: dict[str, Check] | None = None) -> tuple[list[dict[str, Any]], list[str]]:
    """Return the well-formed polities and a list of error strings (empty = valid). `extra` adds required fields."""
    errors: list[str] = []
    items = _items(doc, "polities", POLITY | (extra or {}), "polities", errors)
    for p in items:
        _check_polity(p, f"polities ({p['id']})", errors)
    return items, errors
