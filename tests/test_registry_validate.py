"""Tests for hag.registry.validate (R1-01). One broken copy of a valid fixture per rule."""
from copy import deepcopy
import json
from pathlib import Path
import shutil

import pytest

from hag.registry.common import DEFAULT_DIR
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
                _candidate("wd:Q1", qid="Q1", seed_refs=["seed:contoh"], status="promoted", status_ref="pol:contoh",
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
            "meta": {"fetched_at": "2026-12-23", "endpoint": "https://example.org", "query_version": 1,
                     "query": "SELECT", "license": "CC0", "counts": {"class": 1}},
            "items": [{"qid": "Q1", "redirected_from": [], "labels": {"id": "Contoh"}, "aliases": {"id": ["C"]},
                       "p31": [], "is_polity_class": False,
                       "start": {"time": "+1300-00-00T00:00:00Z", "precision": 7}, "end": None,
                       "coord": [97.2, 5.1], "found_by": ["class"]}],
        },
        "cliopatria": {
            "meta": {"fetched_at": "2026-12-23", "tag": "v0.2.2", "file": "x.zip", "bytes": 1, "sha256": "a" * 64,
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
    # candidates
    (("candidates", "candidates", 0), {"status_ref": "pol:tidak-ada"}, "unknown polity"),
    (("candidates", "candidates", 0), {"reviewed": None}, "needs a 'reviewed' date"),
    (("candidates", "candidates", 0), {"seed_refs": ["seed:tidak-ada"]}, "unknown seed"),
    (("candidates", "candidates", 0), {"start_raw": {"earliest": 2, "latest": 1, "via": "wikidata"}}, "earliest > latest"),
    (("candidates", "candidates", 1), {"status_ref": "clio:contoh"}, "must point to another candidate"),
    (("candidates", "candidates", 1), {"status_ref": "wd:Q9"}, "must point to another candidate"),
    (("candidates", "candidates", 1), {"status_reason": None}, "needs status_reason"),
    (("candidates", "candidates", 1), {"status": "rejected", "status_reason": None}, "needs status_reason"),
    (("candidates", "candidates", 2), {"reviewed": "2026-12-23"}, "cannot carry a triage decision"),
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
    (("polities", "polities", 0, "sources", 0), {"kind": "dataset"}, "level 1 needs a read source"),
    (("polities", "polities", 0, "sources", 0), {"kind": "other"}, "level 1 needs a read source"),
    (("polities", "polities", 0, "sources", 0), {"supports": ["start"]}, "level 1 needs a read source"),
    (("polities", "polities", 0, "sources", 0), {"kind": "wiki"}, "'confirmed' needs"),
    (("polities", "polities", 0, "sources", 1), {"id": "src:buku"}, "duplicate source id"),
    # raw
    (("wikidata", "items", 0), {"coord": [1]}, "invalid 'coord'"),
    (("wikidata", "meta"), {"fetched_at": "23 Des"}, "invalid 'fetched_at'"),
    (("cliopatria", "items", 0), {"match": []}, "invalid 'match'"),
    (("cliopatria", "items", 0), {"phases": [{"from": 2, "to": 1, "bbox": [0, 0, 1, 1]}]}, "phase from > to"),
    (("cliopatria", "meta"), {"sha256": "x"}, "invalid 'sha256'"),
]


@pytest.mark.parametrize("path, change, message", CASES, ids=[f"{c[0][0]}-{c[2]}" for c in CASES])
def test_rule(path: tuple, change: dict, message: str) -> None:
    docs = _docs()
    target = docs
    for key in path:
        target = target[key]
    target.update(deepcopy(change))
    assert any(message in e for e in validate(**docs)), validate(**docs)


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
