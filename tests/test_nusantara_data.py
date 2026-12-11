"""Tests verifying curated Nusantara dataset (T-03, D-06, Q-03..Q-05)."""
from datetime import date
import json
from pathlib import Path
import subprocess
import sys

from hag.validate import validate

REPO_ROOT = Path(__file__).resolve().parent.parent
NUSANTARA_PATH = REPO_ROOT / "data" / "curated" / "nusantara.json"
EUROPE_FROZEN_PATH = REPO_ROOT / "data" / "frozen" / "europe.json"
EUROPE_CURATED_PATH = REPO_ROOT / "data" / "curated" / "europe_curated.json"

FORBIDDEN_UNIDENTIFIED_QIDS = {
    "Q108731733",
    "Q126926740",
    "Q108104034",
    "Q108104025",
    "Q108104535",
    "Q108104425",
}


def _load() -> tuple[dict, dict[str, dict], list[dict]]:
    doc = json.loads(NUSANTARA_PATH.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in doc["nodes"]}
    edges = doc["edges"]
    return doc, nodes, edges


def _is_active(edge: dict, on_date: str) -> bool:
    d = date.fromisoformat(on_date)
    start = date.fromisoformat(edge["from"])
    end = date.fromisoformat(edge["to"]) if edge.get("to") is not None else None
    return start <= d and (end is None or d < end)


def test_nusantara_validate_clean_and_cli_exit_0():
    doc, _, _ = _load()
    assert validate(doc) == []

    res = subprocess.run(
        [sys.executable, "-m", "hag.validate", str(NUSANTARA_PATH)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr


def test_g1_giyanti_boundary_1755_02_12_and_13_and_1749_overlap():
    _, _, edges = _load()
    ruled = [e for e in edges if e["type"] == "RULED"]

    active_12 = {(e["src"], e["dst"]) for e in ruled if _is_active(e, "1755-02-12")}
    active_13 = {(e["src"], e["dst"]) for e in ruled if _is_active(e, "1755-02-13")}

    # 1755-02-12: only PB III ruling Mataram
    assert active_12 == {("Q2099707", "Q402145")}
    # 1755-02-13: PB III ruling Surakarta + HB I ruling Yogyakarta
    assert active_13 == {("Q2099707", "Q2122499"), ("Q1135417", "Q2114397")}

    # Real overlap 15-20 Dec 1749: PB II and PB III both ruling Mataram
    active_1749 = {(e["src"], e["dst"]) for e in ruled if _is_active(e, "1749-12-16")}
    assert active_1749 == {("Q1903767", "Q402145"), ("Q2099707", "Q402145")}


def test_g5_family_path_pb3_pb2_amangkurat4_hb1():
    _, _, edges = _load()
    child_of = {(e["src"], e["dst"]) for e in edges if e["type"] == "CHILD_OF"}

    # PB III -> PB II -> Amangkurat IV <- HB I
    assert ("Q2099707", "Q1903767") in child_of
    assert ("Q1903767", "Q748484") in child_of
    assert ("Q1135417", "Q748484") in child_of


def test_g6_said_nephew_and_son_in_law_of_mangkubumi():
    _, _, edges = _load()
    child_of = {(e["src"], e["dst"]) for e in edges if e["type"] == "CHILD_OF"}
    married = {frozenset((e["src"], e["dst"])) for e in edges if e["type"] == "MARRIED"}

    # Nephew: MN I -> Pangeran Arya Mangkunegara -> Amangkurat IV <- HB I
    assert ("Q669258", "Q108104533") in child_of
    assert ("Q108104533", "Q748484") in child_of
    assert ("Q1135417", "Q748484") in child_of

    # Son-in-law: MN I MARRIED GKR Bendara CHILD_OF HB I
    assert frozenset(("Q669258", "cur:gkr-bendara")) in married
    assert ("cur:gkr-bendara", "Q1135417") in child_of


def test_no_forbidden_qids_no_dynasty_and_no_id_clash_with_europe():
    _, nodes, edges = _load()
    all_ids = set(nodes)
    assert all_ids.isdisjoint(FORBIDDEN_UNIDENTIFIED_QIDS)
    assert not any(n["label"] == "Dynasty" for n in nodes.values())

    # No edge references any forbidden QID
    for e in edges:
        assert e["src"] not in FORBIDDEN_UNIDENTIFIED_QIDS
        assert e["dst"] not in FORBIDDEN_UNIDENTIFIED_QIDS

    # No ID clash with Europe datasets (unique constraints apply cross-era)
    eu_frozen = json.loads(EUROPE_FROZEN_PATH.read_text(encoding="utf-8"))
    eu_curated = json.loads(EUROPE_CURATED_PATH.read_text(encoding="utf-8"))
    europe_ids = {n["id"] for n in eu_frozen["nodes"] + eu_curated["nodes"]}
    assert all_ids.isdisjoint(europe_ids)


def test_disputed_conflicts_and_low_certainty_recorded():
    _, nodes, edges = _load()

    # Birth date conflicts recorded
    assert nodes["Q1135417"]["born_certainty"] == "disputed"
    assert nodes["Q1903767"]["born_certainty"] == "disputed"
    assert nodes["Q669258"]["born_certainty"] == "disputed"

    # Salatiga treaty disputed date + Javanese date
    salatiga = nodes["cur:perjanjian-salatiga"]
    assert salatiga["signed_certainty"] == "disputed"
    assert salatiga["date_javanese"] == "Sabtu Legi, 5 Jumadil Awal AJ 1684"

    # HB I & MN I RULED.from disputed (D-06)
    hb1_ruled = [e for e in edges if e["type"] == "RULED" and e["src"] == "Q1135417"][0]
    mn1_ruled = [e for e in edges if e["type"] == "RULED" and e["src"] == "Q669258"][0]
    assert hb1_ruled["from_certainty"] == "disputed"
    assert mn1_ruled["from_certainty"] == "disputed"

    # HB I SIGNED Salatiga certainty low
    hb1_sal = [
        e for e in edges
        if e["type"] == "SIGNED" and e["src"] == "Q1135417" and e["dst"] == "cur:perjanjian-salatiga"
    ][0]
    assert hb1_sal["certainty"] == "low"
    assert "Danurejo" in hb1_sal["note"]
