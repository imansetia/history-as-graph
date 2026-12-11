"""Step 1: a tiny dated graph survives a close/reopen as a single .rl file,
and a date predicate on the edge ("world at date X") works without any replay."""
from pathlib import Path

import relate


def build(db):
    db.execute("""
    CREATE (fr:Polity {id:'fr', name:'France'}),
           (nap:Person {id:'nap', name:'Napoleon I'}),
           (lou:Person {id:'lou', name:'Louis XVIII'}),
           (nap)-[:RULER_OF {from: date('1804-05-18'), to: date('1814-04-06'),
                             certainty:'high', source:'Wikidata Q517'}]->(fr),
           (nap)-[:RULER_OF {from: date('1815-03-20'), to: date('1815-07-07'),
                             certainty:'high', source:'Wikidata Q517'}]->(fr),
           (lou)-[:RULER_OF {from: date('1814-04-06'), to: date('1824-09-16'),
                             certainty:'high', source:'Wikidata Q7733'}]->(fr)
    """)


WORLD_AT = """
MATCH (p:Person)-[r:RULER_OF]->(x:Polity)
WHERE r.from <= date($d) AND (r.to IS NULL OR date($d) < r.to)
RETURN p.name AS ruler, x.name AS polity ORDER BY ruler
"""


def test_rl_file_persists_and_answers_world_at_date(tmp_path: Path):
    path = tmp_path / "smoke.rl"

    db = relate.connect(str(path))
    build(db)
    db.close()

    assert path.exists(), "store must be a single .rl file"
    assert path.is_file(), f"expected a file, got a directory: {path}"

    db = relate.connect(str(path), read_only=True)  # fresh open => data came from disk
    assert [r.ruler for r in db.execute(WORLD_AT, {"d": "1813-01-01"})] == ["Napoleon I"]
    assert [r.ruler for r in db.execute(WORLD_AT, {"d": "1814-12-01"})] == ["Louis XVIII"]
    # Hundred Days: only Napoleon is in the 1815-03-20..07-07 window (Louis' edge overlaps it
    # in this toy data on purpose -> shows why real data needs overlap handling)
    hundred = sorted(r.ruler for r in db.execute(WORLD_AT, {"d": "1815-05-01"}))
    assert hundred == ["Louis XVIII", "Napoleon I"]
    db.close()
