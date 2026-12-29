"""Build the claims and the thread into their own graph, data/mataram.rl.

Usage: python -m hag.claims.build [output_path]
"""
from __future__ import annotations

import os
from pathlib import Path
import sys
from typing import Any

from hag.build import _cleanup_temp_files, _temp_store_path
from hag.claims.validate import DEFAULT_DIR, validate
from hag.db import open_db
from hag.registry.common import DEFAULT_DIR as REGISTRY_DIR, load

DEFAULT_OUTPUT = DEFAULT_DIR.parent / "mataram.rl"
FILES = ("entities", "claims", "conflicts", "gaps", "thread")
Row = dict[str, Any]


def ordered_steps(steps: list[Row], claims: dict[str, Row]) -> list[Row]:
    """Anchored steps by earliest start, order, id; each step with `after` follows right behind its target."""
    def start(s: Row) -> str:
        c = claims[s["anchor"]]
        return (c.get("on") or c["from"])["earliest"]

    followers: dict[str, list[Row]] = {}
    for s in sorted(steps, key=lambda s: (s["order"], s["id"])):
        followers.setdefault(s["after"] or "", []).append(s)
    result: list[Row] = []

    def place(s: Row) -> None:
        result.append(s)
        for f in followers.get(s["id"], []):
            place(f)

    for s in sorted(followers.get("", []), key=lambda s: (start(s), s["order"], s["id"])):
        place(s)
    return result


def _dates(c: Row) -> tuple[Row, Row]:
    """Plain and date properties for a claim's time; both limits of every end are kept."""
    days = {f"{end}_{limit}": c[end][limit] for end in ("on", "from", "to") if c.get(end) for limit in ("earliest", "latest")}
    if c.get("as_of"):
        days["as_of"] = c["as_of"]
    plain = {f"{end}_original": c[end]["original"] for end in ("on", "from", "to") if c.get(end)}
    return plain | {"to_status": c.get("to_status")}, days


def graph(docs: dict[str, Any], sources: list[Row], polities: list[Row]) -> tuple[list, list]:
    """Return nodes (label, props, days) and edges (type, src, dst, props), in a fixed order."""
    claims = {c["id"]: c for c in docs["claims"]["claims"] if c["status"] != "withdrawn"}
    groups, gaps, thread = docs["conflicts"]["conflicts"], docs["gaps"]["gaps"], docs["thread"]
    losers = {i for g in groups for i in g["claims"] if i != g["chosen"]}
    refs = {v for c in claims.values() for v in (c["subject"], c.get("object"), *c["attrs"].values()) if v}
    refs |= {b["polity"] for b in thread["branches"]} | {g["target"] for g in gaps}

    nodes = [("Entity", {"id": e["id"], "kind": e["kind"], "label": e["label"], "note": e["note"]}, {})
             for e in docs["entities"]["entities"]]
    nodes += [("Entity", {"id": p["id"], "kind": "polity", "label": p["name"]}, {}) for p in polities if p["id"] in refs]
    nodes += [("Source", {k: s[k] for k in ("id", "citation", "edition", "url", "kind", "perspective")}, {}) for s in sources]
    edges: list[tuple[str, str, str, Row]] = []
    for c in claims.values():
        plain, days = _dates(c)
        props = {k: c.get(k) for k in ("id", "predicate", "value", "certainty", "status", "note")}
        nodes.append(("Claim", props | plain | {"chosen": c["id"] not in losers} | {f"attr_{k}": v for k, v in c["attrs"].items()}, days))
        edges.append(("SUBJECT", c["id"], c["subject"], {}))
        if c.get("object"):
            edges.append(("OBJECT", c["id"], c["object"], {}))
        edges += [("MARKS", c["id"], b["polity"], {"edge": b["edge"]}) for b in c["bounds"]]
        edges += [("EVIDENCE", c["id"], e["source"], {k: v for k, v in e.items() if k != "source"}) for e in c["evidence"]]
    for g in groups:
        nodes.append(("Conflict", {k: g[k] for k in ("id", "target", "aspect", "reason")}, {}))
        edges += [("VERSION", g["id"], i, {"chosen": i == g["chosen"]}) for i in g["claims"]]
        edges += [("INCOMPATIBLE_WITH", g["id"], i, {}) for i in g["incompatible_with"]]
    for g in gaps:
        nodes.append(("Gap", {"id": g["id"], "aspect": g["aspect"], "from_year": g["from"], "to_year": g["to"],
                              "status": g["status"], "note": g["note"]}, {}))
        edges.append(("ABOUT", g["id"], g["target"], {}))
        edges += [("SEARCHED", g["id"], s["source"], {"part": s["part"], "result": s["result"]}) for s in g["searched"]]
    nodes.append(("Thread", {"id": thread["id"], "title": thread["title"], "from_year": thread["from"],
                             "to_year": thread["to"], "status": thread["status"]}, {}))
    for b in thread["branches"]:
        nodes.append(("Branch", {"id": b["id"]}, {}))
        edges += [("HAS_BRANCH", thread["id"], b["id"], {}), ("OF", b["id"], b["polity"], {})]
    for n, s in enumerate(ordered_steps(thread["steps"], claims), 1):
        nodes.append(("Step", {"id": s["id"], "title": s["title"], "position": n, "text": [t["text"] for t in s["text"]]}, {}))
        edges.append(("HAS_STEP", thread["id"], s["id"], {}))
        edges += [("ON_BRANCH", s["id"], b, {}) for b in s["branches"]]
        edges += [("CITES", s["id"], i, {"part": k}) for k, t in enumerate(s["text"]) for i in t["claims"]]
        edges += [("ALTERNATIVE", s["id"], i, {}) for i in s["alternatives"]]
    return nodes, edges


def build(output: Path = DEFAULT_OUTPUT, folder: Path = DEFAULT_DIR, registry: Path = REGISTRY_DIR) -> tuple[int, int]:
    """Validate, then write the whole graph or nothing. Return the number of nodes and edges."""
    docs = {n: load(folder / "mataram" / f"{n}.json") for n in FILES}
    sources, polities = load(folder / "sources.json"), load(registry / "polities.json")
    errors, _ = validate(sources, *docs.values(), polities)
    if errors:
        raise ValueError("\n".join(errors))
    nodes, edges = graph(docs, sources["sources"], polities["polities"])
    label = {props["id"]: name for name, props, _ in nodes}
    tmp = _temp_store_path(output)
    _cleanup_temp_files(tmp)
    db = open_db(tmp)
    try:
        for name in sorted(set(label.values())):
            db.execute(f"CREATE CONSTRAINT {name.lower()}_id IF NOT EXISTS FOR (n:{name}) REQUIRE n.id IS UNIQUE")
        db.autocommit = False
        for name, props, days in nodes:
            dates = "".join(f", {k}: date($d_{k})" for k in days)
            keep = {k: v for k, v in props.items() if v is not None}
            fields = ", ".join(f"{k}: $p_{k}" for k in keep)
            db.execute(f"CREATE (:{name} {{{fields}{dates}}})", {f"p_{k}": v for k, v in keep.items()} | {f"d_{k}": v for k, v in days.items()})
        for kind, src, dst, props in edges:
            keep = {k: v for k, v in props.items() if v is not None}
            made = list(db.execute(
                f"MATCH (a:{label[src]} {{id: $a}}), (b:{label[dst]} {{id: $b}}) CREATE (a)-[r:{kind} $p]->(b) RETURN count(r) AS n",
                {"a": src, "b": dst, "p": keep}))
            if made[0]["n"] != 1:
                raise ValueError(f"{kind} {src} -> {dst} was not created")
        db.commit()
        db.close()
        os.replace(tmp, output)
    except Exception:
        db.close()
        raise
    finally:
        _cleanup_temp_files(tmp)
    return len(nodes), len(edges)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    output = Path(args[0]) if args else DEFAULT_OUTPUT
    try:
        nodes, edges = build(output)
    except (OSError, ValueError) as exc:
        print(f"Build failed:\n{exc}", file=sys.stderr)
        return 1
    print(f"Built {output.name}: {nodes} nodes, {edges} edges")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
