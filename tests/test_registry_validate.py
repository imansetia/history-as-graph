"""Tests for hag.registry.validate (R1-01). One broken copy of a valid fixture per rule."""
from copy import deepcopy
import json
from pathlib import Path
import shutil

import pytest

from hag.registry.common import DEFAULT_DIR, load
from hag.registry.extract_cliopatria import SHA256
from hag.registry.merge import not_in_raw
from hag.registry.validate import main, validate


def _candidate(cid: str, **extra) -> dict:
    return {
        "id": cid, "names": [{"text": "Contoh", "lang": "id"}], "qid": None, "qid_aliases": [],
        "discovered_via": ["seed"], "seed_refs": [], "region_guess": None, "start_raw": None, "end_raw": None,
        "coord": None, "status": "unreviewed", "status_ref": None, "status_reason": None, "reviewed": None, **extra,
    }


def _docs() -> dict:
    """Invented fixture data, not history."""
    return {
        "seeds": {
            "meta": {"origin": "tes", "note": "tes"},
            "seeds": [
                {"id": "seed:contoh", "kind": "polity", "name": "Contoh", "variants": [], "region": "jawa"},
                {"id": "group:lain", "kind": "group", "name": "Lain", "variants": [], "region": "jawa"},
            ],
        },
        "candidates": {
            "candidates": [
                _candidate("wd:Q1", qid="Q1", seed_refs=["seed:contoh"], region_guess="jawa", status="promoted", status_ref="pol:contoh",
                           reviewed="2026-12-23", start_raw={"earliest": 1201, "latest": 1300, "via": "wikidata"}),
                _candidate("clio:contoh", status="duplicate", status_ref="wd:Q1", status_reason="sama",
                           reviewed="2026-12-23"),
                _candidate("seed:contoh"),
            ]
        },
        "polities": {
            "polities": [{
                "id": "pol:contoh", "level": 1, "name": "Contoh",
                "names": [{"text": "Contoh", "lang": "id", "source": "src:buku"}],
                "region": "jawa", "other_regions": [], "scope": "core", "type": "kingdom", "type_notes": None,
                "evidence_status": "confirmed",
                "start": {"earliest": 1201, "latest": 1300, "precision": "century", "source": "src:buku", "note": None},
                "end": None, "external_ids": {"wikidata": "Q1"},
                "sources": [
                    {"id": "src:buku", "citation": "Buku", "url": None, "locator": "hlm. 1", "accessed": "2026-12-23",
                     "kind": "academic", "supports": ["name", "start"]},
                    {"id": "src:data", "citation": "Data", "url": "https://example.org/x", "locator": None,
                     "accessed": "2026-12-23", "kind": "dataset", "supports": ["type"]},
                ],
                "gaps": ["region", "type", "end"], "notes": None, "audited": "2026-12-23",
            }]
        },
        "wikidata": {
            "meta": {"fetched_at": "2026-12-23", "endpoints": ["https://example.org"], "query_version": 1,
                     "queries": {"class": "SELECT"}, "license": "CC0", "counts": {"class": 1}},
            "items": [{"qid": "Q1", "redirected_from": [], "labels": {"id": "Contoh"}, "aliases": {"id": ["C"]},
                       "p31": [], "is_polity_class": False,
                       "start": {"time": "+1300-00-00T00:00:00Z", "precision": 7}, "end": None,
                       "coord": [97.2, 5.1], "found_by": ["class"]}],
        },
        "cliopatria": {
            "meta": {"fetched_at": "2026-12-23", "tag": "v0.2.2", "file": "x.zip", "bytes": 1, "sha256": SHA256,
                     "license": "CC BY 4.0", "attribution": "x"},
            "items": [{"name": "Contoh", "qid": None, "wikipedia": None, "match": ["centroid"],
                       "phases": [{"from": 1300, "to": 1350, "bbox": [95.0, 1.0, 104.0, 6.0]}]}],
        },
    }


def test_valid_fixture_passes() -> None:
    assert validate(**_docs()) == []


def test_raw_files_are_optional() -> None:
    docs = _docs()
    del docs["wikidata"], docs["cliopatria"]
    assert validate(**docs) == []


YEARS = {"earliest": 1201, "latest": 1300, "precision": "century", "source": "src:buku", "note": None}

# (path to the entry, fields to change, expected text in the error)
CASES = [
    # seeds
    (("seeds", "seeds", 0), {"region": "eropa"}, "invalid 'region'"),
    (("seeds", "seeds", 0), {"kind": "group"}, "prefix does not match"),
    (("seeds", "seeds", 0), {"id": "group:lain", "kind": "group"}, "duplicate id"),
    (("seeds", "seeds", 0), {"extra": 1}, "unknown field"),
    (("seeds",), {"meta": {"origin": "tes"}}, "'meta' needs origin and note"),
    (("seeds", "seeds"), [1], "must be an object"),
    (("seeds", "seeds"), [{}], "missing 'id'"),
    # candidates
    (("candidates", "candidates", 0), {"status_ref": "pol:tidak-ada"}, "unknown polity"),
    (("candidates", "candidates", 0), {"reviewed": None}, "needs a 'reviewed' date"),
    (("candidates", "candidates", 0), {"seed_refs": ["seed:tidak-ada"]}, "unknown seed"),
    (("candidates", "candidates", 0), {"start_raw": {"earliest": 2, "latest": 1, "via": "wikidata"}}, "earliest > latest"),
    (("candidates", "candidates", 1), {"status_ref": "clio:contoh"}, "must point to another candidate"),
    (("candidates", "candidates", 1), {"status_ref": "wd:Q9"}, "must point to another candidate"),
    (("candidates", "candidates", 1), {"status_reason": None}, "needs status_reason"),
    (("candidates", "candidates", 1), {"status": "rejected", "status_reason": None}, "needs status_reason"),
    (("candidates", "candidates", 2), {"status_ref": "wd:Q1"}, "cannot have a status_ref"),
    (("candidates", "candidates", 2), {"region_guess": "sumatra"}, "region_guess must be"),
    (("candidates", "candidates", 1), {"status": "reference", "status_ref": None, "status_reason": None}, "needs status_reason"),
    (("candidates", "candidates", 1), {"status": "reference"}, "'reference' cannot have a status_ref"),
    (("candidates", "candidates", 1), {"status": "rejected"}, "'rejected' cannot have a status_ref"),
    (("candidates", "candidates", 2), {"status": "selesai"}, "invalid 'status'"),
    (("candidates", "candidates", 2), {"status": "duplicate", "status_ref": "clio:contoh", "status_reason": "x",
                                       "reviewed": "2026-12-23"}, "itself a duplicate"),
    (("candidates", "candidates", 2), {"id": "clio:contoh"}, "duplicate id"),
    # polities
    (("polities", "polities", 0), {"level": 2}, "invalid 'level'"),
    (("polities", "polities", 0), {"region": "perbatasan"}, "go together"),
    (("polities", "polities", 0), {"scope": "border"}, "go together"),
    (("polities", "polities", 0), {"other_regions": ["jawa"]}, "repeats region"),
    (("polities", "polities", 0), {"type": "other"}, "needs notes"),
    (("polities", "polities", 0), {"gaps": ["region", "type"]}, "'end' is null but not in gaps"),
    (("polities", "polities", 0), {"gaps": ["type", "end"]}, "'region' has no supporting source"),
    (("polities", "polities", 0), {"gaps": ["region", "end"]}, "'type' has no supporting source"),  # dataset only
    (("polities", "polities", 0), {"names": [{"text": "X", "lang": "id", "source": "src:x"}]}, "unknown source"),
    (("polities", "polities", 0), {"start": {**YEARS, "source": "src:x"}}, "unknown source"),
    (("polities", "polities", 0), {"start": {**YEARS, "source": "src:data"}}, "does not support 'start'"),
    (("polities", "polities", 0), {"start": {**YEARS, "precision": "year"}}, "needs earliest = latest"),
    (("polities", "polities", 0), {"start": {**YEARS, "earliest": 1200}}, "full century"),
    (("polities", "polities", 0), {"start": {**YEARS, "precision": "decade"}}, "full decade"),
    (("polities", "polities", 0), {"end": {**YEARS, "earliest": 1101, "latest": 1200}}, "after end.latest"),
    (("polities", "polities", 0), {"sources": []}, "invalid 'sources'"),
    (("polities", "polities", 0, "sources", 0), {"kind": "dataset"}, "level 1 needs one read source"),
    (("polities", "polities", 0, "sources", 0), {"kind": "other"}, "level 1 needs one read source"),
    (("polities", "polities", 0, "sources", 0), {"supports": ["start"]}, "level 1 needs one read source"),
    (("polities", "polities", 0, "sources", 0), {"kind": "wiki"}, "'confirmed' needs"),
    (("polities", "polities", 0, "sources", 1), {"id": "src:buku"}, "duplicate source id"),
    (("polities", "polities", 0), {"start": {**YEARS, "earliest": 1300, "latest": 1201}}, "earliest > latest"),
    (("polities", "polities", 0), {"start": {**YEARS, "earliest": -5, "latest": 0, "precision": "decade"}}, "full decade"),
    (("polities", "polities", 0), {"gaps": ["region", "type", "start", "end"]}, "is not a gap"),
    (("polities", "polities", 0), {"names": [{"text": "X", "lang": "id", "source": "src:data"}]}, "does not support 'name'"),
    (("polities", "polities"), "repeat", "duplicate id"),
    # raw
    (("wikidata", "items"), "repeat", "duplicate id"),
    (("cliopatria", "items"), "repeat", "sorted and unique"),
    (("cliopatria", "items", 0), {"phases": [{"from": 1, "to": 2, "bbox": [10, 10, 0, 0]}]}, "invalid 'phases'"),
    (("cliopatria", "meta"), {"tag": "v9.9.9"}, "invalid 'tag'"),
    (("cliopatria", "meta"), {"license": "proprietary"}, "invalid 'license'"),
    (("wikidata", "items", 0), {"coord": [1]}, "invalid 'coord'"),
    (("wikidata", "meta"), {"fetched_at": "23 Des"}, "invalid 'fetched_at'"),
    (("cliopatria", "items", 0), {"match": []}, "invalid 'match'"),
    (("cliopatria", "items", 0), {"phases": [{"from": 2, "to": 1, "bbox": [0, 0, 1, 1]}]}, "phase from > to"),
    (("cliopatria", "meta"), {"sha256": "x"}, "invalid 'sha256'"),
]


@pytest.mark.parametrize("path, change, message", CASES, ids=[f"{c[0][0]}-{c[2]}" for c in CASES])
def test_rule(path: tuple, change: dict | list | str, message: str) -> None:
    docs = _docs()
    target = docs
    for key in path:
        target = target[key]
    if change == "repeat":
        target.append(deepcopy(target[0]))
    elif isinstance(change, list):
        target += change
    else:
        target.update(deepcopy(change))
    assert any(message in e for e in validate(**docs)), validate(**docs)


def test_raw_items_must_be_sorted() -> None:
    docs = _docs()
    items = docs["wikidata"]["items"]
    items[:] = [{**items[0], "qid": q} for q in ("Q10", "Q9")]
    assert validate(**docs) == ["wikidata: items must be sorted and unique"]


def test_undecided_candidate_may_carry_a_note() -> None:
    docs = _docs()
    docs["candidates"]["candidates"][2].update(
        reviewed="2026-12-23", status_reason="menunggu sumber", region_guess="sumatra")
    assert validate(**docs) == []


def test_reference_status_is_valid() -> None:
    docs = _docs()
    docs["candidates"]["candidates"][2].update(status="reference", reviewed="2026-12-24", status_reason="negara modern")
    assert validate(**docs) == []


def test_decade_next_to_year_zero_is_valid() -> None:
    docs = _docs()
    docs["polities"]["polities"][0]["start"].update(earliest=-8, latest=0, precision="decade")
    assert validate(**docs) == []


def test_committed_candidates_were_all_fetched() -> None:
    """Otherwise their dates silently stay Cliopatria map years (audit A-01)."""
    candidates = load(DEFAULT_DIR / "candidates.json")["candidates"]
    assert not_in_raw(candidates, load(DEFAULT_DIR / "raw" / "wikidata.json")["items"]) == []


def test_level_one_needs_a_single_source_for_name_and_more() -> None:
    docs = _docs()
    polity = docs["polities"]["polities"][0]
    polity["evidence_status"] = "limited"
    polity["sources"][0]["supports"] = ["name"]
    polity["sources"].append({**polity["sources"][0], "id": "src:lain", "supports": ["start"]})
    polity["start"]["source"] = "src:lain"
    assert any("needs one read source" in e for e in validate(**docs))


def test_wiki_source_allows_limited() -> None:
    docs = _docs()
    polity = docs["polities"]["polities"][0]
    polity["sources"][0]["kind"] = "wiki"
    polity["evidence_status"] = "limited"
    assert validate(**docs) == []


def test_overlapping_uncertain_dates_are_allowed() -> None:
    docs = _docs()
    polity = docs["polities"]["polities"][0]
    polity["end"] = {**YEARS, "earliest": 1250, "latest": 1280, "precision": "range"}
    polity["sources"][0]["supports"].append("end")
    polity["gaps"].remove("end")
    assert validate(**docs) == []


@pytest.mark.parametrize("bad", [None, [], {}, {"candidates": [1, None]}])
def test_malformed_documents_are_reported_not_raised(bad) -> None:
    assert validate({}, bad, bad, bad if bad is not None else [], bad if bad is not None else [])


def test_cli_exit_codes(tmp_path: Path) -> None:
    assert main([]) == 0  # the committed registry
    assert main(["--dir", str(tmp_path)]) == 1
    shutil.copytree(DEFAULT_DIR, tmp_path / "r")
    assert main(["--dir", str(tmp_path / "r")]) == 0
    (tmp_path / "r" / "candidates.json").write_text(json.dumps({"candidates": [{}]}), encoding="utf-8")
    assert main(["--dir", str(tmp_path / "r")]) == 1
