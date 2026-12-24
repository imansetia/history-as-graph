"""Merge raw imports and seeds into data/registry/candidates.json (R1-04, "Identitas kandidat").

Only a shared QID merges two records; a shared name is printed as a proposal. Triage fields are never written here.
Usage: python -m hag.registry.merge [--dir D]
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from collections.abc import Iterable
from copy import deepcopy
from pathlib import Path
import sys
from typing import Any

from hag.registry.common import DEFAULT_DIR, dump, load, normalize, slugify
from hag.registry.fetch_wikidata import to_years
from hag.registry.validate import guess_region, validate

Item = dict[str, Any]


def _new(cid: str, qid: str | None = None) -> Item:
    return {
        "id": cid, "names": [], "qid": qid, "qid_aliases": [], "discovered_via": [], "seed_refs": [],
        "region_guess": None, "start_raw": None, "end_raw": None, "coord": None,
        "status": "unreviewed", "status_ref": None, "status_reason": None, "reviewed": None,
    }


def _add(values: list[str], new: Iterable[str]) -> None:
    values[:] = sorted({*values, *new})


def _add_names(candidate: Item, names: Iterable[tuple[str, str]]) -> None:
    known = {n["text"] for n in candidate["names"]}
    for text, lang in names:
        if text not in known:
            candidate["names"].append({"text": text, "lang": lang})
            known.add(text)


def _find(candidates: dict[str, Item], qid: str) -> Item | None:
    """The candidate that receives data for this QID; its own wd: id wins over a redirected one."""
    return candidates.get(f"wd:{qid}") or next(
        (c for c in candidates.values() if c["qid"] == qid or qid in c["qid_aliases"]), None
    )


def _merge_wikidata(candidates: dict[str, Item], item: Item, wanted: bool) -> None:
    qid, old = item["qid"], set(item["redirected_from"])
    for c in candidates.values():
        if c["qid"] in old:
            _add(c["qid_aliases"], [c["qid"]])
            c["qid"] = qid
    candidate = _find(candidates, qid)
    if candidate is None:
        if not wanted:
            return
        candidate = candidates[f"wd:{qid}"] = _new(f"wd:{qid}", qid)
    _add(candidate["qid_aliases"], old)
    _add_names(candidate, ((text, lang) for lang, text in item["labels"].items()))
    _add_names(candidate, ((text, lang) for lang, texts in item["aliases"].items()
                           for text in texts if len(text) > 2))  # shorter aliases are country codes such as "aw"
    _add(candidate["discovered_via"],
         {f"wikidata:{f.split(':')[0]}" for f in item["found_by"] if f != "candidate"})
    for field in ("start", "end"):
        years = item[field] and to_years(item[field]["time"], item[field]["precision"])
        if years:
            candidate[f"{field}_raw"] = {"earliest": years[0], "latest": years[1], "via": "wikidata"}
    candidate["coord"] = item["coord"] or candidate["coord"]


def _merge_cliopatria(candidates: dict[str, Item], item: Item) -> None:
    if item["match"] == ["overlap"]:
        return
    if item["qid"]:
        candidate = _find(candidates, item["qid"])
        cid = f"wd:{item['qid']}"
    else:
        candidate = next((c for c in candidates.values() if c["id"].startswith("clio:")
                          and any(n["text"] == item["name"] for n in c["names"])), None)
        base = cid = f"clio:{slugify(item['name'])}"
        suffix = 2
        while candidate is None and cid in candidates:
            cid, suffix = f"{base}-{suffix}", suffix + 1
    if candidate is None:
        candidate = candidates[cid] = _new(cid, item["qid"])
    _add_names(candidate, [(item["name"], "en")])
    _add(candidate["discovered_via"], ["cliopatria"])
    start = min(p["from"] for p in item["phases"])
    end = max(p["to"] for p in item["phases"])
    for field, year, pick in (("start_raw", start, min), ("end_raw", end, max)):
        current = candidate[field]
        if current and current["via"] == "wikidata":
            continue
        if current:  # several Cliopatria names can share one QID
            year = pick(year, current["earliest"])
        candidate[field] = {"earliest": year, "latest": year, "via": "cliopatria"}


def _keys(names: Iterable[str]) -> set[str]:
    return {normalize(n) for n in names} - {""}


def _merge_seeds(candidates: dict[str, Item], seeds: list[Item]) -> None:
    # A rejected hit does not count as finding the seed: "Obi" the island must not vanish behind obi the sash.
    imported = [(c, _keys(n["text"] for n in c["names"])) for c in candidates.values()
                if not c["id"].startswith("seed:") and c["status"] != "rejected"]
    for seed in seeds:
        names = [seed["name"], *seed["variants"]]
        hits = [c for c, keys in imported if keys & _keys(names)]
        if not hits:
            own = candidates.setdefault(seed["id"], _new(seed["id"]))
            _add_names(own, ((n, "id") for n in names))
            hits = [own]
        for c in hits:
            _add(c["seed_refs"], [seed["id"]])
            _add(c["discovered_via"], ["seed"])
    regions = {s["id"]: s["region"] for s in seeds}
    for c in candidates.values():
        if c["reviewed"] is None:  # after review the region is a human decision
            c["region_guess"] = guess_region(c["seed_refs"], regions)


def merge(seeds: list[Item], wikidata: list[Item], cliopatria: list[Item], existing: list[Item]) -> list[Item]:
    candidates = {c["id"]: deepcopy(c) for c in existing}
    from_cliopatria = {i["qid"] for i in cliopatria if i["match"] != ["overlap"]}
    for item in wikidata:
        # Items Cliopatria will add anyway are taken now, so a second run changes nothing.
        wanted = item["is_polity_class"] or not item["p31"] or bool({item["qid"], *item["redirected_from"]} & from_cliopatria)
        _merge_wikidata(candidates, item, wanted)
    for item in cliopatria:
        _merge_cliopatria(candidates, item)
    _merge_seeds(candidates, [s for s in seeds if s["kind"] == "polity"])

    def order(c: Item) -> tuple[str, int, str]:
        prefix, rest = c["id"].split(":", 1)
        return prefix, int(rest[1:]) if prefix == "wd" else 0, rest

    return sorted(candidates.values(), key=order)


OUT = ("duplicate", "rejected", "reference")


def duplicate_proposals(candidates: list[Item]) -> list[tuple[str, list[str]]]:
    """(shared key, ids) for undecided candidates that share a normalized name or a QID. Never applied automatically."""
    groups: dict[str, list[str]] = defaultdict(list)
    for c in candidates:
        if c["status"] in OUT:
            continue
        for key in _keys(n["text"] for n in c["names"]) | ({c["qid"]} if c["qid"] else set()):
            groups[key].append(c["id"])
    by_ids: dict[tuple[str, ...], str] = {}
    for key, ids in sorted(groups.items()):
        if len(ids) > 1:
            by_ids.setdefault(tuple(ids), key)
    return sorted((key, list(ids)) for ids, key in by_ids.items())


def ambiguous_seeds(candidates: list[Item]) -> list[tuple[str, list[str]]]:
    """Seeds attached to several candidates."""
    by_seed: dict[str, list[str]] = defaultdict(list)
    for c in candidates:
        for seed in c["seed_refs"] if c["status"] not in OUT else ():
            by_seed[seed].append(c["id"])
    return sorted((s, ids) for s, ids in by_seed.items() if len(ids) > 1)


def contested_candidates(candidates: list[Item]) -> list[tuple[str, list[str]]]:
    """Candidates claimed by several seeds."""
    return [(c["id"], c["seed_refs"]) for c in candidates if len(c["seed_refs"]) > 1 and c["status"] not in OUT]


def not_in_raw(candidates: list[Item], wikidata: list[Item]) -> list[str]:
    """Candidates whose QID was never fetched, so they still miss Wikidata dates and coordinates."""
    fetched = {q for i in wikidata for q in (i["qid"], *i["redirected_from"])}
    return [c["id"] for c in candidates if c["qid"] and c["qid"] not in fetched]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m hag.registry.merge")
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    folder = parser.parse_args(argv).dir
    try:
        seeds, old, polities = (load(folder / f"{n}.json") for n in ("seeds", "candidates", "polities"))
        wikidata, cliopatria = (load(folder / "raw" / f"{n}.json") for n in ("wikidata", "cliopatria"))
        errors = validate(seeds, old, polities, wikidata, cliopatria)
        if errors:
            raise ValueError("invalid input, run hag.registry.validate first:\n" + "\n".join(errors[:10]))
        merged = merge(seeds["seeds"], wikidata["items"], cliopatria["items"], old["candidates"])
        errors = validate(seeds, {"candidates": merged}, polities)
        if errors:
            raise ValueError("merge produced invalid candidates:\n" + "\n".join(errors[:10]))
    except (OSError, ValueError) as exc:
        print(f"Merge failed, nothing written: {exc}", file=sys.stderr)
        return 1
    dump(folder / "candidates.json", {"candidates": merged})
    skipped = len(wikidata["items"]) - sum(
        any(q in (c["qid"], *c["qid_aliases"]) for c in merged) for q in (i["qid"] for i in wikidata["items"])
    )
    print(f"{len(merged)} candidates ({len(merged) - len(old['candidates'])} new); "
          f"{skipped} Wikidata items kept in raw only (not a polity class)")
    missing = not_in_raw(merged, wikidata["items"])
    if missing:
        print(f"INCOMPLETE: {len(missing)} candidates are not in raw/wikidata.json; run fetch_wikidata and merge again")
    for title, rows in (
        ("Duplicate proposals", duplicate_proposals(merged)),
        ("Seeds with several candidates", ambiguous_seeds(merged)),
        ("Candidates with several seeds", contested_candidates(merged)),
    ):
        print(f"\n{title}: {len(rows)}")
        for key, ids in rows:
            print(f"  {key}: {', '.join(ids)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
