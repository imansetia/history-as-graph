"""Freeze registry candidates from Wikidata into data/registry/raw/wikidata.json (R1-02).

Two channels: polity classes (SPARQL) and seed names (wbsearchentities). The only registry step that uses the network.
Usage: python -m hag.registry.fetch_wikidata [--dir D]
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from collections.abc import Callable, Iterable
from datetime import datetime, timezone
import http.client
from pathlib import Path
import re
import sys
import time
from typing import Any
import urllib.error
import urllib.parse

from hag.fetch_wikidata import QLEVER_ENDPOINT, WDQS_ENDPOINT, SparqlClient, _chunks, _values_clause
from hag.registry.common import DEFAULT_DIR, dump, load

API_URL = "https://www.wikidata.org/w/api.php"
QUERY_VERSION = 2
SEARCH_LIMIT = 5
POLITY_CLASSES = ["Q3024240", "Q417175", "Q12759805", "Q7269", "Q1250464"]
EXCLUDED_CLASSES = {"Q5", "Q4167410"}  # human, disambiguation page
PREFIXES = "PREFIX wd: <http://www.wikidata.org/entity/>\nPREFIX wdt: <http://www.wikidata.org/prop/direct/>\n"
CLASS_QUERY = PREFIXES + f"""SELECT DISTINCT ?item WHERE {{
  VALUES ?root {{ {_values_clause(POLITY_CLASSES)} }}
  ?item wdt:P31/wdt:P279* ?root .
  {{ ?item wdt:P17 wd:Q252 }} UNION {{ ?item wdt:P276 wd:Q252 }}
  UNION {{ ?item wdt:P1366 wd:Q252 }} UNION {{ ?item wdt:P36/wdt:P17 wd:Q252 }}
}}"""
SUBCLASS_QUERY = PREFIXES + f"""SELECT DISTINCT ?item WHERE {{
  VALUES ?item {{ __CLASSES__ }}
  VALUES ?root {{ {_values_clause(POLITY_CLASSES)} }}
  ?item wdt:P279* ?root .
}}"""

Sparql = Callable[[str], list[dict[str, Any]]]
Api = Callable[[dict[str, str]], dict[str, Any]]


def to_years(raw_time: str, precision: int) -> tuple[int, int] | None:
    """Wikidata JSON time -> inclusive (earliest, latest) in astronomical years (1 BCE = 0).

    JSON writes 44 BCE as -0044; SPARQL writes it as -0043, so never feed SPARQL values here.
    """
    match = re.match(r"([+-])(\d+)-", raw_time)
    if not match or precision < 7:
        return None
    n, bce = int(match[2]), match[1] == "-"
    if n == 0:
        return None
    if precision >= 9:
        return (1 - n, 1 - n) if bce else (n, n)
    if precision == 8:
        d = n // 10 * 10
        return (-8 - d, 1 - max(d, 1)) if bce else (d, d + 9)
    c = -(-n // 100)
    return (1 - 100 * c, -100 * (c - 1)) if bce else (100 * (c - 1) + 1, 100 * c)


def _values(entity: dict[str, Any], prop: str) -> list[tuple[str, Any]]:
    """(rank, value) of every usable statement; deprecated and unknown values are left out."""
    return [
        (s["rank"], s["mainsnak"]["datavalue"]["value"])
        for s in entity.get("claims", {}).get(prop, [])
        if s["rank"] != "deprecated" and "datavalue" in s["mainsnak"]
    ]


def _best(values: list[tuple[str, Any]]) -> list[Any]:
    return [v for rank, v in values if rank == "preferred"] or [v for _, v in values]


def _date(entity: dict[str, Any], prop: str, *, end: bool) -> dict[str, Any] | None:
    dated = [(to_years(v["time"], v["precision"]), v) for v in _best(_values(entity, prop))]
    dated = [(years, v) for years, v in dated if years]
    if not dated:
        return None
    _, value = max(dated, key=lambda x: x[0][1]) if end else min(dated, key=lambda x: x[0][0])
    return {"time": value["time"], "precision": value["precision"]}


def search_names(seed: dict[str, Any]) -> list[str]:
    names = [seed["name"], *seed["variants"]]
    return [f"{prefix}{n}" for n in names for prefix in ("", "Kerajaan ", "Kesultanan ")]


def _qids(rows: Iterable[dict[str, Any]]) -> set[str]:
    return {row["item"]["value"].rsplit("/", 1)[-1] for row in rows}


def collect(
    seeds: list[dict[str, Any]], sparql: Sparql, api: Api, known: Iterable[str] = ()
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Run both channels and return (items, counts).

    `known` QIDs (existing candidates) are asked again, otherwise a later redirect would never be noticed.
    """
    found: dict[str, set[str]] = defaultdict(set)
    for qid in known:
        found[qid].add("candidate")
    for qid in _qids(sparql(CLASS_QUERY)):
        found[qid].add("class")
    for seed in seeds:
        if seed["kind"] != "polity":
            continue
        for name in search_names(seed):
            for lang in ("id", "en"):
                hits = api({"action": "wbsearchentities", "search": name, "language": lang, "limit": str(SEARCH_LIMIT)})["search"]
                for hit in hits:
                    found[hit["id"]].add(f"name:{seed['id']}")

    entities: dict[str, dict[str, Any]] = {}
    redirects: dict[str, set[str]] = defaultdict(set)
    for batch in _chunks(sorted(found), 50):
        response = api({"action": "wbgetentities", "ids": "|".join(batch), "props": "info|labels|aliases|claims",
                        "languages": "id|en"})
        for asked, entity in response["entities"].items():
            if "missing" in entity:
                continue
            asked = entity.get("redirects", {}).get("from", asked)
            qid = entity["id"]
            entities[qid] = entity
            if asked != qid:
                redirects[qid].add(asked)
                found[qid] |= found[asked]

    p31 = {qid: sorted({v["id"] for _, v in _values(e, "P31")}) for qid, e in entities.items()}
    kept = [q for q in entities if not EXCLUDED_CLASSES & set(p31[q])]
    classes = sorted({c for q in kept for c in p31[q]})
    polity_classes: set[str] = set()
    for batch in _chunks(classes, 200):
        polity_classes |= _qids(sparql(SUBCLASS_QUERY.replace("__CLASSES__", _values_clause(batch))))

    # Some polities have no Indonesian or English label; keep whatever languages they do have.
    for batch in _chunks(sorted(q for q in kept if not entities[q].get("labels")), 50):
        response = api({"action": "wbgetentities", "ids": "|".join(batch), "props": "labels"})
        for entity in response["entities"].values():
            entities[entity["id"]]["labels"] = entity.get("labels", {})

    items = []
    for qid in sorted(kept, key=lambda q: int(q[1:])):
        entity = entities[qid]
        coords = _best(_values(entity, "P625"))
        items.append({
            "qid": qid,
            "redirected_from": sorted(redirects[qid]),
            "labels": {k: v["value"] for k, v in sorted(entity.get("labels", {}).items())},
            "aliases": {k: [a["value"] for a in v] for k, v in sorted(entity.get("aliases", {}).items())},
            "p31": p31[qid],
            "is_polity_class": bool(polity_classes & set(p31[qid])),
            "start": _date(entity, "P571", end=False),
            "end": _date(entity, "P576", end=True),
            "coord": [coords[0]["longitude"], coords[0]["latitude"]] if coords else None,
            "found_by": sorted(found[qid]),
        })
    counts = {
        "class": sum("class" in i["found_by"] for i in items),
        "name": sum(any(f.startswith("name:") for f in i["found_by"]) for i in items),
        "excluded": len(entities) - len(kept),
        "items": len(items),
    }
    return items, counts


def _live_sparql(client: SparqlClient) -> Sparql:
    def run(query: str) -> list[dict[str, Any]]:
        # QLever first: WDQS times out on CLASS_QUERY (checked 2026-12-23), QLever answers in seconds.
        client.endpoint = QLEVER_ENDPOINT
        try:
            return client.query(query)
        except (OSError, RuntimeError):
            client.endpoint = WDQS_ENDPOINT
            return client.query(query)

    return run


def _live_api(client: SparqlClient) -> Api:
    def call(params: dict[str, str]) -> dict[str, Any]:
        url = f"{API_URL}?{urllib.parse.urlencode({**params, 'format': 'json'})}"
        problem: Any = None
        for attempt in range(8):
            wait = min(2.0 ** (attempt + 1), 60)
            try:
                data = client._http_get_json(url, "application/json")
                if "error" not in data:  # the API reports rate limits and lag as HTTP 200
                    time.sleep(0.05)
                    return data
                problem = data["error"]
                if not re.search("busy|lag|ratelimited|readonly|internal_api_error", problem.get("code", "")):
                    break
            except urllib.error.HTTPError as exc:
                problem = exc
                if exc.code != 429 and exc.code < 500:
                    break
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                if retry_after and retry_after.isdigit():
                    wait = min(int(retry_after), 60)
            except (OSError, http.client.HTTPException, ValueError) as exc:  # reset, timeout, truncated reply
                problem = exc
            time.sleep(wait)
        raise RuntimeError(f"Wikidata API failed for {params}: {problem}")

    return call


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m hag.registry.fetch_wikidata")
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    folder = parser.parse_args(argv).dir
    client = SparqlClient()
    try:
        known = [c["qid"] for c in load(folder / "candidates.json")["candidates"] if c["qid"]]
        items, counts = collect(load(folder / "seeds.json")["seeds"], _live_sparql(client), _live_api(client), known)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Fetch failed, nothing written: {exc}", file=sys.stderr)
        return 1
    meta = {
        "fetched_at": datetime.now(timezone.utc).date().isoformat(), "endpoints": [*client.used_endpoints, API_URL],
        "query_version": QUERY_VERSION,
        "queries": {
            "class": CLASS_QUERY, "subclass": SUBCLASS_QUERY,
            "name": f"wbsearchentities id+en, limit {SEARCH_LIMIT}: polity seeds, bare and with Kerajaan/Kesultanan",
            "excluded_p31": " ".join(sorted(EXCLUDED_CLASSES)),
        },
        "license": "CC0", "counts": counts,
    }
    dump(folder / "raw" / "wikidata.json", {"meta": meta, "items": items})
    print(counts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
