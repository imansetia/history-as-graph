"""Tests for hag/build.py (T-04, R-01, R-07, Q-06)."""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import subprocess
import sys

import pytest

from hag.build import DEFAULT_OUTPUT, BuildError, build
from hag.db import open_db

REPO_ROOT = Path(__file__).resolve().parent.parent

RULER_AT_DATE = """
MATCH (p:Person)-[r:RULED]->(c:Country)
WHERE c.era = $era AND r.from <= date($d) AND (r.to IS NULL OR date($d) < r.to)
RETURN p.id AS pid, p.name AS ruler, c.id AS cid, c.name AS country
ORDER BY country, ruler
"""


def _write_json(path: Path, data: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


def _make_fixture_sources(tmp_path: Path) -> dict[str, tuple[Path, ...]]:
    europe_frozen = _write_json(
        tmp_path / "europe_frozen.json",
        {
            "era": "europe",
            "meta": {"endpoint": "https://example.invalid/sparql", "queries": ["01.rq"]},
            "nodes": [
                {
                    "label": "Person",
                    "id": "Q20875",
                    "name": "Edward VII",
                    "aliases": ["Albert Edward"],
                    "born": "1841-11-09",
                    "born_precision": "day",
                    "died": "1910-05-06",
                    "died_precision": "day",
                    "source": "https://www.wikidata.org/wiki/Q20875",
                    "certainty": "high",
                },
                {
                    "label": "Person",
                    "id": "Q269412",
                    "name": "George V",
                    "aliases": ["George Frederick Ernest Albert"],
                    "born": "1865-06-03",
                    "born_precision": "day",
                    "source": "https://www.wikidata.org/wiki/Q269412",
                    "certainty": "high",
                },
                {
                    "label": "Country",
                    "id": "Q174193",
                    "name": "United Kingdom of Great Britain and Ireland",
                    "type": "state",
                    "from": "1801-01-01",
                    "from_precision": "day",
                    "to": "1927-04-12",
                    "to_precision": "day",
                    "source": "https://www.wikidata.org/wiki/Q174193",
                    "certainty": "high",
                },
                {
                    "label": "Dynasty",
                    "id": "Q155483",
                    "name": "House of Saxe-Coburg and Gotha",
                    "source": "https://www.wikidata.org/wiki/Q155483",
                    "certainty": "high",
                },
                {
                    "label": "Treaty",
                    "id": "Q1160895",
                    "name": "Treaty of London",
                    "signed": "1839-04-19",
                    "signed_precision": "day",
                    "from": "1839-04-19",
                    "from_precision": "day",
                    "to": None,
                    "to_note": "1839-04-19 no end date in Wikidata",
                    "kind": "guarantee",
                    "source": "https://www.wikidata.org/wiki/Q1160895",
                    "certainty": "high",
                },
            ],
            "edges": [
                {
                    "type": "RULED",
                    "src": "Q20875",
                    "dst": "Q174193",
                    "from": "1901-01-22",
                    "from_precision": "day",
                    "to": "1910-05-06",
                    "to_precision": "day",
                    "source": "https://www.wikidata.org/wiki/Q20875",
                    "certainty": "high",
                },
                {
                    "type": "RULED",
                    "src": "Q269412",
                    "dst": "Q174193",
                    "from": "1910-05-06",
                    "from_precision": "day",
                    "to": None,
                    "source": "https://www.wikidata.org/wiki/Q269412",
                    "certainty": "high",
                },
                {
                    "type": "CHILD_OF",
                    "src": "Q269412",
                    "dst": "Q20875",
                    "parent_role": "father",
                    "source": "https://www.wikidata.org/wiki/Q269412",
                    "certainty": "high",
                },
                {
                    "type": "MEMBER_OF",
                    "src": "Q20875",
                    "dst": "Q155483",
                    "source": "https://www.wikidata.org/wiki/Q20875",
                    "certainty": "high",
                },
                {
                    "type": "SIGNED",
                    "src": "Q174193",
                    "dst": "Q1160895",
                    "date": "1839-04-19",
                    "date_precision": "day",
                    "source": "https://www.wikidata.org/wiki/Q1160895",
                    "certainty": "high",
                },
            ],
        },
    )

    europe_curated = _write_json(
        tmp_path / "europe_curated.json",
        {
            "era": "europe",
            "nodes": [],
            "edges": [
                {
                    "type": "HEIR_TO",
                    "src": "Q269412",
                    "dst": "Q174193",
                    "from": "1901-01-22",
                    "from_precision": "day",
                    "to": "1910-05-06",
                    "to_precision": "day",
                    "basis": "heir apparent",
                    "source": "https://en.wikipedia.org/wiki/George_V",
                    "certainty": "high",
                }
            ],
        },
    )

    nusantara = _write_json(
        tmp_path / "nusantara.json",
        {
            "era": "nusantara",
            "nodes": [
                {
                    "label": "Person",
                    "id": "Q2099707",
                    "name": "Pakubuwono III",
                    "aliases": ["Raden Mas Suryadi"],
                    "source": "https://www.wikidata.org/wiki/Q2099707",
                    "certainty": "high",
                },
                {
                    "label": "Person",
                    "id": "cur:hb-i",
                    "name": "Hamengkubuwono I",
                    "aliases": ["Raden Mas Sujana", "Pangeran Mangkubumi"],
                    "source": "https://en.wikipedia.org/wiki/Hamengkubuwono_I",
                    "certainty": "high",
                },
                {
                    "label": "Country",
                    "id": "cur:mataram",
                    "name": "Kesultanan Mataram",
                    "type": "state",
                    "from": "1586-01-01",
                    "from_precision": "year",
                    "to": "1755-02-13",
                    "to_precision": "day",
                    "source": "https://en.wikipedia.org/wiki/Mataram_Sultanate",
                    "certainty": "high",
                },
                {
                    "label": "Country",
                    "id": "cur:surakarta",
                    "name": "Kasunanan Surakarta",
                    "type": "state",
                    "from": "1755-02-13",
                    "from_precision": "day",
                    "source": "https://en.wikipedia.org/wiki/Surakarta_Sunanate",
                    "certainty": "high",
                },
                {
                    "label": "Country",
                    "id": "cur:yogyakarta",
                    "name": "Kesultanan Yogyakarta",
                    "type": "state",
                    "from": "1755-02-13",
                    "from_precision": "day",
                    "source": "https://en.wikipedia.org/wiki/Yogyakarta_Sultanate",
                    "certainty": "high",
                },
            ],
            "edges": [
                {
                    "type": "RULED",
                    "src": "Q2099707",
                    "dst": "cur:mataram",
                    "from": "1749-12-15",
                    "from_precision": "day",
                    "to": "1755-02-13",
                    "to_precision": "day",
                    "source": "https://en.wikipedia.org/wiki/Pakubuwono_III",
                    "certainty": "high",
                },
                {
                    "type": "RULED",
                    "src": "Q2099707",
                    "dst": "cur:surakarta",
                    "from": "1755-02-13",
                    "from_precision": "day",
                    "to": "1788-09-26",
                    "to_precision": "day",
                    "source": "https://en.wikipedia.org/wiki/Pakubuwono_III",
                    "certainty": "high",
                },
                {
                    "type": "RULED",
                    "src": "cur:hb-i",
                    "dst": "cur:yogyakarta",
                    "from": "1755-02-13",
                    "from_precision": "day",
                    "to": "1792-03-24",
                    "to_precision": "day",
                    "source": "https://en.wikipedia.org/wiki/Hamengkubuwono_I",
                    "certainty": "disputed",
                },
            ],
        },
    )

    return {
        "europe": (europe_frozen, europe_curated),
        "nusantara": (nusantara,),
    }


def _graph_counts(db) -> tuple[dict[str, int], dict[str, int]]:
    node_rows = list(db.execute("MATCH (n) RETURN labels(n)[0] AS lbl, count(n) AS c ORDER BY lbl"))
    edge_rows = list(db.execute("MATCH ()-[r]->() RETURN type(r) AS t, count(r) AS c ORDER BY t"))
    return ({r["lbl"]: r["c"] for r in node_rows}, {r["t"]: r["c"] for r in edge_rows})


def test_build_idempotent_reopen_readonly_and_cleanup(tmp_path: Path):
    sources = _make_fixture_sources(tmp_path)
    out = tmp_path / "history.rl"

    s1 = build(out, sources)
    assert out.is_file()
    assert not (tmp_path / "history.tmp.rl").exists()

    db = open_db(out, read_only=True)
    counts1 = _graph_counts(db)
    db.close()

    # Build a second time into the same path -> identical node/edge counts (R-07)
    s2 = build(out, sources)
    assert s1["eras"] == s2["eras"]

    db = open_db(out, read_only=True)
    counts2 = _graph_counts(db)
    db.close()

    assert counts1 == counts2
    assert counts2 == (
        {"Country": 4, "Dynasty": 1, "Person": 4, "Treaty": 1},
        {"CHILD_OF": 1, "HEIR_TO": 1, "MEMBER_OF": 1, "RULED": 5, "SIGNED": 1},
    )


def test_ruled_boundary_dates_and_null_to_not_stored(tmp_path: Path):
    sources = _make_fixture_sources(tmp_path)
    out = tmp_path / "history.rl"
    build(out, sources)

    db = open_db(out, read_only=True)
    try:
        # Europe boundary: 1910-05-05 Edward VII -> 1910-05-06 George V
        r_05 = list(db.execute(RULER_AT_DATE, {"era": "europe", "d": "1910-05-05"}))
        r_06 = list(db.execute(RULER_AT_DATE, {"era": "europe", "d": "1910-05-06"}))
        assert [r["ruler"] for r in r_05] == ["Edward VII"]
        assert [r["ruler"] for r in r_06] == ["George V"]

        # Nusantara boundary: 1755-02-12 PB III (Mataram) -> 1755-02-13 PB III (Surakarta) + HB I (Yogyakarta)
        n_12 = list(db.execute(RULER_AT_DATE, {"era": "nusantara", "d": "1755-02-12"}))
        n_13 = list(db.execute(RULER_AT_DATE, {"era": "nusantara", "d": "1755-02-13"}))
        assert [(r["ruler"], r["country"]) for r in n_12] == [("Pakubuwono III", "Kesultanan Mataram")]
        assert [(r["ruler"], r["country"]) for r in n_13] == [
            ("Pakubuwono III", "Kasunanan Surakarta"),
            ("Hamengkubuwono I", "Kesultanan Yogyakarta"),
        ]

        # to: null must not be stored as a property (r.to IS NULL is True, 'to' not in keys(r))
        rows = list(
            db.execute(
                "MATCH (p:Person {id: 'Q269412'})-[r:RULED]->(c:Country {id: 'Q174193'}) "
                "RETURN r.to IS NULL AS to_is_null, keys(r) AS rkeys"
            )
        )
        assert len(rows) == 1
        assert rows[0]["to_is_null"] is True
        assert "to" not in rows[0]["rkeys"]
    finally:
        db.close()


def test_property_types_era_and_unique_constraints(tmp_path: Path):
    sources = _make_fixture_sources(tmp_path)
    out = tmp_path / "history.rl"
    build(out, sources)

    db = open_db(out, read_only=True)
    try:
        # Dates returned as date objects (not str); aliases as list; non-date ISO text stays str
        p_row = list(
            db.execute(
                "MATCH (p:Person {id: 'Q20875'}) RETURN p.born AS born, p.died AS died, p.aliases AS aliases, p.era AS era"
            )
        )[0]
        assert isinstance(p_row["born"], date) and p_row["born"] == date(1841, 11, 9)
        assert isinstance(p_row["died"], date) and p_row["died"] == date(1910, 5, 6)
        assert p_row["aliases"] == ["Albert Edward"]
        assert p_row["era"] == "europe"

        t_row = list(
            db.execute(
                "MATCH (t:Treaty {id: 'Q1160895'}) "
                "RETURN t.signed AS signed, t.from AS f, t.to IS NULL AS to_null, t.to_note AS to_note"
            )
        )[0]
        assert isinstance(t_row["signed"], date) and t_row["signed"] == date(1839, 4, 19)
        assert isinstance(t_row["f"], date) and t_row["f"] == date(1839, 4, 19)
        assert t_row["to_null"] is True
        assert isinstance(t_row["to_note"], str) and "1839-04-19" in t_row["to_note"]

        s_row = list(
            db.execute("MATCH ()-[s:SIGNED]->(:Treaty {id: 'Q1160895'}) RETURN s.date AS d, s.era AS era")
        )[0]
        assert isinstance(s_row["d"], date) and s_row["d"] == date(1839, 4, 19)
        assert s_row["era"] == "europe"

        # Every node and every edge has era populated; meta is never loaded
        missing_node_era = list(db.execute("MATCH (n) WHERE n.era IS NULL RETURN count(n) AS c"))[0]["c"]
        missing_edge_era = list(db.execute("MATCH ()-[r]->() WHERE r.era IS NULL RETURN count(r) AS c"))[0]["c"]
        assert missing_node_era == 0
        assert missing_edge_era == 0
        meta_nodes = list(db.execute("MATCH (n) WHERE n.endpoint IS NOT NULL RETURN count(n) AS c"))[0]["c"]
        assert meta_nodes == 0
    finally:
        db.close()

    # Verify Q-06: unique constraint per label is enforced on the built store
    db = open_db(out)
    try:
        with pytest.raises(Exception):
            db.execute("CREATE (:Person {id: 'Q20875', name: 'Duplicate'})")
    finally:
        db.close()


def test_invalid_input_fails_and_preserves_existing_store(tmp_path: Path, monkeypatch):
    sources = _make_fixture_sources(tmp_path)
    out = tmp_path / "history.rl"

    # Stale temp + lock files from a previous interrupted build must be cleaned up
    stale_tmp = tmp_path / "history.tmp.rl"
    stale_lock = tmp_path / "history.tmp.rl.lock"
    stale_tmp.write_text("stale", encoding="utf-8")
    stale_lock.write_text("lock", encoding="utf-8")

    build(out, sources)
    assert not stale_tmp.exists()
    assert not stale_lock.exists()
    original_bytes = out.read_bytes()

    # Corrupt nusantara.json (invalid certainty)
    bad_path = tmp_path / "bad_nusantara.json"
    bad_doc = json.loads(sources["nusantara"][0].read_text(encoding="utf-8"))
    bad_doc["nodes"][0]["certainty"] = "totally-fake"
    _write_json(bad_path, bad_doc)

    bad_sources = {"europe": sources["europe"], "nusantara": (bad_path,)}
    with pytest.raises(BuildError):
        build(out, bad_sources)

    assert out.read_bytes() == original_bytes
    assert not (tmp_path / "history.tmp.rl").exists()

    # CLI main() must return exit code 1 and keep existing .rl intact
    from hag import build as build_mod

    real_build = build_mod.build
    monkeypatch.setattr(build_mod, "build", lambda out_p=build_mod.DEFAULT_OUTPUT: real_build(out_p, bad_sources))
    assert build_mod.main([str(out)]) == 1
    assert out.read_bytes() == original_bytes


def test_missing_era_file_fails_clearly_and_cli_exits_1(tmp_path: Path):
    sources = _make_fixture_sources(tmp_path)
    out = tmp_path / "history.rl"
    build(out, sources)
    original_bytes = out.read_bytes()

    missing = tmp_path / "does_not_exist.json"
    with pytest.raises(BuildError, match="Missing source file for era 'nusantara'"):
        build(out, {"europe": sources["europe"], "nusantara": (missing,)})

    assert out.read_bytes() == original_bytes

    # If real data/curated/nusantara.json is missing, CLI must exit 1 with a clear message
    if not (REPO_ROOT / "data" / "curated" / "nusantara.json").is_file():
        cli_out = tmp_path / "cli_history.rl"
        res = subprocess.run(
            [sys.executable, "-m", "hag.build", str(cli_out)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        assert res.returncode == 1
        assert "nusantara" in res.stderr.lower()
        assert not cli_out.exists()


def test_real_history_rl_europe_and_nusantara_boundaries():
    if not DEFAULT_OUTPUT.is_file():
        pytest.skip("data/history.rl not yet built (waiting for T-03 nusantara.json)")

    db = open_db(DEFAULT_OUTPUT, read_only=True)
    try:
        # Europe G1 boundary: 1910-05-05 -> Edward VII, 1910-05-06 -> George V
        uk_05 = [
            r["ruler"]
            for r in db.execute(RULER_AT_DATE, {"era": "europe", "d": "1910-05-05"})
            if r["cid"] == "Q174193"
        ]
        uk_06 = [
            r["ruler"]
            for r in db.execute(RULER_AT_DATE, {"era": "europe", "d": "1910-05-06"})
            if r["cid"] == "Q174193"
        ]
        assert any("Edward VII" in name for name in uk_05), uk_05
        assert any("George V" in name for name in uk_06), uk_06

        # Nusantara G1 boundary: 1755-02-12 -> PB III/Mataram; 1755-02-13 -> PB III/Surakarta + HB I/Yogyakarta
        nus_12 = [
            (r["ruler"], r["country"])
            for r in db.execute(RULER_AT_DATE, {"era": "nusantara", "d": "1755-02-12"})
        ]
        nus_13 = [
            (r["ruler"], r["country"])
            for r in db.execute(RULER_AT_DATE, {"era": "nusantara", "d": "1755-02-13"})
        ]
        assert any("Pakubuwono III" in p and "Mataram" in c for p, c in nus_12), nus_12
        assert any("Pakubuwono III" in p and "Surakarta" in c for p, c in nus_13), nus_13
        assert any("Hamengkubuwono I" in p and "Yogyakarta" in c for p, c in nus_13), nus_13
    finally:
        db.close()
