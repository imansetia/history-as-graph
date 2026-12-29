"""Tests for hag/claims/build.py."""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import shutil

import pytest

from hag.claims.build import DEFAULT_OUTPUT, build, ordered_steps
from hag.claims.validate import DEFAULT_DIR
from hag.db import open_db
from hag.registry.common import load


def _contents(path: Path) -> tuple[list, list]:
    db = open_db(path, read_only=True)
    nodes = list(db.execute("MATCH (n) RETURN labels(n) AS l, properties(n) AS p"))
    edges = list(db.execute("MATCH (a)-[r]->(b) RETURN a.id AS a, type(r) AS t, b.id AS b, properties(r) AS p"))
    db.close()
    plain = lambda p: sorted((k, str(v)) for k, v in p.items())  # noqa: E731
    return sorted((r["l"], plain(r["p"])) for r in nodes), sorted((r["a"], r["t"], r["b"], plain(r["p"])) for r in edges)


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> Path:
    path = tmp_path_factory.mktemp("graph") / "one.rl"
    build(path)
    return path


def test_rebuild_and_committed_graph_have_the_same_contents(built, tmp_path):
    build(tmp_path / "two.rl")
    first = _contents(built)
    assert first == _contents(tmp_path / "two.rl")
    assert first == _contents(DEFAULT_OUTPUT), "run: python -m hag.claims.build"


def test_graph_keeps_what_the_json_says(built):
    folder = DEFAULT_DIR / "mataram"
    claims = {c["id"]: c for c in load(folder / "claims.json")["claims"] if c["status"] != "withdrawn"}
    losers = {i for g in load(folder / "conflicts.json")["conflicts"] for i in g["claims"] if i != g["chosen"]}
    db = open_db(built, read_only=True)
    rows = {r["p"]["id"]: r["p"] for r in db.execute("MATCH (c:Claim) RETURN properties(c) AS p")}
    evidence = list(db.execute("MATCH (:Claim)-[e:EVIDENCE]->(:Source) RETURN count(e) AS n"))[0]["n"]
    db.close()
    assert rows.keys() == claims.keys()
    assert evidence == sum(len(c["evidence"]) for c in claims.values())
    for i, c in claims.items():
        for end in ("on", "from", "to"):
            for limit in ("earliest", "latest"):
                want = date.fromisoformat(c[end][limit]) if c.get(end) else None
                assert rows[i].get(f"{end}_{limit}") == want, (i, end, limit)
        assert rows[i].get("to_status") == c.get("to_status")
        assert rows[i]["status"] == c["status"]
        assert rows[i]["chosen"] == (i not in losers)


def test_steps_follow_anchor_then_after():
    claims = {"a": {"on": {"earliest": "1755-02-13"}}, "b": {"from": {"earliest": "1746-05-19"}}}
    step = lambda i, anchor=None, after=None, order=0: {"id": i, "anchor": anchor, "after": after, "order": order}  # noqa: E731
    steps = [step("s1", "a", order=1), step("s2", "a"), step("s3", "b"), step("s5", after="s3", order=1), step("s4", after="s3"), step("s6", after="s4")]
    assert [s["id"] for s in ordered_steps(steps, claims)] == ["s3", "s4", "s6", "s5", "s2", "s1"]


def test_invalid_claims_leave_the_old_graph(tmp_path):
    shutil.copytree(DEFAULT_DIR, tmp_path / "claims")
    path = tmp_path / "claims" / "mataram" / "thread.json"
    doc = load(path)
    doc["steps"][0]["anchor"] = "clm:mataram-9999"
    path.write_text(json.dumps(doc), encoding="utf-8")
    out = tmp_path / "out.rl"
    out.write_bytes(b"old")
    with pytest.raises(ValueError, match="9999|anchor"):
        build(out, folder=tmp_path / "claims")
    assert out.read_bytes() == b"old"
