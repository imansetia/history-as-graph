"""Validator for shared History as Graph JSON data files (R-02, R-03, R-06)."""
from __future__ import annotations

from collections.abc import Sequence
from datetime import date
import json
from pathlib import Path
import re
import sys
from typing import Any

ERAS = frozenset({"europe", "nusantara"})
CERTAINTIES = frozenset({"high", "medium", "low", "disputed"})
PRECISIONS = frozenset({"day", "month", "year"})
NODE_LABELS = frozenset({"Person", "Country", "Dynasty", "Treaty"})
TREATY_KINDS = frozenset({"alliance", "entente", "guarantee", "league", "partition"})
COUNTRY_TYPES = frozenset({"state", "company-state"})
PARENT_ROLES = frozenset({"father", "mother"})

EDGE_ENDPOINTS: dict[str, tuple[frozenset[str], frozenset[str]]] = {
    "CHILD_OF": (frozenset({"Person"}), frozenset({"Person"})),
    "MARRIED": (frozenset({"Person"}), frozenset({"Person"})),
    "MEMBER_OF": (frozenset({"Person"}), frozenset({"Dynasty"})),
    "RULED": (frozenset({"Person"}), frozenset({"Country"})),
    "HEIR_TO": (frozenset({"Person"}), frozenset({"Country"})),
    "SIGNED": (frozenset({"Person", "Country"}), frozenset({"Treaty"})),
    "ALLIED_WITH": (frozenset({"Country"}), frozenset({"Country"})),
}
DATED_EDGE_TYPES = frozenset({"MARRIED", "RULED", "HEIR_TO", "ALLIED_WITH"})

ID_RE = re.compile(r"^(?:Q\d+|cur:[a-z0-9-]+)$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _non_empty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _in_set(value: Any, allowed: frozenset[str]) -> bool:
    return isinstance(value, str) and value in allowed


def _parse_iso_date(value: Any) -> date | None:
    if not isinstance(value, str) or not ISO_DATE_RE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _fmt_ctx(doc_name: str, local_ctx: str) -> str:
    return f"{doc_name} {local_ctx}" if doc_name else local_ctx


def _check_date_precision(
    item: dict[str, Any],
    field: str,
    parsed: date | None,
    ctx: str,
    errors: list[str],
) -> None:
    if parsed is None:
        return
    prec = item.get(f"{field}_precision")
    if prec == "year" and (parsed.month != 1 or parsed.day != 1):
        errors.append(
            f"{ctx}: '{field}' ({item[field]}) must be YYYY-01-01 when '{field}_precision' is 'year'"
        )
    elif prec == "month" and parsed.day != 1:
        errors.append(
            f"{ctx}: '{field}' ({item[field]}) must be YYYY-MM-01 when '{field}_precision' is 'month'"
        )


def _check_common(item: dict[str, Any], ctx: str, errors: list[str]) -> None:
    if not _non_empty_str(item.get("source")):
        errors.append(f"{ctx}: 'source' must be a non-empty string")

    if not _in_set(item.get("certainty"), CERTAINTIES):
        errors.append(f"{ctx}: 'certainty' must be one of {sorted(CERTAINTIES)}")

    for key, val in item.items():
        if key.endswith("_certainty") and len(key) > len("_certainty"):
            field = key[: -len("_certainty")]
            if not _in_set(val, CERTAINTIES):
                errors.append(f"{ctx}: '{key}' must be one of {sorted(CERTAINTIES)}")
            elif val == "disputed" and not _non_empty_str(item.get(f"{field}_note")):
                errors.append(f"{ctx}: '{field}_note' is required when '{key}' is 'disputed'")
        elif key.endswith("_precision") and len(key) > len("_precision"):
            if val is not None and not _in_set(val, PRECISIONS):
                errors.append(f"{ctx}: '{key}' must be one of {sorted(PRECISIONS)}")


def _validate_node(
    node: Any,
    idx: int,
    doc_name: str,
    node_labels: dict[str, str | None],
    node_origins: dict[str, str],
    errors: list[str],
) -> None:
    local_ctx = f"nodes[{idx}]"
    if not isinstance(node, dict):
        errors.append(f"{_fmt_ctx(doc_name, local_ctx)}: node must be an object")
        return

    node_id = node.get("id")
    if isinstance(node_id, str) and node_id:
        local_ctx = f"nodes[{idx}] ({node_id})"
    ctx = _fmt_ctx(doc_name, local_ctx)

    _check_common(node, ctx, errors)

    label = node.get("label")
    valid_label = _in_set(label, NODE_LABELS)
    if not valid_label:
        errors.append(f"{ctx}: 'label' must be one of {sorted(NODE_LABELS)}")

    if not isinstance(node_id, str) or not ID_RE.match(node_id):
        errors.append(f"{ctx}: 'id' must match ^Q\\d+$ or ^cur:[a-z0-9-]+$")
    else:
        if node_id in node_labels:
            prev = node_origins.get(node_id)
            detail = f" (already defined in {prev})" if prev and prev != doc_name else ""
            errors.append(f"{ctx}: duplicate node id '{node_id}'{detail}")
        else:
            node_labels[node_id] = label if valid_label else None
            node_origins[node_id] = doc_name

    if not _non_empty_str(node.get("name")):
        errors.append(f"{ctx}: 'name' must be a non-empty string")

    if "aliases" in node:
        aliases = node["aliases"]
        if not isinstance(aliases, list) or not all(isinstance(a, str) for a in aliases):
            errors.append(f"{ctx}: 'aliases' must be a list of strings")

    if label == "Person":
        born_date: date | None = None
        died_date: date | None = None
        if "born" in node and node["born"] is not None:
            born_date = _parse_iso_date(node["born"])
            if born_date is None:
                errors.append(f"{ctx}: 'born' must be a valid ISO date YYYY-MM-DD")
            _check_date_precision(node, "born", born_date, ctx, errors)
        if "died" in node and node["died"] is not None:
            died_date = _parse_iso_date(node["died"])
            if died_date is None:
                errors.append(f"{ctx}: 'died' must be a valid ISO date YYYY-MM-DD")
            _check_date_precision(node, "died", died_date, ctx, errors)
        if born_date is not None and died_date is not None and died_date < born_date:
            errors.append(f"{ctx}: Person 'died' ({node['died']}) must be on or after 'born' ({node['born']})")

    elif label == "Country":
        if "type" in node and not _in_set(node["type"], COUNTRY_TYPES):
            errors.append(f"{ctx}: Country 'type' must be one of {sorted(COUNTRY_TYPES)}")
        from_date: date | None = None
        to_date: date | None = None
        if "from" in node and node["from"] is not None:
            from_date = _parse_iso_date(node["from"])
            if from_date is None:
                errors.append(f"{ctx}: 'from' must be a valid ISO date YYYY-MM-DD")
            _check_date_precision(node, "from", from_date, ctx, errors)
        if "to" in node and node["to"] is not None:
            to_date = _parse_iso_date(node["to"])
            if to_date is None:
                errors.append(f"{ctx}: 'to' must be a valid ISO date YYYY-MM-DD")
            _check_date_precision(node, "to", to_date, ctx, errors)
        if from_date is not None and to_date is not None and to_date <= from_date:
            errors.append(f"{ctx}: Country 'to' ({node['to']}) must be strictly after 'from' ({node['from']})")

    elif label == "Treaty":
        signed_date = _parse_iso_date(node.get("signed"))
        if signed_date is None:
            errors.append(f"{ctx}: Treaty 'signed' must be a valid ISO date YYYY-MM-DD")
        if node.get("signed_precision") is None:
            errors.append(f"{ctx}: Treaty requires 'signed_precision'")
        _check_date_precision(node, "signed", signed_date, ctx, errors)

        from_date = _parse_iso_date(node.get("from"))
        if from_date is None:
            errors.append(f"{ctx}: Treaty 'from' must be a valid ISO date YYYY-MM-DD")
        _check_date_precision(node, "from", from_date, ctx, errors)

        to_date = None
        if "to" not in node:
            errors.append(f"{ctx}: Treaty requires key 'to' (may be null)")
        elif node["to"] is not None:
            to_date = _parse_iso_date(node["to"])
            if to_date is None:
                errors.append(f"{ctx}: Treaty 'to' must be null or a valid ISO date YYYY-MM-DD")
            _check_date_precision(node, "to", to_date, ctx, errors)
            if from_date is not None and to_date is not None and to_date <= from_date:
                errors.append(
                    f"{ctx}: Treaty 'to' ({node['to']}) must be strictly after 'from' ({node.get('from')})"
                )
        if not _in_set(node.get("kind"), TREATY_KINDS):
            errors.append(f"{ctx}: Treaty 'kind' must be one of {sorted(TREATY_KINDS)}")


def _validate_edge(
    edge: Any,
    idx: int,
    doc_name: str,
    node_labels: dict[str, str | None],
    errors: list[str],
) -> None:
    local_ctx = f"edges[{idx}]"
    if not isinstance(edge, dict):
        errors.append(f"{_fmt_ctx(doc_name, local_ctx)}: edge must be an object")
        return

    edge_type = edge.get("type")
    src = edge.get("src")
    dst = edge.get("dst")
    if isinstance(edge_type, str) and edge_type:
        local_ctx = f"edges[{idx}] ({edge_type} {src}->{dst})"
    ctx = _fmt_ctx(doc_name, local_ctx)

    _check_common(edge, ctx, errors)

    valid_type = _in_set(edge_type, frozenset(EDGE_ENDPOINTS))
    if not valid_type:
        errors.append(f"{ctx}: 'type' must be one of {sorted(EDGE_ENDPOINTS)}")

    src_exists = isinstance(src, str) and src in node_labels
    dst_exists = isinstance(dst, str) and dst in node_labels
    if not src_exists:
        errors.append(f"{ctx}: 'src' ({src!r}) does not reference a known node id")
    if not dst_exists:
        errors.append(f"{ctx}: 'dst' ({dst!r}) does not reference a known node id")

    if valid_type:
        allowed_src, allowed_dst = EDGE_ENDPOINTS[edge_type]
        if src_exists and node_labels[src] is not None and node_labels[src] not in allowed_src:
            errors.append(
                f"{ctx}: {edge_type} src label '{node_labels[src]}' not in {sorted(allowed_src)}"
            )
        if dst_exists and node_labels[dst] is not None and node_labels[dst] not in allowed_dst:
            errors.append(
                f"{ctx}: {edge_type} dst label '{node_labels[dst]}' not in {sorted(allowed_dst)}"
            )

    if edge_type in DATED_EDGE_TYPES:
        from_date = _parse_iso_date(edge.get("from"))
        if from_date is None:
            errors.append(f"{ctx}: '{edge_type}' requires valid ISO date 'from'")
        if edge.get("from_precision") is None:
            errors.append(f"{ctx}: '{edge_type}' requires 'from_precision'")
        _check_date_precision(edge, "from", from_date, ctx, errors)

        to_raw = edge.get("to")
        if to_raw is not None:
            to_date = _parse_iso_date(to_raw)
            if to_date is None:
                errors.append(f"{ctx}: 'to' must be null or a valid ISO date YYYY-MM-DD")
            if edge.get("to_precision") is None:
                errors.append(f"{ctx}: 'to_precision' is required when 'to' is set")
            _check_date_precision(edge, "to", to_date, ctx, errors)
            if from_date is not None and to_date is not None and to_date <= from_date:
                errors.append(f"{ctx}: 'to' ({to_raw}) must be strictly after 'from' ({edge.get('from')})")

    elif edge_type == "SIGNED":
        signed_date = _parse_iso_date(edge.get("date"))
        if signed_date is None:
            errors.append(f"{ctx}: 'SIGNED' requires valid ISO date 'date'")
        _check_date_precision(edge, "date", signed_date, ctx, errors)

    elif edge_type == "CHILD_OF":
        if "parent_role" in edge and not _in_set(edge["parent_role"], PARENT_ROLES):
            errors.append(f"{ctx}: CHILD_OF 'parent_role' must be one of {sorted(PARENT_ROLES)}")


def validate(*docs: Any, names: Sequence[str] | None = None) -> list[str]:
    """Validate one or more shared JSON documents as a single era graph.

    Returns a list of error strings (empty = valid).
    """
    if not docs:
        return ["at least one document is required"]
    if names is not None and len(names) != len(docs):
        raise ValueError("len(names) must match number of documents")

    if names is not None:
        doc_names = list(names)
    elif len(docs) == 1:
        doc_names = [""]
    else:
        doc_names = [f"doc[{i}]" for i in range(len(docs))]

    errors: list[str] = []
    expected_era: str | None = None
    expected_era_origin = ""
    valid_docs: list[tuple[str, list[Any], list[Any]]] = []

    for doc_name, doc in zip(doc_names, docs):
        doc_ctx = doc_name or "document"
        if not isinstance(doc, dict):
            errors.append(f"{doc_ctx}: document root must be a JSON object")
            continue

        era = doc.get("era")
        if not _in_set(era, ERAS):
            errors.append(f"{doc_ctx}: 'era' must be one of {sorted(ERAS)}")
        elif expected_era is None:
            expected_era = era
            expected_era_origin = doc_ctx
        elif era != expected_era:
            errors.append(
                f"{doc_ctx}: 'era' ({era!r}) does not match {expected_era!r} from {expected_era_origin}"
            )

        nodes = doc.get("nodes")
        edges = doc.get("edges")
        if not isinstance(nodes, list):
            errors.append(f"{doc_ctx}: 'nodes' must be a list")
        if not isinstance(edges, list):
            errors.append(f"{doc_ctx}: 'edges' must be a list")
        if isinstance(nodes, list) and isinstance(edges, list):
            valid_docs.append((doc_name, nodes, edges))

    node_labels: dict[str, str | None] = {}
    node_origins: dict[str, str] = {}
    for doc_name, nodes, _ in valid_docs:
        for i, node in enumerate(nodes):
            _validate_node(node, i, doc_name, node_labels, node_origins, errors)

    for doc_name, _, edges in valid_docs:
        for i, edge in enumerate(edges):
            _validate_edge(edge, i, doc_name, node_labels, errors)

    return errors


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not args:
        print("Usage: python -m hag.validate <file.json> [<file.json> ...]", file=sys.stderr)
        return 1

    docs: list[Any] = []
    names: list[str] = []
    for raw_path in args:
        path = Path(raw_path)
        try:
            docs.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"Error reading {path}: {exc}", file=sys.stderr)
            return 1
        names.append(path.name)

    errors = validate(*docs, names=names)
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
