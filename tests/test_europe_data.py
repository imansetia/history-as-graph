"""Tests verifying frozen & curated Europe datasets (T-05, R-04, D-05, D-06)."""
from datetime import date
import json
from pathlib import Path
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
FROZEN_PATH = REPO_ROOT / "data" / "frozen" / "europe.json"
CURATED_PATH = REPO_ROOT / "data" / "curated" / "europe_curated.json"
SPARQL_DIR = REPO_ROOT / "hag" / "sparql"


def _load_both() -> tuple[dict, dict, dict[str, dict], list[dict]]:
    frozen = json.loads(FROZEN_PATH.read_text(encoding="utf-8"))
    curated = json.loads(CURATED_PATH.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in frozen["nodes"] + curated["nodes"]}
    edges = frozen["edges"] + curated["edges"]
    return frozen, curated, nodes, edges


def _is_active(item: dict, on_date: str) -> bool:
    d = date.fromisoformat(on_date)
    start = date.fromisoformat(item["from"])
    end = date.fromisoformat(item["to"]) if item.get("to") is not None else None
    return start <= d and (end is None or d < end)


def test_cli_validate_europe_frozen_and_curated():
    res = subprocess.run(
        [sys.executable, "-m", "hag.validate", str(FROZEN_PATH), str(CURATED_PATH)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr


def test_meta_and_sparql_files_recorded():
    frozen, curated, _, _ = _load_both()
    meta = frozen["meta"]
    assert meta["endpoint"]
    assert meta["fetched_at"]
    assert meta["queries"]
    for rq in meta["queries"]:
        assert (SPARQL_DIR / rq).is_file(), f"missing recorded query file: {rq}"
    # Curated file must not duplicate any node id from frozen file
    frozen_ids = {n["id"] for n in frozen["nodes"]}
    curated_ids = {n["id"] for n in curated["nodes"]}
    assert frozen_ids.isdisjoint(curated_ids)


def test_cousins_family_paths_via_victoria_and_christian_ix():
    _, _, nodes, edges = _load_both()
    child_of = {(e["src"], e["dst"]) for e in edges if e["type"] == "CHILD_OF"}

    # George V (Q269412) -> Edward VII (Q20875) -> Victoria (Q9439)
    # <- Victoria, Princess Royal (Q116728) <- Wilhelm II (Q2677)
    assert ("Q269412", "Q20875") in child_of
    assert ("Q20875", "Q9439") in child_of
    assert ("Q116728", "Q9439") in child_of
    assert ("Q2677", "Q116728") in child_of

    # George V (Q269412) -> Alexandra of Denmark (Q152260) -> Christian IX (Q151305)
    # <- Maria Feodorovna / Dagmar (Q153601) <- Nicholas II (Q40787)
    assert ("Q269412", "Q152260") in child_of
    assert ("Q152260", "Q151305") in child_of
    assert ("Q153601", "Q151305") in child_of
    assert ("Q40787", "Q153601") in child_of

    # Sanity check names of key nodes
    assert "George V" in nodes["Q269412"]["name"]
    assert "Wilhelm II" in nodes["Q2677"]["name"]
    assert "Nicholas II" in nodes["Q40787"]["name"]
    assert "Victoria" in nodes["Q9439"]["name"]
    assert "Christian IX" in nodes["Q151305"]["name"]


def test_wilhelm_ii_ruled_german_empire():
    _, _, _, edges = _load_both()
    matches = [
        e
        for e in edges
        if e["type"] == "RULED" and e["src"] == "Q2677" and e["dst"] == "Q43287"
    ]
    assert len(matches) == 1
    e = matches[0]
    assert e["from"] == "1888-06-15"
    assert e["to"] == "1918-11-28"
    assert e["position"] == "Q501503"


def test_franz_ferdinand_heir_to_half_open_interval():
    _, _, _, edges = _load_both()
    heirs = [
        e
        for e in edges
        if e["type"] == "HEIR_TO" and e["src"] == "Q43063" and e["dst"] == "Q28513"
    ]
    assert len(heirs) == 1
    edge = heirs[0]
    assert _is_active(edge, "1914-06-27") is True
    assert _is_active(edge, "1914-06-28") is False


def test_allied_with_and_treaties_active_on_1914_06_28():
    _, _, nodes, edges = _load_both()
    active_allies = [
        e for e in edges if e["type"] == "ALLIED_WITH" and _is_active(e, "1914-06-28")
    ]
    active_treaty_ids = {e.get("treaty_id") for e in active_allies}
    # 1879 Dual Alliance, 1882 Triple Alliance, 1894 Franco-Russian,
    # 1904 Entente Cordiale, 1907 Anglo-Russian Convention
    expected_alliance_treaties = {"Q232388", "Q153867", "Q243799", "Q464399", "Q2996241"}
    assert expected_alliance_treaties <= active_treaty_ids

    # Pairs expected: DE-AH, DE-IT, AH-IT, FR-RU, UK-FR, UK-RU
    active_pairs = {frozenset((e["src"], e["dst"])) for e in active_allies}
    expected_pairs = {
        frozenset(("Q43287", "Q28513")),   # DE-AH (1879)
        frozenset(("Q43287", "Q172579")),  # DE-IT (1882)
        frozenset(("Q28513", "Q172579")),  # AH-IT (1882)
        frozenset(("Q70802", "Q34266")),   # FR-RU (1894)
        frozenset(("Q174193", "Q70802")),  # UK-FR (1904)
        frozenset(("Q174193", "Q34266")),  # UK-RU (1907)
    }
    assert expected_pairs <= active_pairs

    # Treaty of London 1839 active + to_note; Three Emperors' League NOT active on 1914-06-28
    assert _is_active(nodes["Q1160895"], "1914-06-28") is True
    assert nodes["Q1160895"].get("to_note") == "no end date in Wikidata"
    assert _is_active(nodes["Q567712"], "1914-06-28") is False


def test_g1_uk_monarch_boundary_1910_05_05_and_06():
    _, _, _, edges = _load_both()
    uk_ruled = [e for e in edges if e["type"] == "RULED" and e["dst"] == "Q174193"]
    on_05 = {e["src"] for e in uk_ruled if _is_active(e, "1910-05-05")}
    on_06 = {e["src"] for e in uk_ruled if _is_active(e, "1910-05-06")}
    assert on_05 == {"Q20875"}   # Edward VII
    assert on_06 == {"Q269412"}  # George V


def test_every_ruled_starts_on_or_after_country_from():
    _, _, nodes, edges = _load_both()
    ruled = [e for e in edges if e["type"] == "RULED"]
    assert ruled
    for e in ruled:
        country = nodes[e["dst"]]
        if country.get("from") is not None:
            assert date.fromisoformat(e["from"]) >= date.fromisoformat(country["from"]), (
                f"RULED {e['src']}->{e['dst']} starts {e['from']} before country start {country['from']}"
            )


def test_franz_joseph_split_and_no_anachronistic_ruled():
    _, _, _, edges = _load_both()
    ruled = [e for e in edges if e["type"] == "RULED"]

    fj = sorted(
        [e for e in ruled if e["src"] == "Q51056"],
        key=lambda e: e["from"],
    )
    assert len(fj) == 2
    assert fj[0]["dst"] == "Q131964"  # Austrian Empire
    assert fj[0]["from"] == "1848-12-02"
    assert fj[0]["to"] == "1867-03-01"
    assert "1916-11-21" in fj[0].get("to_note", "")

    assert fj[1]["dst"] == "Q28513"  # Austria-Hungary
    assert fj[1]["from"] == "1867-03-01"
    assert fj[1]["to"] == "1916-11-21"
    assert "1848-12-02" in fj[1].get("from_note", "")

    # Napoleon III rules French Second Republic (Q58326)
    nap = [e for e in ruled if e["src"] == "Q7721"]
    assert len(nap) == 1
    assert nap[0]["dst"] == "Q58326"
    assert nap[0]["from"] == "1848-12-20"
    assert nap[0]["to"] == "1852-12-02"

    # No RULED to Austria-Hungary before 1867-03-01 or French Third Republic before 1870-09-04
    for e in ruled:
        if e["dst"] == "Q28513":
            assert date.fromisoformat(e["from"]) >= date(1867, 3, 1)
        if e["dst"] == "Q70802":
            assert date.fromisoformat(e["from"]) >= date(1870, 9, 4)


def test_anachronistic_signed_edges_flagged_disputed():
    _, _, nodes, edges = _load_both()
    ruled_by_person: dict[str, list[dict]] = {}
    for e in edges:
        if e["type"] == "RULED":
            ruled_by_person.setdefault(e["src"], []).append(e)

    anachronistic_pairs: set[tuple[str, str]] = set()
    for e in edges:
        if e["type"] != "SIGNED":
            continue
        sig = e["src"]
        d = date.fromisoformat(e["date"])
        node = nodes[sig]
        is_anachronistic = False
        if node["label"] == "Country":
            c_from = node.get("from")
            c_to = node.get("to")
            if (c_from and d < date.fromisoformat(c_from)) or (c_to and d >= date.fromisoformat(c_to)):
                is_anachronistic = True
        elif node["label"] == "Person" and sig in ruled_by_person:
            if not any(_is_active(r, e["date"]) for r in ruled_by_person[sig]):
                is_anachronistic = True

        if is_anachronistic:
            anachronistic_pairs.add((sig, e["dst"]))
            assert e["certainty"] == "disputed", f"Expected disputed on anachronistic SIGNED {sig}->{e['dst']}"
            assert isinstance(e.get("note"), str) and e["note"].strip(), (
                f"Expected non-empty note on anachronistic SIGNED {sig}->{e['dst']}"
            )

    # Both required examples must be present and flagged
    assert ("Q58326", "Q1160895") in anachronistic_pairs  # French Second Republic -> Treaty of London 1839
    assert ("Q296076", "Q243799") in anachronistic_pairs  # Felix Faure -> Franco-Russian Alliance 1894


def test_split_ruled_tenure_counts_dropped_uncovered_portions():
    from hag.fetch_wikidata import _split_ruled_tenure

    countries = [
        {"id": "Q58326", "name": "French Second Republic", "from": "1848-02-24", "from_precision": "day", "to": "1852-12-02", "to_precision": "day"},
        {"id": "Q70802", "name": "French Third Republic", "from": "1870-09-04", "from_precision": "day", "to": "1940-07-10", "to_precision": "day"},
    ]
    # Completely outside any country -> 0 edges, 1 dropped
    segs, dropped = _split_ruled_tenure("Q1", "Q191954", "1830-01-01", "day", "1840-01-01", "day", countries)
    assert segs == []
    assert dropped == 1

    # Spans gap between Second and Third Republic -> 2 edges, 1 dropped gap
    segs, dropped = _split_ruled_tenure("Q2", "Q191954", "1850-01-01", "day", "1875-01-01", "day", countries)
    assert len(segs) == 2
    assert segs[0]["dst"] == "Q58326" and segs[0]["to"] == "1852-12-02"
    assert segs[1]["dst"] == "Q70802" and segs[1]["from"] == "1870-09-04"
    assert dropped == 1

