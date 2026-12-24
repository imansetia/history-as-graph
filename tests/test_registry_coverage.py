"""Tests for hag.registry.coverage (R1-06)."""
import pytest

from hag.registry.common import DEFAULT_DIR
from hag.registry.coverage import COLUMNS, REGIONS, UNKNOWN, columns_for, main, render


def _y(a, b=None):
    return {"earliest": a, "latest": b or a}


@pytest.mark.parametrize("start, end, expected", [
    (_y(1293), _y(1527), ["13", "14", "15", "16"]),
    (_y(1201, 1300), _y(1300), ["13"]),
    (_y(1301), _y(1400), ["14"]),
    (_y(-43), _y(350), ["<4", "4"]),
    (_y(100), _y(300), ["<4"]),
    (_y(1945), _y(2024), ["20"]),
    (None, _y(1500), ["tanpa tanggal"]),
    (_y(1500), None, ["tanpa tanggal"]),
])
def test_columns_for(start, end, expected) -> None:
    assert columns_for(start, end) == expected


def _candidate(cid, status="unreviewed", region="jawa", start=_y(1300), end=_y(1400), **extra):
    return {"id": cid, "names": [{"text": cid}], "qid": None, "seed_refs": [], "status": status,
            "region_guess": region, "start_raw": start, "end_raw": end, "reviewed": None, **extra}


def _render(candidates, polities=()):
    raw = {"meta": {"fetched_at": "2026-12-23"}, "items": []}
    return render({"seeds": []}, {"candidates": candidates}, {"polities": list(polities)},
                  raw, {**raw, "meta": {"fetched_at": "2026-12-24"}})


def _row(text, region):
    line = next(r for r in text.splitlines() if r.startswith(f"| {region} |"))
    return dict(zip(COLUMNS, [c.strip() for c in line.split("|")[2:-1]]))


def test_matrix_counts_only_open_candidates() -> None:
    decided = [_candidate(f"wd:Q{i}", status=s) for i, s in enumerate(("promoted", "duplicate", "rejected", "reference"), 5)]
    polity = {"id": "pol:a", "level": 1, "audited": "2026-12-25", "region": "jawa", "start": _y(1350), "end": _y(1450)}
    text = _render([_candidate("wd:Q1"), _candidate("wd:Q2", region=None, end=None), *decided], [polity])
    row = _row(text, "jawa")
    assert (row["13"], row["14"], row["15"], row["16"]) == ("0 / 1", "1 / 1", "1 / 0", "·")
    assert _row(text, UNKNOWN)["tanpa tanggal"] == "0 / 1"
    assert "Kandidat belum diputuskan: 2, termasuk 1" in text and "Data mentah per 2026-12-24; keputusan terakhir 2026-12-25" in text
    for region in REGIONS:
        assert list(_row(text, region)) == COLUMNS


def test_committed_report_is_current_and_deterministic(tmp_path) -> None:
    first, second = tmp_path / "a.md", tmp_path / "b.md"
    assert main(["--out", str(first)]) == 0 and main(["--out", str(second)]) == 0
    assert first.read_bytes() == second.read_bytes()
    committed = DEFAULT_DIR.parents[1] / "docs" / "registry-coverage.md"
    assert committed.read_text(encoding="utf-8") == first.read_text(encoding="utf-8")


def test_invalid_registry_writes_nothing(tmp_path) -> None:
    assert main(["--dir", str(tmp_path), "--out", str(tmp_path / "x.md")]) == 1
    assert not (tmp_path / "x.md").exists()
