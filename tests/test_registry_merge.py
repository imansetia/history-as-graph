"""Tests for hag.registry.merge (R1-04): every mandatory case in "Identitas kandidat". Invented fixtures."""
from hag.registry.common import DEFAULT_DIR, dump, load
from hag.registry.extract_cliopatria import LICENSE, SHA256, TAG
from hag.registry.merge import ambiguous_seeds, contested_candidates, duplicate_proposals, main, merge, not_in_raw


def _wd(qid, label, p31=("Q3024240",), polity=True, old=(), start=None, coord=None):
    return {"qid": qid, "redirected_from": list(old), "labels": {"id": label}, "aliases": {}, "p31": list(p31),
            "is_polity_class": polity, "start": start, "end": None, "coord": coord, "found_by": ["name:seed:x", "class"]}


def _clio(name, qid=None, years=((1300, 1400),), match=("centroid",)):
    return {"name": name, "qid": qid, "wikipedia": None, "match": list(match),
            "phases": [{"from": a, "to": b, "bbox": [95, 1, 96, 2]} for a, b in years]}


def _seed(sid, name, region="jawa", variants=()):
    return {"id": sid, "kind": "polity", "name": name, "variants": list(variants), "region": region}


def _by_id(candidates):
    return {c["id"]: c for c in candidates}


TRIAGE = {"status": "rejected", "status_ref": None, "status_reason": "bukan polity", "reviewed": "2026-12-23"}


def test_reimport_is_identical_and_keeps_triage() -> None:
    seeds = [_seed("seed:a", "A"), _seed("seed:z", "Z")]
    # Q3 is not a polity class but Cliopatria lists it: must not change on the second run either.
    wikidata = [_wd("Q1", "Kerajaan A"), _wd("Q3", "C", p31=["Q9"], polity=False)]
    cliopatria = [_clio("A", "Q1"), _clio("C", "Q3"), _clio("D"), _clio("D!")]
    first = merge(seeds, wikidata, cliopatria, [])
    assert merge(seeds, wikidata, cliopatria, first) == first
    assert {"wd:Q1", "wd:Q3", "clio:d", "clio:d-2", "seed:z"} == set(_by_id(first))

    decided = _by_id(first)["wd:Q1"]
    decided.update(TRIAGE)
    decided["names"].append({"text": "Nama dari manusia", "lang": "id"})
    again = merge(seeds, [_wd("Q1", "Label baru")], [], first)
    assert {k: _by_id(again)["wd:Q1"][k] for k in TRIAGE} == TRIAGE
    assert {"Nama dari manusia", "Label baru", "Kerajaan A"} <= {n["text"] for n in _by_id(again)["wd:Q1"]["names"]}
    # Missing from the new import, still kept; seed:a is back because its only hit was rejected.
    assert set(_by_id(again)) == {*_by_id(first), "seed:a"}


def test_redirected_qid_keeps_candidate_id() -> None:
    first = merge([], [_wd("Q1", "A")], [], [])
    second = merge([], [_wd("Q2", "A", old=["Q1"])], [], first)
    assert [(c["id"], c["qid"], c["qid_aliases"]) for c in second] == [("wd:Q1", "Q2", ["Q1"])]
    assert merge([], [_wd("Q2", "A", old=["Q1"])], [], second) == second


def test_redirect_onto_existing_candidate_keeps_both() -> None:
    first = merge([], [_wd("Q1", "A"), _wd("Q2", "B")], [], [])
    _by_id(first)["wd:Q1"].update(TRIAGE)
    second = _by_id(merge([], [_wd("Q2", "Baru", old=["Q1"])], [], first))
    assert second["wd:Q1"]["qid"] == "Q2" and second["wd:Q1"]["status"] == "rejected"
    assert "Baru" in [n["text"] for n in second["wd:Q2"]["names"]]
    assert "Baru" not in [n["text"] for n in second["wd:Q1"]["names"]]
    second["wd:Q1"].update(status="unreviewed")
    assert ("Q2", ["wd:Q1", "wd:Q2"]) in duplicate_proposals(list(second.values()))


def test_cliopatria_joins_wikidata_by_qid_only() -> None:
    start = {"time": "+1300-00-00T00:00:00Z", "precision": 7}
    result = _by_id(merge([], [_wd("Q1", "A", start=start)], [_clio("Lain", "Q1", ((1250, 1300), (1301, 1420))), _clio("A")], []))
    assert set(result) == {"wd:Q1", "clio:a"}  # same name without a QID stays separate
    joined = result["wd:Q1"]
    assert joined["discovered_via"] == ["cliopatria", "wikidata:class", "wikidata:name"]
    assert joined["start_raw"] == {"earliest": 1201, "latest": 1300, "via": "wikidata"}  # Wikidata first
    assert joined["end_raw"] == {"earliest": 1420, "latest": 1420, "via": "cliopatria"}
    assert duplicate_proposals(list(result.values())) == [("a", ["clio:a", "wd:Q1"])]


def test_unfetched_qids_and_short_aliases() -> None:
    item = {**_wd("Q1", "A"), "aliases": {"en": ["aw", "Alias"]}}
    result = merge([], [item], [_clio("B", "Q2")], [])
    assert not_in_raw(result, [item]) == ["wd:Q2"]
    assert [n["text"] for n in _by_id(result)["wd:Q1"]["names"]] == ["A", "Alias"]


def test_what_becomes_a_candidate() -> None:
    wikidata = [_wd("Q1", "Kota", p31=["Q515"], polity=False), _wd("Q2", "Tanpa P31", p31=[], polity=False)]
    assert set(_by_id(merge([], wikidata, [_clio("Imperium", "Q8", match=["overlap"])], []))) == {"wd:Q2"}


def test_seed_attaches_to_existing_candidate() -> None:
    seeds = [_seed("seed:deli", "Deli", "sumatra")]
    first = merge(seeds, [], [], [])
    assert [c["id"] for c in first] == ["seed:deli"]
    second = _by_id(merge(seeds, [_wd("Q1", "Kesultanan Deli")], [], first))
    assert second["wd:Q1"]["seed_refs"] == ["seed:deli"] and second["wd:Q1"]["region_guess"] == "sumatra"
    assert "seed:deli" in second  # kept, and proposed as a duplicate
    assert duplicate_proposals(list(second.values())) == [("deli", ["seed:deli", "wd:Q1"])]


def test_rejected_hit_does_not_hide_the_seed() -> None:
    seeds, wikidata = [_seed("seed:obi", "Obi", "maluku-papua")], [_wd("Q1", "Obi")]
    first = merge(seeds, wikidata, [], [])
    assert set(_by_id(first)) == {"wd:Q1"}
    _by_id(first)["wd:Q1"].update(TRIAGE)
    second = merge(seeds, wikidata, [], first)
    assert set(_by_id(second)) == {"wd:Q1", "seed:obi"}
    assert merge(seeds, wikidata, [], second) == second
    assert ambiguous_seeds(second) == [] and duplicate_proposals(second) == []


def test_region_set_in_review_survives_merge() -> None:
    first = merge([], [_wd("Q1", "A")], [], [])
    first[0].update(region_guess="jawa", reviewed="2026-12-24", status_reason="belum ada sumber")
    assert merge([], [_wd("Q1", "A")], [], first) == first


def test_same_name_different_polities_stay_apart() -> None:
    """Aru in Sumatra and Aru in Maluku, as the seed file named them before D-24."""
    seeds = [{"id": "seed:aru-haru", "kind": "polity", "name": "Aru", "variants": ["Haru"], "region": "sumatra"},
             {"id": "seed:aru", "kind": "polity", "name": "Aru", "variants": [], "region": "maluku-papua"}]
    assert set(_by_id(merge(seeds, [], [], []))) == {"seed:aru", "seed:aru-haru"}
    result = merge(seeds, [_wd("Q1", "Aru"), _wd("Q2", "Kerajaan Aru")], [], [])
    assert [(c["id"], c["region_guess"], c["seed_refs"]) for c in result] == [
        ("wd:Q1", None, ["seed:aru", "seed:aru-haru"]), ("wd:Q2", None, ["seed:aru", "seed:aru-haru"])]
    assert ("seed:aru", ["wd:Q1", "wd:Q2"]) in ambiguous_seeds(result)
    assert ("wd:Q1", ["seed:aru", "seed:aru-haru"]) in contested_candidates(result)


def test_cli_rejects_duplicate_chain_and_writes_nothing(tmp_path) -> None:
    for name in ("seeds", "polities"):
        dump(tmp_path / f"{name}.json", load(DEFAULT_DIR / f"{name}.json"))
    chain = merge([], [_wd("Q1", "A"), _wd("Q2", "B"), _wd("Q3", "C")], [], [])
    for c, ref in zip(chain, ("wd:Q2", "wd:Q3")):
        c.update(TRIAGE, status="duplicate", status_ref=ref)
    path = tmp_path / "candidates.json"
    dump(path, {"candidates": chain})
    before = path.read_bytes()
    meta = {"fetched_at": "2026-12-23"}
    dump(tmp_path / "raw" / "wikidata.json", {"items": [], "meta": {
        **meta, "endpoints": ["x"], "query_version": 1, "queries": {}, "license": "CC0", "counts": {}}})
    dump(tmp_path / "raw" / "cliopatria.json", {"items": [], "meta": {
        **meta, "tag": TAG, "file": "x", "bytes": 1, "sha256": SHA256, "license": LICENSE, "attribution": "x"}})
    assert main(["--dir", str(tmp_path)]) == 1
    assert path.read_bytes() == before
    dump(path, {"candidates": []})
    nameless = {**_wd("Q1", "A"), "labels": {}}
    raw = tmp_path / "raw" / "wikidata.json"
    good = load(raw)
    dump(raw, {**good, "items": [nameless]})
    assert main(["--dir", str(tmp_path)]) == 1 and load(path) == {"candidates": []}  # never writes invalid output
    dump(raw, good)
    assert main(["--dir", str(tmp_path)]) == 0
    once = path.read_bytes()
    assert main(["--dir", str(tmp_path)]) == 0 and path.read_bytes() == once
