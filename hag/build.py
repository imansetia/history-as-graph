"""Deterministic JSON -> data/history.rl builder for History as Graph (R-01, R-07).

Usage: python -m hag.build [output_path]
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
import json
import os
from pathlib import Path
import sys
from typing import Any

from hag.db import open_db
from hag.validate import EDGE_ENDPOINTS, NODE_LABELS, validate

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = REPO_ROOT / "data" / "history.rl"

ERA_SOURCES: dict[str, tuple[Path, ...]] = {
    "europe": (
        REPO_ROOT / "data" / "frozen" / "europe.json",
        REPO_ROOT / "data" / "curated" / "europe_curated.json",
    ),
    "nusantara": (
        REPO_ROOT / "data" / "curated" / "nusantara.json",
    ),
}

DATE_FIELDS: frozenset[str] = frozenset({"from", "to", "born", "died", "signed", "date"})
NODE_SKIP_KEYS: frozenset[str] = frozenset({"label"})
EDGE_SKIP_KEYS: frozenset[str] = frozenset({"type", "src", "dst"})
TEMP_SUFFIXES: tuple[str, ...] = ("", ".lock", "-wal", "-shm", "-journal")


class BuildError(RuntimeError):
    """Raised when build input is missing, invalid, or graph insertion fails."""


def _temp_store_path(output_path: Path) -> Path:
    """Temporary store path MUST end in .rl so Relate creates a single-file bundle, not a directory."""
    return output_path.with_name(f"{output_path.stem}.tmp.rl")


def _cleanup_temp_files(tmp_path: Path) -> None:
    for suffix in TEMP_SUFFIXES:
        candidate = tmp_path.with_name(tmp_path.name + suffix)
        if candidate.is_file():
            candidate.unlink()
        elif candidate.is_dir():
            import shutil
            shutil.rmtree(candidate)


def _split_props(
    item: dict[str, Any],
    skip_keys: frozenset[str],
    era: str,
) -> tuple[dict[str, Any], dict[str, str]]:
    """Separate regular properties (skipping None) from ISO date properties."""
    props: dict[str, Any] = {"era": era}
    date_props: dict[str, str] = {}
    for key, val in item.items():
        if key in skip_keys or val is None:
            continue
        if key in DATE_FIELDS:
            date_props[key] = val
        else:
            props[key] = val
    return props, date_props


def _build_date_set_clause(var: str, date_props: dict[str, str]) -> tuple[str, dict[str, Any]]:
    if not date_props:
        return "", {}
    assignments: list[str] = []
    params: dict[str, Any] = {}
    for key in sorted(date_props):
        if key not in DATE_FIELDS:
            raise BuildError(f"Unexpected date field: {key!r}")
        param_name = f"d_{key}"
        assignments.append(f"{var}.{key} = date(${param_name})")
        params[param_name] = date_props[key]
    return " SET " + ", ".join(assignments), params


def _load_and_validate_eras(
    era_sources: Mapping[str, Sequence[Path]],
) -> list[tuple[str, list[dict[str, Any]], list[dict[str, Any]], dict[str, str]]]:
    if not era_sources:
        raise BuildError("No era sources configured")

    prepared: list[tuple[str, list[dict[str, Any]], list[dict[str, Any]], dict[str, str]]] = []
    all_errors: list[str] = []

    for era, raw_paths in era_sources.items():
        paths = [Path(p) for p in raw_paths]
        if not paths:
            raise BuildError(f"No source files configured for era '{era}'")

        docs: list[Any] = []
        names: list[str] = []
        for path in paths:
            if not path.is_file():
                raise BuildError(f"Missing source file for era '{era}': {path}")
            try:
                docs.append(json.loads(path.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError) as exc:
                raise BuildError(f"Failed to read JSON for era '{era}' ({path}): {exc}") from exc
            names.append(path.name)

        errors = validate(*docs, names=names)
        for doc_name, doc in zip(names, docs):
            if isinstance(doc, dict) and doc.get("era") != era:
                errors.append(
                    f"{doc_name}: expected era {era!r}, got {doc.get('era')!r}"
                )
        if errors:
            all_errors.extend(errors)
            continue

        nodes: list[dict[str, Any]] = []
        edges: list[dict[str, Any]] = []
        for doc in docs:
            nodes.extend(doc["nodes"])
            edges.extend(doc["edges"])

        nodes.sort(key=lambda n: (n["label"], n["id"]))
        edges.sort(
            key=lambda e: (
                e["type"],
                e["src"],
                e["dst"],
                e.get("from") or e.get("date") or "",
                e.get("position") or "",
            )
        )
        node_labels = {n["id"]: n["label"] for n in nodes}
        prepared.append((era, nodes, edges, node_labels))

    if all_errors:
        raise BuildError("\n".join(all_errors))

    return prepared


def build(
    output_path: Path = DEFAULT_OUTPUT,
    era_sources: Mapping[str, Sequence[Path]] = ERA_SOURCES,
) -> dict[str, Any]:
    """Validate all era JSON files and deterministically build a single .rl store."""
    output_path = Path(output_path)
    prepared_eras = _load_and_validate_eras(era_sources)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = _temp_store_path(output_path)
    _cleanup_temp_files(tmp_path)

    era_summaries: dict[str, dict[str, dict[str, int]]] = {}
    db = open_db(tmp_path)
    try:
        # Enforce unique id per label (verified supported in relate-db 1.6.0, Q-06)
        for label in sorted(NODE_LABELS):
            db.execute(
                f"CREATE CONSTRAINT {label.lower()}_id_unique IF NOT EXISTS "
                f"FOR (n:{label}) REQUIRE n.id IS UNIQUE"
            )

        for era, nodes, edges, node_labels in prepared_eras:
            node_counts: Counter[str] = Counter()
            edge_counts: Counter[str] = Counter()

            db.autocommit = False
            for node in nodes:
                label = node["label"]
                if label not in NODE_LABELS:
                    raise BuildError(f"Unsupported node label {label!r} in era '{era}'")
                props, date_props = _split_props(node, NODE_SKIP_KEYS, era)
                set_clause, date_params = _build_date_set_clause("n", date_props)
                params: dict[str, Any] = {"props": props, **date_params}
                db.execute(f"CREATE (n:{label} $props){set_clause}", params)
                node_counts[label] += 1

            for edge in edges:
                edge_type = edge["type"]
                if edge_type not in EDGE_ENDPOINTS:
                    raise BuildError(f"Unsupported edge type {edge_type!r} in era '{era}'")
                src_id = edge["src"]
                dst_id = edge["dst"]
                src_label = node_labels.get(src_id)
                dst_label = node_labels.get(dst_id)
                if src_label not in NODE_LABELS or dst_label not in NODE_LABELS:
                    raise BuildError(
                        f"Missing endpoint for {edge_type} {src_id}->{dst_id} in era '{era}'"
                    )
                props, date_props = _split_props(edge, EDGE_SKIP_KEYS, era)
                set_clause, date_params = _build_date_set_clause("r", date_props)
                params = {"src": src_id, "dst": dst_id, "props": props, **date_params}
                rows = list(
                    db.execute(
                        f"MATCH (a:{src_label} {{id: $src}}), (b:{dst_label} {{id: $dst}}) "
                        f"CREATE (a)-[r:{edge_type} $props]->(b){set_clause} "
                        f"RETURN count(r) AS created",
                        params,
                    )
                )
                if not rows or rows[0]["created"] != 1:
                    raise BuildError(
                        f"Failed to match endpoints for {edge_type} {src_id}->{dst_id} in era '{era}'"
                    )
                edge_counts[edge_type] += 1

            db.commit()
            era_summaries[era] = {
                "nodes": dict(sorted(node_counts.items())),
                "edges": dict(sorted(edge_counts.items())),
            }

        db.close()
        db = None
        os.replace(tmp_path, output_path)
        _cleanup_temp_files(tmp_path)
    except Exception:
        if db is not None:
            try:
                db.close()
            except Exception:
                pass
        _cleanup_temp_files(tmp_path)
        raise

    return {
        "output": str(output_path),
        "size_bytes": output_path.stat().st_size,
        "eras": era_summaries,
    }


def format_summary(summary: dict[str, Any]) -> str:
    lines: list[str] = [f"Built {summary['output']} ({summary['size_bytes']} bytes / {summary['size_bytes'] / 1024:.1f} KB)"]
    for era, counts in summary["eras"].items():
        total_n = sum(counts["nodes"].values())
        total_e = sum(counts["edges"].values())
        nodes_str = ", ".join(f"{k}:{v}" for k, v in counts["nodes"].items())
        edges_str = ", ".join(f"{k}:{v}" for k, v in counts["edges"].items())
        lines.append(f"  [{era}] nodes={total_n} ({nodes_str}) | edges={total_e} ({edges_str})")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) > 1:
        print("Usage: python -m hag.build [output_path]", file=sys.stderr)
        return 1
    out = Path(args[0]) if args else DEFAULT_OUTPUT
    try:
        summary = build(out)
    except BuildError as exc:
        print(f"Build failed:\n{exc}", file=sys.stderr)
        return 1
    print(format_summary(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
