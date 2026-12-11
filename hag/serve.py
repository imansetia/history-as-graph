"""Local single-threaded HTTP server for History as Graph (R-20..R-24)."""
from __future__ import annotations

import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import mimetypes
from pathlib import Path
import sys
import traceback
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

from hag.db import open_db
from hag.queries import _jsonify, _validate_param, load_gallery, run_query

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = REPO_ROOT / "data" / "history.rl"
STATIC_DIR = REPO_ROOT / "static"
GRAPH_AT_PATH = REPO_ROOT / "queries" / "graph-at.cypher"

# Konfigurasi UI per era (bukan data sejarah; data graf berasal dari data/history.rl)
ERAS_CONFIG: list[dict[str, Any]] = [
    {
        "id": "europe",
        "label": "Eropa (1815–1918)",
        "label_id": "Eropa (1815–1918)",
        "label_en": "Europe (1815–1918)",
        "min": "1815-01-01",
        "max": "1918-12-31",
        "default_date": "1914-06-28",
        "key_dates": [
            {
                "date": "1815-06-18",
                "label": "Waterloo (1815)",
                "label_id": "Waterloo (1815)",
                "label_en": "Waterloo (1815)",
            },
            {
                "date": "1871-01-18",
                "label": "Kekaisaran Jerman (1871)",
                "label_id": "Kekaisaran Jerman (1871)",
                "label_en": "German Empire (1871)",
            },
            {
                "date": "1910-05-05",
                "label": "Sehari sebelum Edward VII wafat",
                "label_id": "Sehari sebelum Edward VII wafat",
                "label_en": "Day before Edward VII's death",
            },
            {
                "date": "1910-05-06",
                "label": "George V naik takhta",
                "label_id": "George V naik takhta",
                "label_en": "George V ascends throne",
            },
            {
                "date": "1914-06-27",
                "label": "Sehari sebelum Sarajevo",
                "label_id": "Sehari sebelum Sarajevo",
                "label_en": "Day before Sarajevo",
            },
            {
                "date": "1914-06-28",
                "label": "Sarajevo (28 Jun 1914)",
                "label_id": "Sarajevo (28 Jun 1914)",
                "label_en": "Sarajevo (28 Jun 1914)",
            },
        ],
    },
    {
        "id": "nusantara",
        "label": "Nusantara (1740–1800)",
        "label_id": "Nusantara (1740–1800)",
        "label_en": "Nusantara (1740–1800)",
        "min": "1740-01-01",
        "max": "1800-12-31",
        "default_date": "1755-02-13",
        "key_dates": [
            {
                "date": "1749-12-17",
                "label": "PB III naik takhta (1749)",
                "label_id": "PB III naik takhta (1749)",
                "label_en": "PB III ascends throne (1749)",
            },
            {
                "date": "1755-02-12",
                "label": "Sehari sebelum Giyanti",
                "label_id": "Sehari sebelum Giyanti",
                "label_en": "Day before Giyanti",
            },
            {
                "date": "1755-02-13",
                "label": "Perjanjian Giyanti",
                "label_id": "Perjanjian Giyanti",
                "label_en": "Treaty of Giyanti",
            },
            {
                "date": "1757-03-17",
                "label": "Perjanjian Salatiga",
                "label_id": "Perjanjian Salatiga",
                "label_en": "Treaty of Salatiga",
            },
        ],
    },
]

_NODE_QUERY = (
    "MATCH (n {id: $id}) "
    "RETURN labels(n)[0] AS label, properties(n) AS props"
)

_NODE_EDGES_QUERY = (
    "MATCH (n {id: $id})-[r]->(o) "
    "RETURN 'out' AS direction, type(r) AS type, "
    "       o.id AS other_id, labels(o)[0] AS other_label, o.name AS other_name, "
    "       properties(r) AS props "
    "UNION ALL "
    "MATCH (o)-[r]->(n {id: $id}) "
    "RETURN 'in' AS direction, type(r) AS type, "
    "       o.id AS other_id, labels(o)[0] AS other_label, o.name AS other_name, "
    "       properties(r) AS props"
)

_TEXT_CONTENT_TYPES: dict[str, str] = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".md": "text/markdown; charset=utf-8",
}


class NotFoundError(Exception):
    """Raised when a requested resource or entity does not exist."""


def _parse_single_params(query_string: str) -> dict[str, str]:
    raw = parse_qs(query_string, keep_blank_values=True)
    params: dict[str, str] = {}
    for key, values in raw.items():
        if len(values) != 1:
            raise ValueError(f"Duplicate query parameter: {key!r}")
        params[key] = values[0]
    return params


def _load_graph_at_cypher() -> str:
    return GRAPH_AT_PATH.read_text(encoding="utf-8")


def _query_graph_at(db_path: Path, era: str, date_str: str) -> dict[str, Any]:
    validated_era = _validate_param("era", "era", era)
    validated_date = _validate_param("date", "date", date_str)
    cypher = _load_graph_at_cypher()

    db = open_db(db_path, read_only=True)
    try:
        rows = [
            _jsonify(row.to_dict())
            for row in db.execute(cypher, {"era": validated_era, "d": validated_date})
        ]
    finally:
        db.close()

    nodes_by_id: dict[str, dict[str, Any]] = {}
    edges_by_id: dict[str, dict[str, Any]] = {}

    for row in rows:
        src_id = row.get("src_id")
        if src_id is not None and src_id not in nodes_by_id:
            nodes_by_id[src_id] = {
                "id": src_id,
                "label": row["src_label"],
                "name": row["src_name"],
                "certainty": row["src_certainty"],
                "field_disputed": bool(row.get("src_field_disputed")),
            }

        dst_id = row.get("dst_id")
        if dst_id is not None and dst_id not in nodes_by_id:
            nodes_by_id[dst_id] = {
                "id": dst_id,
                "label": row["dst_label"],
                "name": row["dst_name"],
                "certainty": row["dst_certainty"],
                "field_disputed": bool(row.get("dst_field_disputed")),
            }

        rel_type = row.get("rel_type")
        if rel_type is not None and src_id is not None and dst_id is not None:
            rel_from = row.get("rel_from")
            rel_to = row.get("rel_to")
            edge_id = f"{rel_type}:{src_id}->{dst_id}:{rel_from or ''}:{rel_to or ''}"
            if edge_id not in edges_by_id:
                edges_by_id[edge_id] = {
                    "id": edge_id,
                    "type": rel_type,
                    "source": src_id,
                    "target": dst_id,
                    "from": rel_from,
                    "to": rel_to,
                    "certainty": row["rel_certainty"],
                    "field_disputed": bool(row.get("rel_field_disputed")),
                }

    nodes = [nodes_by_id[k] for k in sorted(nodes_by_id)]
    edges = [edges_by_id[k] for k in sorted(edges_by_id)]
    return {"nodes": nodes, "edges": edges}


def _query_node(db_path: Path, node_id: str) -> dict[str, Any]:
    validated_id = _validate_param("id", "qid", node_id)

    db = open_db(db_path, read_only=True)
    try:
        node_rows = [
            _jsonify(row.to_dict())
            for row in db.execute(_NODE_QUERY, {"id": validated_id})
        ]
        if not node_rows:
            raise NotFoundError(f"Node not found: {validated_id}")

        edge_rows = [
            _jsonify(row.to_dict())
            for row in db.execute(_NODE_EDGES_QUERY, {"id": validated_id})
        ]
    finally:
        db.close()

    node_row = node_rows[0]
    result: dict[str, Any] = {"label": node_row["label"]}
    result.update(node_row["props"])

    edges: list[dict[str, Any]] = []
    for erow in edge_rows:
        edge_obj: dict[str, Any] = {
            "direction": erow["direction"],
            "type": erow["type"],
            "other": {
                "id": erow["other_id"],
                "label": erow["other_label"],
                "name": erow["other_name"],
            },
        }
        edge_obj.update(erow["props"])
        edges.append(edge_obj)

    edges.sort(
        key=lambda e: (
            e["direction"],
            e["type"],
            e.get("from") or e.get("date") or "",
            e["other"]["id"],
        )
    )
    result["edges"] = edges
    return result


def _gallery_listing() -> list[dict[str, Any]]:
    return [
        {
            "id": entry["id"],
            "era": entry["era"],
            "title": entry["title"],
            "title_en": entry["title_en"],
            "question": entry["question"],
            "question_en": entry["question_en"],
            "params": entry["params"],
            "expected": entry["expected"],
            "expected_en": entry["expected_en"],
            "cypher": entry["cypher"],
        }
        for entry in load_gallery()
    ]


def _query_gallery(db_path: Path, gid: str, params: dict[str, str]) -> list[dict[str, Any]]:
    known_ids = {entry["id"].lower() for entry in load_gallery()}
    if not gid or gid.lower() not in known_ids:
        raise NotFoundError(f"Unknown gallery query id: {gid}")

    db = open_db(db_path, read_only=True)
    try:
        return run_query(db, gid, params)
    finally:
        db.close()


def _resolve_static_file(static_root: Path, raw_path: str) -> Path | None:
    if "\x00" in raw_path or "\\" in raw_path:
        return None
    if ".." in raw_path.split("/"):
        return None

    decoded = unquote(raw_path)
    if "\x00" in decoded or "\\" in decoded:
        return None
    if not decoded.startswith("/"):
        return None

    rel = "index.html" if decoded == "/" else decoded.lstrip("/")
    if not rel or rel.startswith("/"):
        return None
    parts = rel.split("/")
    if any(part in ("", ".", "..") or ":" in part for part in parts):
        return None

    root_resolved = static_root.resolve()
    candidate = (root_resolved / Path(*parts)).resolve()
    try:
        candidate.relative_to(root_resolved)
    except ValueError:
        return None
    if not candidate.is_file():
        return None
    return candidate


def _content_type_for(file_path: Path) -> str:
    suffix = file_path.suffix.lower()
    if suffix in _TEXT_CONTENT_TYPES:
        return _TEXT_CONTENT_TYPES[suffix]
    if file_path.name == "LICENSE":
        return "text/plain; charset=utf-8"
    guessed, _ = mimetypes.guess_type(str(file_path))
    if guessed is None:
        return "application/octet-stream"
    if guessed.startswith("text/"):
        return f"{guessed}; charset=utf-8"
    return guessed


class HagHTTPServer(HTTPServer):
    allow_reuse_address = True

    def __init__(
        self,
        server_address: tuple[str, int],
        db_path: Path = DEFAULT_DB_PATH,
        static_dir: Path = STATIC_DIR,
    ) -> None:
        self.db_path = Path(db_path)
        self.static_dir = Path(static_dir)
        super().__init__(server_address, HagRequestHandler)


class HagRequestHandler(BaseHTTPRequestHandler):
    server: HagHTTPServer  # type: ignore[assignment]

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_path: Path) -> None:
        body = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", _content_type_for(file_path))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        try:
            parsed = urlsplit(self.path)
            raw_path = parsed.path

            if raw_path == "/api/eras":
                self._send_json(HTTPStatus.OK, ERAS_CONFIG)
                return

            if raw_path == "/api/graph":
                params = _parse_single_params(parsed.query)
                unknown = sorted(set(params) - {"era", "date"})
                if unknown:
                    raise ValueError(f"Unknown parameter(s): {', '.join(unknown)}")
                if "era" not in params or "date" not in params:
                    raise ValueError("Parameters 'era' and 'date' are required")
                payload = _query_graph_at(self.server.db_path, params["era"], params["date"])
                self._send_json(HTTPStatus.OK, payload)
                return

            if raw_path == "/api/node":
                params = _parse_single_params(parsed.query)
                unknown = sorted(set(params) - {"id"})
                if unknown:
                    raise ValueError(f"Unknown parameter(s): {', '.join(unknown)}")
                if "id" not in params:
                    raise ValueError("Parameter 'id' is required")
                payload = _query_node(self.server.db_path, params["id"])
                self._send_json(HTTPStatus.OK, payload)
                return

            if raw_path == "/api/gallery":
                self._send_json(HTTPStatus.OK, _gallery_listing())
                return

            if raw_path.startswith("/api/gallery/"):
                gid = unquote(raw_path[len("/api/gallery/"):])
                if "/" in gid or not gid:
                    raise NotFoundError("Not found")
                params = _parse_single_params(parsed.query)
                payload = _query_gallery(self.server.db_path, gid, params)
                self._send_json(HTTPStatus.OK, payload)
                return

            if raw_path.startswith("/api/") or raw_path == "/api":
                raise NotFoundError("Not found")

            file_path = _resolve_static_file(self.server.static_dir, raw_path)
            if file_path is None:
                raise NotFoundError("Not found")
            self._send_file(file_path)

        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except NotFoundError as exc:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
        except Exception:
            traceback.print_exc(file=sys.stderr)
            self._send_json(
                HTTPStatus.INTERNAL_SERVER_ERROR,
                {"error": "Internal server error"},
            )


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    db_path: Path = DEFAULT_DB_PATH,
    static_dir: Path = STATIC_DIR,
) -> HagHTTPServer:
    return HagHTTPServer((host, port), db_path=db_path, static_dir=static_dir)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m hag.serve",
        description="Run local History as Graph HTTP server (read-only Relate store).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to listen on (default: 8000)",
    )
    args = parser.parse_args(argv)

    if not DEFAULT_DB_PATH.is_file():
        print(
            f"Error: database store not found at {DEFAULT_DB_PATH}. "
            "Run 'python -m hag.build' first.",
            file=sys.stderr,
        )
        return 1

    server = create_server(host="127.0.0.1", port=args.port)
    print(f"History as Graph listening on http://127.0.0.1:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.", flush=True)
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
