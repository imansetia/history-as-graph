"""Verify Q-06: Relate persists list-of-string properties (aliases) across close/reopen."""
from pathlib import Path

from hag.db import open_db


def test_list_string_property_persists_across_reopen(tmp_path: Path):
    path = tmp_path / "props.rl"
    expected = ["Raden Mas Sujana", "Pangeran Mangkubumi"]

    db = open_db(path)
    db.execute(
        "CREATE (:Person {id: $id, name: $name, aliases: $aliases})",
        {"id": "cur:hb-i", "name": "Hamengkubuwono I", "aliases": expected},
    )
    db.close()

    db = open_db(path, read_only=True)
    rows = list(db.execute("MATCH (p:Person {id: $id}) RETURN p.aliases AS aliases", {"id": "cur:hb-i"}))
    db.close()

    assert len(rows) == 1
    assert rows[0]["aliases"] == expected
