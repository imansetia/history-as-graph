"""Tests for hag.validate (T-02, R-02, R-03, R-06)."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

from hag.validate import validate


def _sample_valid_doc() -> dict:
    """Minimal valid Nusantara fixture: PB III ruling Mataram then Surakarta."""
    return {
        "era": "nusantara",
        "nodes": [
            {
                "label": "Person",
                "id": "Q2099707",
                "name": "Pakubuwono III",
                "aliases": ["Raden Mas Suryadi"],
                "born": "1732-02-24",
                "born_precision": "day",
                "source": "test fixture",
                "certainty": "high",
            },
            {
                "label": "Country",
                "id": "cur:mataram",
                "name": "Kesultanan Mataram",
                "type": "state",
                "source": "test fixture",
                "certainty": "high",
            },
            {
                "label": "Country",
                "id": "cur:surakarta",
                "name": "Kasunanan Surakarta",
                "type": "state",
                "source": "test fixture",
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
                "source": "test fixture",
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
                "source": "test fixture",
                "certainty": "high",
            },
        ],
    }


def test_valid_minimal_pb3_mataram_surakarta():
    assert validate(_sample_valid_doc()) == []


def test_valid_all_node_and_edge_types_and_overlapping_intervals():
    doc = _sample_valid_doc()
    doc["nodes"].extend([
        {
            "label": "Person",
            "id": "cur:parent",
            "name": "Parent Person",
            "born": "1717-08-05",
            "born_precision": "day",
            "born_certainty": "disputed",
            "born_note": "5 vs 6 vs 16 Aug 1717",
            "source": "test fixture",
            "certainty": "high",
        },
        {
            "label": "Dynasty",
            "id": "cur:dynasty-a",
            "name": "Wangsa Contoh",
            "source": "test fixture",
            "certainty": "medium",
        },
        {
            "label": "Country",
            "id": "cur:voc",
            "name": "VOC",
            "type": "company-state",
            "source": "test fixture",
            "certainty": "high",
        },
        {
            "label": "Treaty",
            "id": "cur:giyanti",
            "name": "Perjanjian Giyanti",
            "signed": "1755-02-13",
            "signed_precision": "day",
            "from": "1755-02-13",
            "to": None,
            "kind": "partition",
            "source": "test fixture",
            "certainty": "high",
        },
    ])
    doc["edges"].extend([
        # Overlap with existing RULED edge is intentionally allowed (02-design).
        {
            "type": "RULED",
            "src": "cur:parent",
            "dst": "cur:mataram",
            "from": "1749-12-12",
            "from_precision": "day",
            "to": "1755-02-13",
            "to_precision": "day",
            "source": "test fixture",
            "certainty": "disputed",
        },
        {
            "type": "CHILD_OF",
            "src": "Q2099707",
            "dst": "cur:parent",
            "parent_role": "father",
            "source": "test fixture",
            "certainty": "high",
        },
        {
            "type": "MARRIED",
            "src": "Q2099707",
            "dst": "cur:parent",
            "from": "1750-01-01",
            "from_precision": "year",
            "to": None,
            "source": "test fixture",
            "certainty": "low",
        },
        {
            "type": "MEMBER_OF",
            "src": "Q2099707",
            "dst": "cur:dynasty-a",
            "source": "test fixture",
            "certainty": "high",
        },
        {
            "type": "HEIR_TO",
            "src": "Q2099707",
            "dst": "cur:surakarta",
            "from": "1755-02-13",
            "from_precision": "day",
            "to": None,
            "source": "test fixture",
            "certainty": "high",
        },
        {
            "type": "SIGNED",
            "src": "cur:voc",
            "dst": "cur:giyanti",
            "date": "1755-02-13",
            "source": "test fixture",
            "certainty": "high",
        },
        {
            "type": "ALLIED_WITH",
            "src": "cur:surakarta",
            "dst": "cur:voc",
            "from": "1755-02-13",
            "from_precision": "day",
            "to": None,
            "source": "test fixture",
            "certainty": "medium",
        },
    ])
    assert validate(doc) == []


def test_edge_missing_source_rejected():
    doc = _sample_valid_doc()
    del doc["edges"][0]["source"]
    errors = validate(doc)
    assert any("source" in e for e in errors)


def test_edge_empty_source_rejected():
    doc = _sample_valid_doc()
    doc["edges"][0]["source"] = "   "
    errors = validate(doc)
    assert any("source" in e for e in errors)


def test_edge_missing_certainty_rejected():
    doc = _sample_valid_doc()
    del doc["edges"][0]["certainty"]
    errors = validate(doc)
    assert any("certainty" in e for e in errors)


def test_dated_edge_missing_from_rejected():
    doc = _sample_valid_doc()
    del doc["edges"][0]["from"]
    errors = validate(doc)
    assert any("'from'" in e for e in errors)


def test_dated_edge_to_equal_or_before_from_rejected():
    doc_eq = _sample_valid_doc()
    doc_eq["edges"][0]["to"] = doc_eq["edges"][0]["from"]
    assert any("strictly after" in e for e in validate(doc_eq))

    doc_lt = _sample_valid_doc()
    doc_lt["edges"][0]["to"] = "1749-01-01"
    assert any("strictly after" in e for e in validate(doc_lt))


def test_dated_edge_to_without_to_precision_rejected():
    doc = _sample_valid_doc()
    del doc["edges"][0]["to_precision"]
    assert any("to_precision" in e for e in validate(doc))


def test_deferred_edge_types_rejected():
    for bad_type in ("AT_WAR_WITH", "FOUGHT_IN", "SIBLING_OF", "VASSAL_OF"):
        doc = _sample_valid_doc()
        doc["edges"][0]["type"] = bad_type
        errors = validate(doc)
        assert any("'type'" in e for e in errors), bad_type


def test_edge_unknown_src_or_dst_rejected():
    doc = _sample_valid_doc()
    doc["edges"][0]["src"] = "Q9999999"
    assert any("'src'" in e for e in validate(doc))

    doc2 = _sample_valid_doc()
    doc2["edges"][0]["dst"] = "cur:missing"
    assert any("'dst'" in e for e in validate(doc2))


def test_edge_endpoint_label_mismatch_rejected():
    doc = _sample_valid_doc()
    doc["edges"][0]["src"] = "cur:mataram"  # Country->Country invalid for RULED
    assert any("src label" in e for e in validate(doc))


def test_duplicate_node_id_rejected():
    doc = _sample_valid_doc()
    doc["nodes"].append(deepcopy(doc["nodes"][0]))
    assert any("duplicate" in e for e in validate(doc))


def test_invalid_node_id_format_rejected():
    doc = _sample_valid_doc()
    doc["nodes"][1]["id"] = "mataram_bad"
    doc["edges"][0]["dst"] = "mataram_bad"
    assert any("'id'" in e for e in validate(doc))


def test_field_certainty_disputed_without_note_rejected():
    doc = _sample_valid_doc()
    doc["nodes"][0]["born_certainty"] = "disputed"
    errors = validate(doc)
    assert any("born_note" in e for e in errors)


def test_treaty_required_fields_and_to_key():
    doc = _sample_valid_doc()
    doc["nodes"].append({
        "label": "Treaty",
        "id": "cur:t1",
        "name": "Treaty Missing To",
        "signed": "1755-02-13",
        "signed_precision": "day",
        "from": "1755-02-13",
        "kind": "partition",
        "source": "test fixture",
        "certainty": "high",
    })
    assert any("requires key 'to'" in e for e in validate(doc))


def test_signed_requires_date_and_child_of_parent_role():
    doc = _sample_valid_doc()
    doc["nodes"].append({
        "label": "Treaty",
        "id": "cur:t1",
        "name": "Treaty One",
        "signed": "1755-02-13",
        "signed_precision": "day",
        "from": "1755-02-13",
        "to": None,
        "kind": "alliance",
        "source": "test fixture",
        "certainty": "high",
    })
    doc["edges"].append({
        "type": "SIGNED",
        "src": "Q2099707",
        "dst": "cur:t1",
        "source": "test fixture",
        "certainty": "high",
    })
    doc["edges"].append({
        "type": "CHILD_OF",
        "src": "Q2099707",
        "dst": "Q2099707",
        "parent_role": "uncle",
        "source": "test fixture",
        "certainty": "high",
    })
    errors = validate(doc)
    assert any("SIGNED" in e and "'date'" in e for e in errors)
    assert any("parent_role" in e for e in errors)


def test_country_type_aliases_and_date_precision_validation():
    doc = _sample_valid_doc()
    doc["nodes"][0]["aliases"] = ["ok", 123]
    doc["nodes"][0]["born"] = "1732-02-30"
    doc["nodes"][1]["type"] = "empire"
    doc["edges"][0]["from_precision"] = "decade"
    errors = validate(doc)
    assert any("aliases" in e for e in errors)
    assert any("'born'" in e for e in errors)
    assert any("Country 'type'" in e for e in errors)
    assert any("from_precision" in e for e in errors)


def test_cli_exit_codes(tmp_path: Path):
    valid_path = tmp_path / "valid.json"
    valid_path.write_text(json.dumps(_sample_valid_doc()), encoding="utf-8")

    invalid_doc = _sample_valid_doc()
    del invalid_doc["edges"][0]["source"]
    invalid_path = tmp_path / "invalid.json"
    invalid_path.write_text(json.dumps(invalid_doc), encoding="utf-8")

    repo_root = Path(__file__).resolve().parent.parent

    ok = subprocess.run(
        [sys.executable, "-m", "hag.validate", str(valid_path)],
        cwd=repo_root,
        capture_output=True,
        text=True,
    )
    assert ok.returncode == 0

    bad = subprocess.run(
        [sys.executable, "-m", "hag.validate", str(invalid_path)],
        cwd=repo_root,
        capture_output=True,
        text=True,
    )
    assert bad.returncode == 1
    assert "source" in bad.stderr
