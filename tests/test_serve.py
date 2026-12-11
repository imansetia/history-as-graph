"""Integration and security tests for hag.serve HTTP API and static assets (T-07)."""
from __future__ import annotations

import http.client
import json
from pathlib import Path
import threading
import urllib.error
import urllib.request

import pytest

from hag.serve import DEFAULT_DB_PATH, STATIC_DIR, create_server

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def server_url():
    assert DEFAULT_DB_PATH.is_file(), "data/history.rl must exist before running serve tests"
    server = create_server(host="127.0.0.1", port=0, db_path=DEFAULT_DB_PATH, static_dir=STATIC_DIR)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://{host}:{port}", host, port
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


def _get_json(url: str) -> tuple[int, dict | list]:
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8")
        return exc.code, json.loads(body)


def test_api_eras(server_url):
    base_url, _, _ = server_url
    status, data = _get_json(f"{base_url}/api/eras")
    assert status == 200
    assert isinstance(data, list) and len(data) == 2

    by_id = {item["id"]: item for item in data}
    assert set(by_id) == {"europe", "nusantara"}

    eu = by_id["europe"]
    assert eu["min"] == "1815-01-01"
    assert eu["max"] == "1918-12-31"
    assert eu["default_date"] == "1914-06-28"
    assert [kd["date"] for kd in eu["key_dates"]] == [
        "1815-06-18",
        "1871-01-18",
        "1910-05-05",
        "1910-05-06",
        "1914-06-27",
        "1914-06-28",
    ]

    for era in data:
        assert isinstance(era.get("label_en"), str) and era["label_en"].strip()
        assert isinstance(era.get("label_id"), str) and era["label_id"].strip()
        for kd in era["key_dates"]:
            assert isinstance(kd.get("label_en"), str) and kd["label_en"].strip()
            assert isinstance(kd.get("label_id"), str) and kd["label_id"].strip()

    nus = by_id["nusantara"]
    assert nus["min"] == "1740-01-01"
    assert nus["max"] == "1800-12-31"
    assert nus["default_date"] == "1755-02-13"
    assert [kd["date"] for kd in nus["key_dates"]] == [
        "1749-12-17",
        "1755-02-12",
        "1755-02-13",
        "1757-03-17",
    ]


def test_api_graph_europe_uk_succession_boundary(server_url):
    base_url, _, _ = server_url

    status5, g5 = _get_json(f"{base_url}/api/graph?era=europe&date=1910-05-05")
    assert status5 == 200
    nodes5 = {n["id"]: n["name"] for n in g5["nodes"]}
    ruled5 = {nodes5[e["source"]] for e in g5["edges"] if e["type"] == "RULED"}
    assert "Edward VII" in ruled5
    assert "George V" not in ruled5

    status6, g6 = _get_json(f"{base_url}/api/graph?era=europe&date=1910-05-06")
    assert status6 == 200
    nodes6 = {n["id"]: n["name"] for n in g6["nodes"]}
    ruled6 = {nodes6[e["source"]] for e in g6["edges"] if e["type"] == "RULED"}
    assert "George V" in ruled6
    assert "Edward VII" not in ruled6


def test_api_graph_nusantara_giyanti_boundary_and_ancestors(server_url):
    base_url, _, _ = server_url

    status_after, g_after = _get_json(f"{base_url}/api/graph?era=nusantara&date=1755-02-13")
    assert status_after == 200
    node_ids_after = {n["id"] for n in g_after["nodes"]}
    node_names_after = {n["name"] for n in g_after["nodes"]}
    assert {"Q2122499", "Q2114397", "Q2099707", "Q1135417", "Q1903767", "Q748484"} <= node_ids_after
    assert "Kasunanan Surakarta" in node_names_after
    assert "Kesultanan Yogyakarta" in node_names_after
    assert "Pakubuwono III" in node_names_after
    assert "Hamengkubuwono I" in node_names_after
    assert "Pakubuwono II" in node_names_after
    assert "Amangkurat IV" in node_names_after

    child_pairs = {(e["source"], e["target"]) for e in g_after["edges"] if e["type"] == "CHILD_OF"}
    assert ("Q2099707", "Q1903767") in child_pairs  # PB III -> PB II
    assert ("Q1903767", "Q748484") in child_pairs   # PB II -> Amangkurat IV
    assert ("Q1135417", "Q748484") in child_pairs   # HB I -> Amangkurat IV

    status_before, g_before = _get_json(f"{base_url}/api/graph?era=nusantara&date=1755-02-12")
    assert status_before == 200
    node_ids_before = {n["id"] for n in g_before["nodes"]}
    node_names_before = {n["name"] for n in g_before["nodes"]}
    assert "Q402145" in node_ids_before
    assert "Kesultanan Mataram" in node_names_before
    hb1_ruled_before = [
        e for e in g_before["edges"] if e["type"] == "RULED" and e["source"] == "Q1135417"
    ]
    assert hb1_ruled_before == []


def test_api_graph_europe_1914_allies_and_treaties(server_url):
    base_url, _, _ = server_url
    status, graph = _get_json(f"{base_url}/api/graph?era=europe&date=1914-06-28")
    assert status == 200

    allied_edges = [e for e in graph["edges"] if e["type"] == "ALLIED_WITH"]
    assert len(allied_edges) == 6

    treaties = {n["id"]: n["name"] for n in graph["nodes"] if n["label"] == "Treaty"}
    assert len(treaties) == 6
    assert "Q567712" not in treaties  # League of the Three Emperors expired before 1914
    assert all("Three Emperors" not in name for name in treaties.values())


def test_api_node_detail_hb1(server_url):
    base_url, _, _ = server_url
    status, node = _get_json(f"{base_url}/api/node?id=Q1135417")
    assert status == 200
    assert node["id"] == "Q1135417"
    assert node["label"] == "Person"
    assert node["born_note"]
    assert node["source"].startswith("https://")
    assert isinstance(node["aliases"], list) and len(node["aliases"]) >= 1
    assert isinstance(node["edges"], list) and len(node["edges"]) >= 4
    for edge in node["edges"]:
        assert edge["source"]
        assert edge["certainty"] in {"high", "medium", "low", "disputed"}


def test_api_gallery_list_and_g1_execution(server_url):
    base_url, _, _ = server_url

    status, gallery = _get_json(f"{base_url}/api/gallery")
    assert status == 200
    assert isinstance(gallery, list) and len(gallery) == 7
    assert [g["id"] for g in gallery] == ["g1", "g2", "g3", "g4", "g5", "g6", "g7"]
    for item in gallery:
        assert item["cypher"].strip()
        assert "file" not in item
        assert isinstance(item.get("title_en"), str) and item["title_en"].strip()
        assert isinstance(item.get("question_en"), str) and item["question_en"].strip()
        assert isinstance(item.get("expected_en"), str) and item["expected_en"].strip()

    status_g1, rows = _get_json(f"{base_url}/api/gallery/g1?era=europe&d=1914-06-28")
    assert status_g1 == 200
    assert isinstance(rows, list) and len(rows) == 6


def test_api_error_codes_and_static_security(server_url):
    base_url, host, port = server_url

    # Invalid parameters -> 400
    for bad_path in [
        "/api/graph?era=unknown&date=1914-06-28",
        "/api/graph?era=europe&date=not-a-date",
        "/api/graph?era=europe",
        "/api/node?id=invalid-id!",
        "/api/node",
        "/api/gallery/g1?era=europe&d=1914-99-99",
        "/api/gallery/g1?extra=1",
    ]:
        status, err = _get_json(f"{base_url}{bad_path}")
        assert status == 400, f"Expected 400 for {bad_path}, got {status}: {err}"
        assert "error" in err

    # Unknown gallery id / missing node / unknown API -> 404
    for missing_path in [
        "/api/gallery/g99",
        "/api/node?id=Q999999999999",
        "/api/does-not-exist",
    ]:
        status, err = _get_json(f"{base_url}{missing_path}")
        assert status == 404, f"Expected 404 for {missing_path}, got {status}: {err}"
        assert "error" in err

    # Path traversal attempts via raw HTTP connection -> 404
    for traversal_path in [
        "/../AGENTS.md",
        "/%2e%2e/AGENTS.md",
        "/vendor/../../AGENTS.md",
        "/..\\AGENTS.md",
        "/nonexistent.js",
    ]:
        conn = http.client.HTTPConnection(host, port, timeout=10)
        try:
            conn.request("GET", traversal_path)
            resp = conn.getresponse()
            body = resp.read().decode("utf-8")
            assert resp.status == 404, f"Expected 404 for {traversal_path}, got {resp.status}"
            assert "error" in json.loads(body)
        finally:
            conn.close()

    # Root serves index.html with UTF-8 HTML Content-Type
    with urllib.request.urlopen(f"{base_url}/", timeout=10) as resp:
        assert resp.status == 200
        assert "text/html" in resp.headers.get("Content-Type", "")
        assert "utf-8" in resp.headers.get("Content-Type", "").lower()
        html = resp.read().decode("utf-8")
        assert "History as Graph" in html
        assert "/vendor/cytoscape.min.js" in html

    # Vendored Cytoscape script served cleanly
    with urllib.request.urlopen(f"{base_url}/vendor/cytoscape.min.js", timeout=10) as resp:
        assert resp.status == 200
        assert "javascript" in resp.headers.get("Content-Type", "")
        assert len(resp.read()) > 100_000


def test_frontend_has_no_hardcoded_historical_data_or_external_urls():
    forbidden_tokens = [
        "Q2677",
        "Q1135417",
        "Q269412",
        "Wilhelm",
        "Giyanti",
        "Salatiga",
        "Hamengkubuwono",
        "Pakubuwono",
        "Sarajevo",
    ]
    js_files = sorted(STATIC_DIR.glob("*.js"))
    assert js_files, "Expected static/*.js files"
    for js_file in js_files:
        text = js_file.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in text, f"Forbidden historical token {token!r} found in {js_file.name}"

    for asset in [STATIC_DIR / "index.html", STATIC_DIR / "style.css"]:
        content = asset.read_text(encoding="utf-8")
        assert "http://" not in content and "https://" not in content, (
            f"External URL found in {asset.name} (runtime must not use CDN/external fonts)"
        )
