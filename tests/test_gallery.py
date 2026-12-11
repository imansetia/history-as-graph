"""Tests for the 7 gallery queries against the real data/history.rl store (T-06, R-10..R-12)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from hag.db import open_db
from hag.queries import QUERIES_DIR, load_gallery, run_query

REPO_ROOT = Path(__file__).resolve().parent.parent
HISTORY_RL = REPO_ROOT / "data" / "history.rl"


@pytest.fixture(scope="module")
def db():
    assert HISTORY_RL.is_file(), "data/history.rl must exist before running gallery tests"
    conn = open_db(HISTORY_RL, read_only=True)
    try:
        yield conn
    finally:
        conn.close()


def test_gallery_manifest_has_7_entries_and_cypher_files():
    entries = load_gallery()
    assert len(entries) == 7
    assert [e["id"] for e in entries] == ["g1", "g2", "g3", "g4", "g5", "g6", "g7"]
    for entry in entries:
        assert (QUERIES_DIR / entry["file"]).is_file()
        assert entry["cypher"].strip()
        assert entry["title"].strip()
        assert entry["question"].strip()
        assert entry["expected"].strip()
        assert isinstance(entry.get("title_en"), str) and entry["title_en"].strip()
        assert isinstance(entry.get("question_en"), str) and entry["question_en"].strip()
        assert isinstance(entry.get("expected_en"), str) and entry["expected_en"].strip()


def test_g1_europe_boundaries_and_1815(db):
    rows_05 = run_query(db, "g1", {"era": "europe", "d": "1910-05-05"})
    uk_05 = [r["ruler"] for r in rows_05 if r["country_id"] == "Q174193"]
    assert uk_05 == ["Edward VII"]

    rows_06 = run_query(db, "g1", {"era": "europe", "d": "1910-05-06"})
    uk_06 = [r["ruler"] for r in rows_06 if r["country_id"] == "Q174193"]
    assert uk_06 == ["George V"]

    # On 1815-06-18 Austria-Hungary (founded 1867-03-01) must not appear
    rows_1815 = run_query(db, "g1", {"era": "europe", "d": "1815-06-18"})
    assert "Q28513" not in {r["country_id"] for r in rows_1815}

    # JSON-ready ISO date strings and active alliances on 1914-06-28
    rows_1914 = run_query(db, "g1", {"era": "europe", "d": "1914-06-28"})
    assert json.dumps(rows_1914)
    assert all(isinstance(r["ruled_from"], str) for r in rows_1914)
    by_cid = {r["country_id"]: r for r in rows_1914}
    assert "Austria–Hungary" in by_cid["Q43287"]["allies"] or any(
        "Austria" in a for a in by_cid["Q43287"]["allies"]
    )


def test_g1_nusantara_giyanti_boundary(db):
    rows_12 = run_query(db, "g1", {"era": "nusantara", "d": "1755-02-12"})
    pairs_12 = {(r["ruler_id"], r["country_id"]) for r in rows_12}
    assert pairs_12 == {("Q2099707", "Q402145")}

    rows_13 = run_query(db, "g1", {"era": "nusantara", "d": "1755-02-13"})
    pairs_13 = {(r["ruler_id"], r["country_id"]) for r in rows_13}
    assert pairs_13 == {("Q2099707", "Q2122499"), ("Q1135417", "Q2114397")}


def test_g2_active_europe_treaties_on_1914_06_28(db):
    rows = run_query(db, "g2")
    treaty_ids = {r["treaty_id"] for r in rows}
    expected = {"Q1160895", "Q232388", "Q153867", "Q243799", "Q464399", "Q2996241"}
    assert treaty_ids == expected
    assert "Q567712" not in treaty_ids  # League of the Three Emperors lapsed

    # Signatories carry certainty so disputed P1891 signatories are visible
    by_tid = {r["treaty_id"]: r for r in rows}
    london_disputed = {
        s["id"] for s in by_tid["Q1160895"]["signatories"] if s["certainty"] == "disputed"
    }
    assert "Q58326" in london_disputed
    fr_ru_disputed = {
        s["id"] for s in by_tid["Q243799"]["signatories"] if s["certainty"] == "disputed"
    }
    assert "Q296076" in fr_ru_disputed
    assert all(isinstance(r["signed"], str) for r in rows)
    assert json.dumps(rows)


def test_g3_rulers_and_heirs_on_1914_06_27(db):
    rows = run_query(db, "g3")
    ah = [r for r in rows if r["country_id"] == "Q28513"]
    assert len(ah) == 1
    assert ah[0]["ruler_id"] == "Q51056"
    assert "Franz Joseph I" in ah[0]["ruler"]
    assert ah[0]["heir_id"] == "Q43063"
    assert "Franz Ferdinand" in ah[0]["heir"]


def test_g4_shortest_family_paths(db):
    # Default: George V (Q269412) -> Wilhelm II (Q2677) passes through Victoria (Q9439)
    rows_w = run_query(db, "g4")
    assert len(rows_w) == 1
    assert "Q9439" in rows_w[0]["node_ids"]
    assert len(rows_w[0]["node_names"]) == rows_w[0]["hops"] + 1
    assert len(rows_w[0]["rel_types"]) == rows_w[0]["hops"]

    # George V (Q269412) -> Nicholas II (Q40787): length 4 and does NOT pass through Victoria
    rows_n = run_query(db, "g4", {"a": "Q269412", "b": "Q40787"})
    assert len(rows_n) == 1
    assert rows_n[0]["hops"] == 4
    assert "Q9439" not in rows_n[0]["node_ids"]


def test_g5_giyanti_pb3_uncles_via_amangkurat4(db):
    rows = run_query(db, "g5")
    assert len(rows) == 2
    by_id = {r["paman_id"]: r for r in rows}
    assert "Q1135417" in by_id  # Hamengkubuwono I / Mangkubumi
    assert "Q108104533" in by_id  # Pangeran Arya Mangkunegara
    assert by_id["Q1135417"]["signed_giyanti"] is True
    for r in rows:
        assert r["ayah_id"] == "Q1903767"
        assert r["ayah"] == "Pakubuwono II"
        assert r["kakek_id"] == "Q748484"
        assert r["kakek"] == "Amangkurat IV"


def test_g6_said_nephew_and_son_in_law_of_mangkubumi(db):
    rows = run_query(db, "g6")
    by_rel = {r["relation"]: r for r in rows}
    assert set(by_rel) == {"keponakan", "menantu"}
    assert by_rel["keponakan"]["path_ids"] == ["Q669258", "Q108104533", "Q748484", "Q1135417"]
    assert by_rel["menantu"]["path_ids"] == ["Q669258", "cur:gkr-bendara", "Q1135417"]


def test_g7_disputed_and_low_both_eras(db):
    # Nusantara: must include HB I birth date and Salatiga date; every row has source
    nus = run_query(db, "g7", {"era": "nusantara"})
    assert nus
    assert all(isinstance(r["source"], str) and r["source"].strip() for r in nus)
    assert any(r["entity_id"] == "Q1135417" and r["field"] == "born" for r in nus)
    assert any(r["entity_id"] == "cur:perjanjian-salatiga" and r["field"] == "signed" for r in nus)
    assert any(
        r["scope"] == "edge"
        and r["entity_id"] == "Q1135417->cur:perjanjian-salatiga"
        and r["certainty"] == "low"
        for r in nus
    )

    # Europe: must include the 3 disputed SIGNED edges; every row has source
    eu = run_query(db, "g7", {"era": "europe"})
    assert eu
    assert all(isinstance(r["source"], str) and r["source"].strip() for r in eu)
    disputed_signed = {
        r["entity_id"]
        for r in eu
        if r["scope"] == "edge" and r["item_type"] == "SIGNED" and r["certainty"] == "disputed"
    }
    assert disputed_signed == {
        "Q58326->Q1160895",
        "Q15864->Q1160895",
        "Q296076->Q243799",
    }


def test_run_query_rejects_invalid_parameters(db):
    # Invalid date formats / impossible calendar date
    with pytest.raises(ValueError):
        run_query(db, "g1", {"era": "europe", "d": "1914/06/28"})
    with pytest.raises(ValueError):
        run_query(db, "g2", {"d": "1914-02-30"})

    # Invalid QID
    with pytest.raises(ValueError):
        run_query(db, "g4", {"a": "not-a-qid", "b": "Q2677"})
    with pytest.raises(ValueError):
        run_query(db, "g4", {"a": "Q269412", "b": "Q2677; MATCH (n) DELETE n"})

    # Unknown era
    with pytest.raises(ValueError):
        run_query(db, "g1", {"era": "asia", "d": "1914-06-28"})
    with pytest.raises(ValueError):
        run_query(db, "g7", {"era": "unknown"})

    # Unknown parameter name and unknown query id
    with pytest.raises(ValueError):
        run_query(db, "g5", {"extra": "1"})
    with pytest.raises(ValueError):
        run_query(db, "g99")
