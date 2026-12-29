"""Validator for claims, conflicts, gaps and threads.

Usage: python -m hag.claims.validate [--dir D] [--registry D]
"""
from __future__ import annotations

import argparse
from collections.abc import Iterator
from datetime import date
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
import sys
from typing import Any, NamedTuple

from hag.registry.common import DEFAULT_DIR as REGISTRY_DIR, load
from hag.registry.polities import (
    SOURCE_KINDS, _in, _int, _iso, _items, _list, _null, _obj, _re, _shape, _SRC, _str,
)

DEFAULT_DIR = REGISTRY_DIR.parent / "claims"
KINDS = {"per": "person", "plc": "place", "evt": "event", "trt": "treaty", "act": "actor"}
STRONG_KINDS = frozenset({"primary", "academic"})
CERTAINTY = ("low", "medium", "high")
FOREVER = date.max.toordinal()

TEXT = "text"
PARTY = ("per", "pol", "act")
ENTITY = (*KINDS, "pol")
POINT, STATE, NONE = ("on",), ("from", "to"), ()


class Contract(NamedTuple):
    subject: tuple[str, ...]
    object: tuple[str, ...] | None  # None: the claim has a text `value` instead
    times: tuple[tuple[str, ...], ...]
    required: dict[str, Any] = {}  # attr -> TEXT, a set of allowed words, or a tuple of ID prefixes
    optional: dict[str, Any] = {}
    null_object: bool = False
    symmetric: bool = False


# What each predicate needs: subject and object kinds, times, and attributes.
CONTRACTS = {
    "NAMED": Contract(ENTITY, None, (STATE,), {"kind": {"birth", "title", "regnal", "variant"}, "lang": TEXT}),
    "BORN": Contract(("per",), ("plc",), (POINT,), null_object=True),
    "DIED": Contract(("per",), ("plc",), (POINT,), null_object=True),
    "CHILD_OF": Contract(("per",), ("per",), (NONE,), {"parent": {"father", "mother"}}),
    "MARRIED": Contract(("per",), ("per",), (STATE,), symmetric=True),
    "RULED": Contract(("per",), ("pol",), (STATE,), optional={"title": TEXT}),
    "CLAIMED_THRONE": Contract(("per",), ("pol",), (STATE,), optional={"title": TEXT}),
    "POSITION_ON": Contract(
        PARTY, ("clm",), (POINT, STATE), {"position": {"recognizes", "rejects"}}, {"instrument": ("trt",)}
    ),
    "HELD_OFFICE": Contract(("per",), ("pol", "act"), (STATE,), {"office": TEXT}, {"appointed_by": PARTY}),
    "HEIR_TO": Contract(("per",), ("pol",), (STATE,), optional={"basis": TEXT}),
    "CAPITAL_AT": Contract(("pol",), ("plc",), (STATE,)),
    "SPLIT_INTO": Contract(("pol",), ("pol",), (POINT,), optional={"event": ("evt", "trt")}),
    "SUCCEEDED_BY": Contract(("pol",), ("pol",), (POINT,), optional={"event": ("evt", "trt")}),
    "VASSAL_OF": Contract(("pol",), ("pol", "act"), (STATE,), optional={"basis": TEXT}),
    "PROTECTORATE_OF": Contract(("pol",), ("pol", "act"), (STATE,), optional={"basis": TEXT}),
    "PARTY_TO": Contract(PARTY, ("trt",), (POINT,), optional={"role": TEXT}),
    "SIGNED": Contract(("per",), ("trt",), (POINT,), optional={"on_behalf_of": PARTY}),
    "CEDED_TO": Contract(
        ("pol", "act"), PARTY, (POINT,),
        {"what": {"sovereignty", "territory", "rights"}, "assertion": {"stipulated", "implemented", "intended"}},
        {"terms": {"full", "temporary", "fief"}, "instrument": ("trt",), "acted_by": ("per",), "area": TEXT, "context": TEXT},
    ),
    "ALLIED_WITH": Contract(PARTY, PARTY, (STATE,), symmetric=True),
    "FOUGHT_AGAINST": Contract(PARTY, PARTY, (STATE,), symmetric=True),
    "TOOK_PART_IN": Contract(PARTY, ("evt",), (STATE,), optional={"role": TEXT}),
    "HAPPENED": Contract(("evt", "trt"), ("plc",), (POINT, STATE), null_object=True),
    "LED_TO": Contract(("clm",), ("clm",), (NONE,), {"mechanism": TEXT}, {"interpreter": TEXT}),
}
POSITION_TARGETS = frozenset({"RULED", "CLAIMED_THRONE", "HELD_OFFICE", "HEIR_TO"})
NOT_BOUNDS = POSITION_TARGETS | {"CAPITAL_AT"}
LINES = frozenset({"SPLIT_INTO", "SUCCEEDED_BY", "RULED", "CLAIMED_THRONE", "CEDED_TO", "PARTY_TO", "SIGNED", "LED_TO"})
LIFELESS = frozenset({"NAMED", "BORN", "DIED", "CHILD_OF"})  # may hold before birth or after death


def _id(*prefixes: str) -> Any:
    return _re(rf"({'|'.join(prefixes)}):[a-z0-9-]+")


_CLM, _POL = _id("clm"), _id("pol")
_RANGE = _obj(earliest=_iso, latest=_iso, original=_null(_str))
_BOOL = lambda v: isinstance(v, bool)  # noqa: E731
SOURCE = {
    "id": _SRC, "citation": _str, "edition": _null(_str), "url": _null(_re(r"https?://\S+")),
    "kind": _in(SOURCE_KINDS), "perspective": _null(_str), "accessed": _iso,
}
ENTITY_SHAPE = {
    "id": _id(*KINDS), "kind": _in(KINDS.values()), "label": _str,
    "external_ids": lambda v: isinstance(v, dict) and all(map(_str, v.values())), "note": _null(_str),
}
EVIDENCE = _obj(
    source=_SRC, locator=_str, stance=_in({"supports", "contradicts"}), line=_str, tradition=_BOOL,
    quote=_null(lambda v: _str(v) and len(v) <= 200), resolution=_null(_str),
)
CLAIM = {
    "id": _CLM, "subject": _id(*ENTITY, "clm"), "predicate": _in(CONTRACTS), "attrs": lambda v: isinstance(v, dict),
    "bounds": _list(_obj(polity=_POL, edge=_in({"start", "end"}))), "evidence": _list(EVIDENCE, 1),
    "certainty": _in(CERTAINTY), "status": _in({"draft", "reviewed", "withdrawn"}),
    "review": _null(_obj(author=_str, reviewer=_str, date=_iso, digest=_str)), "note": _null(_str),
}
CONFLICT = {
    "id": _id("cf"), "target": _str, "aspect": _in({"date", "person", "place", "polity", "terms", "identity"}),
    "claims": _list(_CLM, 2), "chosen": _CLM, "reason": _str, "incompatible_with": _list(_CLM),
}
GAP = {
    "id": _id("gap"), "target": _id(*ENTITY), "aspect": _re(rf"({'|'.join(CONTRACTS)})(:[a-z_]+)?"),
    "from": _int, "to": _int,
    "searched": _list(_obj(source=_SRC, part=_str, result=_in({"none", "partial", "unreadable"})), 1),
    "status": _in({"open", "exhausted"}), "note": _null(_str),
}
THREAD = {
    "id": _id("thr"), "title": _str, "from": _int, "to": _int, "status": _in({"draft", "published"}),
    "branches": _list(_obj(id=_id("br"), polity=_POL), 1), "steps": lambda v: isinstance(v, list),
}
_FACT = _obj(text=_str, claims=_list(_CLM, 1))
_LINK = _obj(text=_str, claims=lambda v: v == [], fact=lambda v: v is False)
STEP = {
    "id": _id("st"), "title": _str, "branches": _list(_id("br"), 1), "anchor": _null(_CLM), "after": _null(_id("st")),
    "order": _int, "text": _list(lambda v: _FACT(v) or _LINK(v), 1), "alternatives": _list(_CLM),
}

Claim = dict[str, Any]


# --- time -------------------------------------------------------------------------------------------------------------

def _day(iso: str) -> int:
    return date.fromisoformat(iso).toordinal()


def _ends(r: dict[str, str]) -> tuple[int, int]:
    return _day(r["earliest"]), _day(r["latest"])


def _timed(c: Claim) -> bool:
    return "on" in c or "from" in c


def possible_days(c: Claim) -> tuple[int, int]:
    """Half-open day range outside which a timed claim is certainly not true."""
    if "on" in c:
        lo, hi = _ends(c["on"])
        return lo, hi + 1
    return (_ends(c["from"])[0] if c["from"] else 0), (_ends(c["to"])[1] if c["to"] else FOREVER)


def certain_days(c: Claim) -> tuple[int, int] | None:
    """Half-open day range on which every allowed pair of dates makes a timed claim true."""
    if "on" in c:
        lo, hi = _ends(c["on"])
        return (lo, hi + 1) if lo == hi else None
    start, end = c["from"] and _ends(c["from"]), c["to"] and _ends(c["to"])
    if start and end:
        lo, hi = min(start[1], end[1] - 1), max(end[0], start[0] + 1)
    elif c.get("as_of"):
        hi = _day(c["as_of"]) + 1
        lo = min(start[1], hi - 1) if start else hi - 1
    else:
        return None
    return (lo, hi) if lo < hi else None


def holds_on(c: Claim, day: str) -> str:
    """'certain', 'possible' or 'no' for a timed claim on one day."""
    d, (lo, hi), sure = _day(day), possible_days(c), certain_days(c)
    if not lo <= d < hi:
        return "no"
    return "certain" if sure and sure[0] <= d < sure[1] else "possible"


def across_versions(answers: list[str]) -> str:
    """One answer for conflicting versions; the chosen version has no extra weight."""
    return answers[0] if len(set(answers)) == 1 else "possible"


# --- claims -----------------------------------------------------------------------------------------------------------

def digest(c: Claim) -> str:
    """Hash of what a reviewer approved; any later edit changes it."""
    body = {k: v for k, v in c.items() if k not in ("status", "review")}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _attr_check(rule: Any) -> Any:
    return _str if rule is TEXT else _id(*rule) if isinstance(rule, tuple) else _in(rule)


def _claim_shape(c: Any, ctx: str, errors: list[str]) -> bool:
    contract = CONTRACTS.get(c["predicate"]) if isinstance(c, dict) and isinstance(c.get("predicate"), str) else None
    if contract is None:
        return _shape(c, CLAIM, ctx, errors)
    spec = {**CLAIM, "subject": _id(*contract.subject)}
    if contract.object is None:
        spec["value"] = _str
    else:
        spec["object"] = _null(_id(*contract.object)) if contract.null_object else _id(*contract.object)
    times = next((t for t in contract.times if t and t[0] in c), contract.times[0])
    if times == POINT:
        spec["on"] = _RANGE
    elif times == STATE:
        spec |= {"from": _null(_RANGE), "to": _null(_RANGE)}
        if "to" in c and c["to"] is None:
            ongoing = c.get("to_status") == "ongoing"
            spec |= {"to_status": _in({"ongoing", "unknown"}), "as_of": _iso if ongoing else lambda v: v is None}
    if not _shape(c, spec, ctx, errors):
        return False
    rules = contract.required | contract.optional
    attrs = {k: _attr_check(rules[k]) for k in rules if k in contract.required or k in c["attrs"]}
    return _shape(c["attrs"], attrs, f"{ctx} attrs", errors)


def _check_time(c: Claim, ctx: str, errors: list[str]) -> None:
    for key in ("on", "from", "to"):
        if c.get(key) and c[key]["earliest"] > c[key]["latest"]:
            errors.append(f"{ctx}: {key}: earliest > latest")
    if c.get("from") and c.get("to") and c["from"]["earliest"] >= c["to"]["latest"]:
        errors.append(f"{ctx}: no start date lies before an end date")
    if c.get("from") and c.get("as_of") and c["as_of"] < c["from"]["earliest"]:
        errors.append(f"{ctx}: as_of is before from.earliest")


def _max_certainty(c: Claim, kinds: dict[str, str], disputed: bool) -> str:
    strong = [e for e in c["evidence"] if kinds.get(e["source"]) in STRONG_KINDS]
    support = [e for e in strong if e["stance"] == "supports" and not e["tradition"]]
    if not support:
        return "low"
    denied = any(e["stance"] == "contradicts" and not e["resolution"] for e in strong)
    lines = {e["line"] for e in support}
    if disputed or denied or len(lines) < 2 or c["status"] != "reviewed" or c["predicate"] == "LED_TO":
        return "medium"
    return "high"


def _check_claim(c: Claim, ctx: str, kinds: dict[str, str], known: set[str], disputed: bool, errors: list[str]) -> None:
    contract = CONTRACTS[c["predicate"]]
    refs = [c["subject"], c.get("object")]
    refs += [v for k, v in c["attrs"].items() if isinstance((contract.required | contract.optional)[k], tuple)]
    refs += [b["polity"] for b in c["bounds"]]
    errors += [f"{ctx}: unknown {r}" for r in refs if r is not None and r not in known]
    errors += [f"{ctx}: unknown source {e['source']}" for e in c["evidence"] if e["source"] not in kinds]
    if c["subject"] == c.get("object"):
        errors.append(f"{ctx}: subject and object are the same")
    elif contract.symmetric and c["subject"] > c["object"]:
        errors.append(f"{ctx}: {c['predicate']} is symmetric, so subject must sort before object")
    _check_time(c, ctx, errors)
    if not any(e["stance"] == "supports" for e in c["evidence"]):
        errors.append(f"{ctx}: no supporting evidence")
    if c["predicate"] == "LED_TO" and not any(
        e["stance"] == "supports" and kinds.get(e["source"]) in STRONG_KINDS for e in c["evidence"]
    ):
        errors.append(f"{ctx}: LED_TO needs a primary or academic source")
    top = _max_certainty(c, kinds, disputed)
    if CERTAINTY.index(c["certainty"]) > CERTAINTY.index(top):
        errors.append(f"{ctx}: certainty '{c['certainty']}' is above the limit '{top}'")
    review = c["review"]
    if c["status"] == "draft" and review:
        errors.append(f"{ctx}: a draft cannot have a review")
    if c["status"] == "reviewed":
        if not review:
            errors.append(f"{ctx}: 'reviewed' needs a review")
        elif review["author"] == review["reviewer"]:
            errors.append(f"{ctx}: author and reviewer must differ")
        elif review["digest"] != digest(c):
            errors.append(f"{ctx}: changed after review (digest is now {digest(c)})")
    if c["status"] == "withdrawn" and not c["note"]:
        errors.append(f"{ctx}: 'withdrawn' needs a reason in note")
    if c["bounds"] and c["predicate"] in NOT_BOUNDS:
        errors.append(f"{ctx}: {c['predicate']} cannot mark a polity's start or end")


def _cycle(edges: dict[str, set[str]]) -> str | None:
    """A node that can reach itself, or None."""
    for first in edges:
        seen, todo = set(), list(edges[first])
        while todo:
            node = todo.pop()
            if node == first:
                return first
            if node not in seen:
                seen.add(node)
                todo += edges.get(node, ())
    return None


def _check_links(active: dict[str, Claim], errors: list[str], warnings: list[str]) -> None:
    """Claims about claims: LED_TO and POSITION_ON."""
    edges: dict[str, set[str]] = {}
    for c in active.values():
        ctx = f"claims ({c['id']})"
        if c["predicate"] == "POSITION_ON":
            target = active.get(c["object"])
            if target is None or target["predicate"] not in POSITION_TARGETS:
                errors.append(f"{ctx}: POSITION_ON needs an active claim to rule, a throne, an office or an inheritance")
        if c["predicate"] != "LED_TO":
            continue
        cause, effect = active.get(c["subject"]), active.get(c["object"])
        if any(x is None or not _timed(x) or x["predicate"] == "NAMED" for x in (cause, effect)):
            errors.append(f"{ctx}: LED_TO needs two active, dated claims other than NAMED")
            continue
        edges.setdefault(cause["id"], set()).add(effect["id"])
        if possible_days(effect)[1] <= possible_days(cause)[0]:
            errors.append(f"{ctx}: the effect ends before its cause begins")
            continue
        began = cause.get("on") or cause.get("from")
        if not began or _day(began["latest"]) > possible_days(effect)[0]:
            warnings.append(f"{ctx}: the dates do not show that the cause came first")
    if loop := _cycle(edges):
        errors.append(f"claims ({loop}): LED_TO forms a loop")


def _check_bounds(
    active: dict[str, Claim], losers: set[str], polities: dict[str, Any], errors: list[str], warnings: list[str]
) -> None:
    for c in active.values():
        for b in c["bounds"]:
            ctx, years = f"claims ({c['id']})", (polities.get(b["polity"]) or {}).get(b["edge"])
            when = c.get("on") or c.get("from" if b["edge"] == "start" else "to")
            if not when:
                errors.append(f"{ctx}: marks the {b['edge']} of {b['polity']} without a date")
            elif years and not (int(when["earliest"][:4]) <= years["latest"] and years["earliest"] <= int(when["latest"][:4])):
                text = f"{ctx}: does not overlap the registry {b['edge']} of {b['polity']}"
                (warnings if c["id"] in losers else errors).append(text)


# --- conflicts, gaps, thread ------------------------------------------------------------------------------------------

def _check_conflicts(groups: list[dict[str, Any]], claims: dict[str, Claim], errors: list[str]) -> None:
    chosen = {g["chosen"] for g in groups}
    for g in groups:
        ctx, members = f"conflicts ({g['id']})", set(g["claims"])
        errors += [f"{ctx}: unknown {i}" for i in (*g["claims"], *g["incompatible_with"]) if i not in claims]
        live = [claims[i] for i in sorted(members) if i in claims and claims[i]["status"] != "withdrawn"]
        if len(live) < 2:
            errors.append(f"{ctx}: needs two different active claims")
        if g["chosen"] not in {c["id"] for c in live}:
            errors.append(f"{ctx}: chosen must be an active member")
        if not any(i in g["reason"] for i in members - {g["chosen"]}):
            errors.append(f"{ctx}: reason must name the claim it was compared with")
        target, _, what = g["target"].partition(" ")
        for c in live:
            if what in ("start", "end"):
                fits = {"polity": target, "edge": what} in c["bounds"]
            else:
                fits = c["predicate"] == what and target in (c["subject"], c.get("object"))
            if not fits:
                errors.append(f"{ctx}: {c['id']} is not about '{g['target']}'")
        if members & set(g["incompatible_with"]):
            errors.append(f"{ctx}: incompatible_with is for claims of other groups")
        for other in sorted((set(g["incompatible_with"]) - members) & chosen):
            errors.append(f"{ctx}: chosen {g['chosen']} cannot hold together with chosen {other}")


def _check_gaps(gaps: list[dict[str, Any]], known: set[str], kinds: dict[str, str], errors: list[str]) -> None:
    for g in gaps:
        ctx = f"gaps ({g['id']})"
        if g["target"] not in known:
            errors.append(f"{ctx}: unknown {g['target']}")
        if g["from"] > g["to"]:
            errors.append(f"{ctx}: from > to")
        errors += [f"{ctx}: unknown source {s['source']}" for s in g["searched"] if s["source"] not in kinds]
        if all(s["result"] == "unreadable" for s in g["searched"]):
            errors.append(f"{ctx}: no source was actually read")


def _check_thread(
    t: Any, active: dict[str, Claim], groups: list[dict[str, Any]], losers: set[str], polities: dict[str, Any], errors: list[str]
) -> None:
    if not _shape(t, THREAD, "thread", errors):
        return
    if t["from"] > t["to"]:
        errors.append("thread: from > to")
    branches = {b["id"] for b in t["branches"]}
    if len(branches) != len(t["branches"]):
        errors.append("thread: duplicate branch id")
    errors += [f"thread: unknown {b['polity']}" for b in t["branches"] if b["polity"] not in polities]
    steps = _items(t, "steps", STEP, "thread", errors)
    ids, after, used = {s["id"] for s in steps}, {}, set()
    for s in steps:
        ctx = f"thread ({s['id']})"
        cited = {i for part in s["text"] for i in part["claims"]}
        alternatives = set(s["alternatives"])
        used |= cited | alternatives
        errors += [f"{ctx}: unknown branch {b}" for b in s["branches"] if b not in branches]
        errors += [f"{ctx}: {i} is not an active claim" for i in sorted(cited | alternatives) if i not in active]
        if not cited:
            errors.append(f"{ctx}: a step needs at least one claim")
        for g in groups:
            if cited & set(g["claims"]):
                missing = {i for i in g["claims"] if i in active} - cited - alternatives
                errors += [f"{ctx}: alternatives must list {i} ({g['id']})" for i in sorted(missing)]
        if (s["anchor"] is None) == (s["after"] is None):
            errors.append(f"{ctx}: needs either anchor or after")
        elif s["after"]:
            after[s["id"]] = {s["after"]}
            if s["after"] not in ids:
                errors.append(f"{ctx}: unknown step {s['after']}")
        elif s["anchor"] not in cited:
            errors.append(f"{ctx}: anchor must be a claim used in the text")
        elif s["anchor"] in active and not (active[s["anchor"]].get("on") or active[s["anchor"]].get("from")):
            errors.append(f"{ctx}: anchor has no known start")
    if loop := _cycle(after):
        errors.append(f"thread ({loop}): 'after' forms a loop")
    if t["status"] == "published":
        used |= {i for i, c in active.items() if c["predicate"] in LINES and i not in losers}
        errors += [f"thread: published, but {i} is not reviewed" for i in sorted(used)
                   if i in active and active[i]["status"] != "reviewed"]


# --- warnings ---------------------------------------------------------------------------------------------------------

def _clashes(active: dict[str, Claim]) -> Iterator[tuple[Claim, Claim, str]]:
    """Pairs that are both certain on some day although they should not be."""
    sure = [(c, certain_days(c)) for c in active.values() if _timed(c)]
    for (a, x), (b, y) in combinations([p for p in sure if p[1]], 2):
        if max(x[0], y[0]) >= min(x[1], y[1]):
            continue
        same = a["predicate"] == b["predicate"]
        if same and a["predicate"] == "RULED" and a["object"] == b["object"] and a["subject"] != b["subject"]:
            yield a, b, f"two rulers of {a['object']} on the same day"
        elif same and a["predicate"] == "CAPITAL_AT" and a["subject"] == b["subject"] and a["object"] != b["object"]:
            yield a, b, f"two capitals of {a['subject']} on the same day"
        elif {a["predicate"], b["predicate"]} == {"ALLIED_WITH", "FOUGHT_AGAINST"} and (
            (a["subject"], a["object"]) == (b["subject"], b["object"])
        ):
            yield a, b, "allies and enemies on the same day"


def _check_lifespans(active: dict[str, Claim], warnings: list[str]) -> None:
    born: dict[str, int] = {}
    died: dict[str, int] = {}
    for c in active.values():
        if c["predicate"] == "BORN":
            born[c["subject"]] = min(_ends(c["on"])[0], born.get(c["subject"], FOREVER))
        elif c["predicate"] == "DIED":
            died[c["subject"]] = max(_ends(c["on"])[1], died.get(c["subject"], 0))
    for c in active.values():
        if c["predicate"] in LIFELESS or not _timed(c):
            continue
        start, end = c.get("on") or c.get("from"), c.get("to")
        last = max(possible_days(c)[0], _ends(end)[0] - 1 if end else 0, _day(c["as_of"]) if c.get("as_of") else 0)
        for person in (c["subject"], c["object"]):
            if start and _ends(start)[1] < born.get(person, 0):
                warnings.append(f"claims ({c['id']}): begins before {person} was born")
            if last > died.get(person, FOREVER):
                warnings.append(f"claims ({c['id']}): goes on after {person} died")


# --- entry point ------------------------------------------------------------------------------------------------------

def validate(
    sources: Any, entities: Any, claims: Any, conflicts: Any, gaps: Any, thread: Any, polities: Any
) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). `thread` may be None; `polities` is the registry file."""
    errors: list[str] = []
    warnings: list[str] = []
    kinds = {s["id"]: s["kind"] for s in _items(sources, "sources", SOURCE, "sources", errors)}
    people = _items(entities, "entities", ENTITY_SHAPE, "entities", errors)
    errors += [f"entities ({e['id']}): id prefix does not match kind '{e['kind']}'"
               for e in people if KINDS[e["id"][:3]] != e["kind"]]
    registry = {p["id"]: p for p in polities["polities"]}
    groups = _items(conflicts, "conflicts", CONFLICT, "conflicts", errors)

    good: dict[str, Claim] = {}
    ids: set[str] = set()
    facts: dict[str, str] = {}
    if not isinstance(claims, dict) or not isinstance(claims.get("claims"), list):
        errors.append("claims: 'claims' must be a list")
        claims = {"claims": []}
    for i, c in enumerate(claims["claims"]):
        ident = c.get("id") if isinstance(c, dict) else None
        ctx = f"claims[{i}] ({ident})"
        if isinstance(ident, str):
            if ident in ids:
                errors.append(f"{ctx}: duplicate id")
            ids.add(ident)
        if _claim_shape(c, ctx, errors):
            good[c["id"]] = c
    known = {e["id"] for e in people} | set(registry) | ids
    members = {i for g in groups for i in g["claims"]}
    losers = {i for g in groups for i in g["claims"] if i != g["chosen"]}
    for c in good.values():
        _check_claim(c, f"claims ({c['id']})", kinds, known, c["id"] in members, errors)
    active = {i: c for i, c in good.items() if c["status"] != "withdrawn"}
    for c in active.values():
        fact = json.dumps({k: c.get(k) for k in ("subject", "predicate", "object", "value", "on", "from", "to", "attrs")}, sort_keys=True)
        if fact in facts:
            errors.append(f"claims ({c['id']}): repeats {facts[fact]}")
        facts.setdefault(fact, c["id"])

    _check_links(active, errors, warnings)
    _check_bounds(active, losers, registry, errors, warnings)
    _check_conflicts(groups, good, errors)
    _check_gaps(_items(gaps, "gaps", GAP, "gaps", errors), known, kinds, errors)
    if thread is not None:
        _check_thread(thread, active, groups, losers, registry, errors)

    grouped = {frozenset(p) for g in groups for p in combinations(g["claims"], 2)}
    grouped |= {frozenset((g["chosen"], i)) for g in groups for i in g["incompatible_with"]}
    warnings += [f"claims ({a['id']}, {b['id']}): {text}" for a, b, text in _clashes(active)
                 if frozenset((a["id"], b["id"])) not in grouped]
    _check_lifespans(active, warnings)
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m hag.claims.validate")
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--registry", type=Path, default=REGISTRY_DIR)
    args = parser.parse_args(argv)
    folder = args.dir / "mataram"  # shortcut: one thread, loop over folders when a second thread exists
    try:
        docs = [load(args.dir / "sources.json")]
        docs += [load(folder / f"{n}.json") for n in ("entities", "claims", "conflicts", "gaps")]
        docs.append(load(folder / "thread.json") if (folder / "thread.json").exists() else None)
        docs.append(load(args.registry / "polities.json"))
    except (OSError, ValueError) as exc:
        print(f"Error reading claims: {exc}", file=sys.stderr)
        return 1
    errors, warnings = validate(*docs)
    for text in warnings:
        print(f"warning: {text}")
    for text in errors:
        print(text, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
