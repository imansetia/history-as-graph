"""Tests for hag.claims.validate. One broken copy of a valid fixture per rule."""
from copy import deepcopy
from itertools import product

import pytest

from hag.claims.validate import DEFAULT_DIR, across_versions, digest, holds_on, main, validate
from hag.registry.common import dump


def _r(first: str, last: str | None = None) -> dict:
    return {"earliest": first, "latest": last or first, "original": None}


def _y(first: int, last: int | None = None) -> dict:
    return _r(f"{first}-01-01", f"{last or first}-12-31")


def _ev(source: str = "src:buku", **extra) -> dict:
    return {"source": source, "locator": "hlm. 1", "stance": "supports", "line": source[4:], "tradition": False,
            "quote": None, "resolution": None, **extra}


def _state(start, end, status="unknown", as_of=None) -> dict:
    return {"from": start, "to": end} | ({"to_status": status, "as_of": as_of} if end is None else {})


def _claim(n: str, subject: str, predicate: str, obj, when: dict | None = None, **extra) -> dict:
    key = "value" if predicate == "NAMED" else "object"
    return {"id": f"clm:{n}", "subject": subject, "predicate": predicate, key: obj, **(when or {}), "attrs": {}, "bounds": [],
            "evidence": [_ev()], "certainty": "medium", "status": "draft", "review": None, "note": None, **extra}


def _reviewed(c: dict, **extra) -> dict:
    c.update(extra, status="reviewed")
    c["review"] = {"author": "kurator-1", "reviewer": "kurator-2", "date": "2026-12-28", "digest": digest(c)}
    return c


def _docs() -> dict:
    """Invented fixture data, not history."""
    source = {"citation": "Tes", "edition": None, "url": None, "perspective": None, "accessed": "2026-12-28"}
    return {
        "sources": {"sources": [{"id": f"src:{i}", "kind": k, **source}
                                for i, k in (("buku", "academic"), ("arsip", "primary"), ("wiki", "wiki"))]},
        "entities": {"entities": [
            {"id": i, "kind": k, "label": i, "external_ids": {}, "note": None}
            for i, k in (("per:a", "person"), ("per:b", "person"), ("plc:kota", "place"), ("plc:desa", "place"),
                         ("evt:perang", "event"), ("trt:janji", "treaty"), ("act:voc", "actor"))
        ]},
        "claims": {"claims": [
            _claim("perang", "evt:perang", "HAPPENED", None, _state(_y(1700), _y(1705))),
            _claim("janji-16", "trt:janji", "HAPPENED", "plc:kota", {"on": _r("1705-03-16")}),
            _claim("janji-17", "trt:janji", "HAPPENED", "plc:kota", {"on": _r("1705-03-17")}),
            _claim("sebab", "clm:perang", "LED_TO", "clm:janji-17", attrs={"mechanism": "lelah"}),
            _claim("kuasa-a", "per:a", "RULED", "pol:x", _state(_r("1700-01-01"), _r("1705-01-01"))),
            _claim("takhta-b", "per:b", "CLAIMED_THRONE", "pol:x", _state(_y(1700), None)),
            _claim("sikap", "act:voc", "POSITION_ON", "clm:takhta-b", {"on": _y(1701)}, attrs={"position": "rejects"}),
            _claim("nama", "per:a", "NAMED", "Sultan", _state(None, None), attrs={"kind": "title", "lang": "id"}),
            _claim("lawan", "per:a", "FOUGHT_AGAINST", "per:b", _state(_y(1700), _y(1704))),
            _claim("pecah", "pol:x", "SPLIT_INTO", "pol:y", {"on": _y(1705)}, attrs={"event": "trt:janji"},
                   bounds=[{"polity": "pol:y", "edge": "start"}]),
            _claim("ttd", "per:b", "SIGNED", "trt:janji", {"on": _r("1705-03-17")}, attrs={"on_behalf_of": "act:voc"}),
            _claim("ibu", "per:a", "CHILD_OF", "per:b", attrs={"parent": "mother"}),
        ]},
        "conflicts": {"conflicts": [{
            "id": "cf:janji-tanggal", "target": "trt:janji HAPPENED", "aspect": "date",
            "claims": ["clm:janji-16", "clm:janji-17"], "chosen": "clm:janji-17",
            "reason": "clm:janji-16 hanya dari catatan kemudian", "incompatible_with": [],
        }]},
        "gaps": {"gaps": [{
            "id": "gap:ibu-b", "target": "per:b", "aspect": "CHILD_OF:mother", "from": 1700, "to": 1705,
            "searched": [{"source": "src:buku", "part": "hlm. 1", "result": "none"}], "status": "open", "note": None,
        }]},
        "thread": {
            "id": "thr:x", "title": "X", "from": 1700, "to": 1710, "status": "draft",
            "branches": [{"id": "br:y", "polity": "pol:y"}],
            "steps": [
                {"id": "st:1", "title": "Perang", "branches": ["br:y"], "anchor": "clm:perang", "after": None, "order": 0,
                 "text": [{"text": "Perang.", "claims": ["clm:perang"]}, {"text": "Lalu:", "claims": [], "fact": False}],
                 "alternatives": []},
                {"id": "st:2", "title": "Janji", "branches": ["br:y"], "anchor": None, "after": "st:1", "order": 0,
                 "text": [{"text": "Janji.", "claims": ["clm:janji-17"]}], "alternatives": ["clm:janji-16"]},
            ],
        },
        "polities": {"polities": [{"id": "pol:x", "start": None, "end": None},
                                  {"id": "pol:y", "start": {"earliest": 1705, "latest": 1706}, "end": None}]},
    }


def _get(d: dict, n: str) -> dict:
    return next(c for c in d["claims"]["claims"] if c["id"] == f"clm:{n}")


def _add(d: dict, *claims: dict) -> None:
    d["claims"]["claims"] += claims


def _step(d: dict, i: int) -> dict:
    return d["thread"]["steps"][i]


def _conflict(d: dict) -> dict:
    return d["conflicts"]["conflicts"][0]


def _second_conflict(d: dict) -> None:
    _add(d, _claim("ttd-a", "per:a", "SIGNED", "trt:janji", {"on": _r("1705-03-16")}))
    d["conflicts"]["conflicts"].append({
        "id": "cf:ttd", "target": "trt:janji SIGNED", "aspect": "person", "claims": ["clm:ttd", "clm:ttd-a"],
        "chosen": "clm:ttd-a", "reason": "bukan clm:ttd", "incompatible_with": ["clm:janji-17"],
    })


def test_fixture_is_valid():
    assert validate(**_docs()) == ([], [])


BROKEN = {
    # 1. ids and references
    "duplicate id": (lambda d: _add(d, deepcopy(_get(d, "ibu"))), "duplicate id"),
    "wrong prefix": (lambda d: d["entities"]["entities"][0].update(kind="place"), "id prefix"),
    "unknown entity": (lambda d: _get(d, "ibu").update(object="per:tak-ada"), "unknown per:tak-ada"),
    "unknown polity": (lambda d: _get(d, "kuasa-a").update(object="pol:tak-ada"), "unknown pol:tak-ada"),
    "unknown source": (lambda d: _get(d, "ibu").update(evidence=[_ev("src:tak-ada")], certainty="low"), "unknown source"),
    "unknown attr id": (lambda d: _get(d, "pecah")["attrs"].update(event="trt:lain"), "unknown trt:lain"),
    # 2. contract
    "unknown predicate": (lambda d: _get(d, "ibu").update(predicate="PART_OF"), "invalid 'predicate'"),
    "subject kind": (lambda d: _get(d, "ttd").update(subject="act:voc"), "invalid 'subject'"),
    "object kind": (lambda d: _get(d, "kuasa-a").update(object="act:voc"), "invalid 'object'"),
    "null object": (lambda d: _get(d, "kuasa-a").update(object=None), "invalid 'object'"),
    "object and value": (lambda d: _get(d, "kuasa-a").update(value="x"), "unknown field 'value'"),
    "missing object": (lambda d: _get(d, "perang").pop("object"), "missing 'object'"),
    "wrong time pattern": (lambda d: _get(d, "kuasa-a").update(on=_y(1700)), "unknown field 'on'"),
    "null on": (lambda d: _get(d, "ttd").update(on=None), "invalid 'on'"),
    "required attr": (lambda d: _get(d, "sikap").update(attrs={}), "missing 'position'"),
    "unknown attr": (lambda d: _get(d, "ttd")["attrs"].update(proxy="per:a"), "unknown field 'proxy'"),
    "enum": (lambda d: _get(d, "sikap").update(attrs={"position": "maybe"}), "invalid 'position'"),
    "attr id kind": (lambda d: _get(d, "pecah")["attrs"].update(event="per:a"), "invalid 'event'"),
    "symmetric order": (lambda d: _get(d, "lawan").update(subject="per:b", object="per:a"), "symmetric"),
    "repeated fact": (lambda d: _add(d, {**deepcopy(_get(d, "ibu")), "id": "clm:lain"}), "repeats clm:ibu"),
    "self relation": (lambda d: _get(d, "ibu").update(object="per:a"), "are the same"),
    "position target": (lambda d: _get(d, "sikap").update(object="clm:nama"), "POSITION_ON needs"),
    # 3. dates
    "bad date": (lambda d: _get(d, "ttd").update(on=_r("1705-02-30")), "invalid 'on'"),
    "reversed range": (lambda d: _get(d, "ttd").update(on=_r("1705-03-17", "1705-03-16")), "earliest > latest"),
    "no date pair": (lambda d: _get(d, "kuasa-a").update(_state(_r("1705-01-01"), _r("1705-01-01"))), "no start date"),
    "no to_status": (lambda d: _get(d, "takhta-b").pop("to_status"), "missing 'to_status'"),
    "ongoing without as_of": (lambda d: _get(d, "takhta-b").update(to_status="ongoing"), "invalid 'as_of'"),
    "unknown with as_of": (lambda d: _get(d, "takhta-b").update(as_of="1702-01-01"), "invalid 'as_of'"),
    "as_of too early": (lambda d: _get(d, "takhta-b").update(to_status="ongoing", as_of="1699-01-01"), "as_of is before"),
    # 4. evidence
    "no support": (lambda d: _get(d, "ibu").update(evidence=[_ev(stance="contradicts")], certainty="low"), "no supporting"),
    "no locator": (lambda d: _get(d, "ibu").update(evidence=[_ev(locator="")]), "invalid 'evidence'"),
    "no line": (lambda d: _get(d, "ibu").update(evidence=[_ev(line=None)]), "invalid 'evidence'"),
    "long quote": (lambda d: _get(d, "ibu").update(evidence=[_ev(quote="x" * 201)]), "invalid 'evidence'"),
    "wiki above low": (lambda d: _get(d, "ibu").update(evidence=[_ev("src:wiki")]), "limit 'low'"),
    "tradition above low": (lambda d: _get(d, "ibu").update(evidence=[_ev(tradition=True)]), "limit 'low'"),
    "one line above medium": (lambda d: _reviewed(_get(d, "ibu"), certainty="high"), "limit 'medium'"),
    "same line twice": (
        lambda d: _reviewed(_get(d, "ibu"), certainty="high", evidence=[_ev(), _ev("src:arsip", line="buku")]), "limit 'medium'"),
    "denied above medium": (
        lambda d: _reviewed(_get(d, "ibu"), certainty="high", evidence=[_ev(), _ev("src:arsip"), _ev(stance="contradicts")]),
        "limit 'medium'"),
    "disputed above medium": (
        lambda d: _reviewed(_get(d, "janji-17"), certainty="high", evidence=[_ev(), _ev("src:arsip")]), "limit 'medium'"),
    # 5. review
    "no review": (lambda d: _get(d, "ibu").update(status="reviewed"), "needs a review"),
    "own review": (lambda d: _reviewed(_get(d, "ibu"))["review"].update(reviewer="kurator-1"), "must differ"),
    "edited after review": (lambda d: _reviewed(_get(d, "ibu")).update(note="baru"), "changed after review"),
    "draft with review": (lambda d: _reviewed(_get(d, "ibu")).update(status="draft"), "draft cannot"),
    "withdrawn without reason": (lambda d: _get(d, "ibu").update(status="withdrawn"), "needs a reason"),
    # 6. conflicts
    "one member": (lambda d: _conflict(d).update(claims=["clm:janji-17"]), "invalid 'claims'"),
    "one active member": (lambda d: _get(d, "janji-16").update(status="withdrawn", note="salah"), "two different active"),
    "chosen outside": (lambda d: _conflict(d).update(chosen="clm:perang"), "active member"),
    "no comparison": (lambda d: _conflict(d).update(reason="lebih baik"), "reason must name"),
    "other subject": (lambda d: _conflict(d).update(target="evt:perang HAPPENED"), "is not about"),
    "unknown member": (lambda d: _conflict(d)["claims"].append("clm:tak-ada"), "unknown clm:tak-ada"),
    "incompatible choices": (_second_conflict, "cannot hold together"),
    # 7. causes
    "cause from wiki": (lambda d: _get(d, "sebab").update(evidence=[_ev("src:wiki")], certainty="low"), "primary or academic"),
    "cause without mechanism": (lambda d: _get(d, "sebab").update(attrs={}), "missing 'mechanism'"),
    "causal loop": (lambda d: _add(d, _claim("balik", "clm:janji-17", "LED_TO", "clm:perang", attrs={"mechanism": "x"})), "loop"),
    "effect before cause": (lambda d: _get(d, "janji-17").update(on=_y(1699)), "ends before its cause"),
    "undated cause": (lambda d: _get(d, "sebab").update(subject="clm:ibu"), "LED_TO needs two"),
    # 8. gaps
    "gap target": (lambda d: d["gaps"]["gaps"][0].update(target="per:tak-ada"), "unknown per:tak-ada"),
    "gap window": (lambda d: d["gaps"]["gaps"][0].update({"from": 1800}), "from > to"),
    "gap without search": (lambda d: d["gaps"]["gaps"][0].update(searched=[]), "invalid 'searched'"),
    "gap never read": (lambda d: d["gaps"]["gaps"][0]["searched"][0].update(result="unreadable"), "actually read"),
    "gap source": (lambda d: d["gaps"]["gaps"][0]["searched"][0].update(source="src:tak-ada"), "unknown source"),
    # 9. thread
    "anchor and after": (lambda d: _step(d, 1).update(anchor="clm:janji-17"), "either anchor or after"),
    "anchor not used": (lambda d: _step(d, 0).update(anchor="clm:kuasa-a"), "used in the text"),
    "anchor without start": (
        lambda d: _step(d, 0).update(anchor="clm:nama", text=[{"text": "x", "claims": ["clm:nama"]}]), "no known start"),
    "after loop": (lambda d: _step(d, 0).update(anchor=None, after="st:2"), "'after' forms a loop"),
    "unknown step": (lambda d: _step(d, 1).update(after="st:9"), "unknown step"),
    "unknown branch": (lambda d: _step(d, 0).update(branches=["br:z"]), "unknown branch"),
    "text without claim": (lambda d: _step(d, 0)["text"][0].update(claims=[]), "invalid 'text'"),
    "step without claim": (lambda d: _step(d, 1).update(text=[{"text": "x", "claims": [], "fact": False}]), "at least one claim"),
    "hidden alternative": (lambda d: _step(d, 1).update(alternatives=[]), "alternatives must list clm:janji-16"),
    "withdrawn in text": (lambda d: _get(d, "perang").update(status="withdrawn", note="salah"), "not an active claim"),
    "published draft": (lambda d: d["thread"].update(status="published"), "is not reviewed"),
    # 10. registry
    "outside registry": (lambda d: _get(d, "pecah").update(on=_y(1710)), "does not overlap the registry"),
    "capital as bound": (
        lambda d: _add(d, _claim("pusat", "pol:y", "CAPITAL_AT", "plc:kota", _state(_y(1705), None),
                                 bounds=[{"polity": "pol:y", "edge": "start"}])), "cannot mark"),
}


@pytest.mark.parametrize("name", BROKEN)
def test_broken_rule_is_reported(name):
    docs = _docs()
    change, expected = BROKEN[name]
    change(docs)
    errors, _ = validate(**docs)
    assert any(expected in e for e in errors), errors


WARNED = {
    "two rulers": (lambda d: _add(d, _claim("kuasa-b", "per:b", "RULED", "pol:x", _state(_r("1702-01-01"), _r("1703-01-01")))),
                   "two rulers"),
    "two capitals": (lambda d: _add(d, *(_claim(p, "pol:x", "CAPITAL_AT", f"plc:{p}", _state(_y(1700), _y(1704)))
                                         for p in ("kota", "desa"))), "two capitals"),
    "ally and enemy": (lambda d: _add(d, _claim("kawan", "per:a", "ALLIED_WITH", "per:b", _state(_y(1700), _y(1704)))),
                       "allies and enemies"),
    "before birth": (lambda d: _add(d, _claim("lahir", "per:a", "BORN", None, {"on": _y(1701, 1702)})),
                     "clm:kuasa-a): begins before per:a was born"),
    "after death": (lambda d: _add(d, _claim("wafat", "per:a", "DIED", None, {"on": _y(1702)})),
                    "clm:kuasa-a): goes on after per:a died"),
    "unclear cause": (lambda d: _get(d, "perang").update(_state(_y(1700, 1705), None)), "cause came first"),
}


@pytest.mark.parametrize("name", WARNED)
def test_warning_does_not_fail(name):
    docs = _docs()
    change, expected = WARNED[name]
    change(docs)
    errors, warnings = validate(**docs)
    assert errors == []
    assert any(expected in w for w in warnings), warnings


def test_disputed_rulers_are_not_warned_about():
    docs = _docs()
    WARNED["two rulers"][0](docs)
    docs["conflicts"]["conflicts"].append({
        "id": "cf:penguasa", "target": "pol:x RULED", "aspect": "person", "claims": ["clm:kuasa-a", "clm:kuasa-b"],
        "chosen": "clm:kuasa-a", "reason": "bukan clm:kuasa-b", "incompatible_with": []})
    assert validate(**docs) == ([], [])


def test_declared_incompatible_pair_is_not_warned_about():
    docs = _docs()
    WARNED["two capitals"][0](docs)
    _add(docs, _claim("desa-akhir", "pol:x", "CAPITAL_AT", "plc:desa", _state(_y(1706), _y(1708))))
    docs["conflicts"]["conflicts"].append({
        "id": "cf:desa", "target": "pol:x CAPITAL_AT", "aspect": "date", "claims": ["clm:desa", "clm:desa-akhir"],
        "chosen": "clm:desa-akhir", "reason": "bukan clm:desa", "incompatible_with": []})
    assert any("two capitals" in w for w in validate(**docs)[1])
    docs["conflicts"]["conflicts"].append({
        "id": "cf:kota", "target": "pol:x CAPITAL_AT", "aspect": "date", "claims": ["clm:kota", "clm:desa-akhir"],
        "chosen": "clm:kota", "reason": "bukan clm:desa-akhir", "incompatible_with": ["clm:desa"]})
    assert validate(**docs) == ([], [])


def test_losing_version_outside_registry_only_warns():
    docs = _docs()
    _add(docs, _claim("lanjut", "pol:x", "SUCCEEDED_BY", "pol:y", {"on": _y(1690)}, bounds=[{"polity": "pol:y", "edge": "start"}]))
    docs["conflicts"]["conflicts"].append({
        "id": "cf:awal-y", "target": "pol:y start", "aspect": "date", "claims": ["clm:pecah", "clm:lanjut"],
        "chosen": "clm:pecah", "reason": "bukan clm:lanjut", "incompatible_with": []})
    errors, warnings = validate(**docs)
    assert errors == []
    assert any("clm:lanjut): does not overlap" in w for w in warnings)


def test_high_and_published_are_possible():
    docs = _docs()
    _reviewed(_get(docs, "ibu"), certainty="high",
              evidence=[_ev(), _ev("src:arsip"), _ev(stance="contradicts", resolution="salah baca")])
    for c in docs["claims"]["claims"]:
        _reviewed(c)
    docs["thread"]["status"] = "published"
    assert validate(**docs)[0] == []


# --- dates: the table "Kasus uji wajib" ---

def _d(n: int) -> str:
    return f"1700-01-{n:02d}"


def _span(a, b, **kw) -> dict:
    return _state(a and _r(*map(_d, a)), b and _r(*map(_d, b)), **kw)


@pytest.mark.parametrize("claim, expected", [
    (_span((1, 1), (13, 13)), {12: "certain", 13: "no"}),
    (_span((13, 13), (20, 20)), {12: "no", 13: "certain"}),
    ({"on": _r(_d(13))}, {12: "no", 13: "certain", 14: "no"}),
    ({"on": _r(_d(13), _d(14))}, {12: "no", 13: "possible", 14: "possible", 15: "no"}),
    (_span((10, 15), (12, 18)), {9: "no", **dict.fromkeys(range(10, 18), "possible"), 18: "no"}),
    (_span((10, 15), (12, 15)), {14: "possible", 15: "no"}),
    (_span((10, 11), (14, 16)), {9: "no", 10: "possible", 11: "certain", 13: "certain", 14: "possible", 15: "possible", 16: "no"}),
    (_span(None, (14, 14)), {13: "possible", 14: "no"}),
    (_span((10, 10), None, status="ongoing", as_of=_d(15)), {9: "no", 10: "certain", 15: "certain", 16: "possible"}),
    (_span(None, None, status="ongoing", as_of=_d(15)), {14: "possible", 15: "certain", 16: "possible"}),
    (_span((10, 10), None), {9: "no", 10: "possible", 16: "possible"}),
])
def test_holds_on(claim, expected):
    assert {day: holds_on(claim, _d(day)) for day in expected} == expected


def test_holds_on_matches_every_date_pair():
    """The two-line formula must agree with trying all (start, end) pairs."""
    for a, b, c, d in product(range(1, 6), repeat=4):
        pairs = [(s, e) for s in range(a, b + 1) for e in range(c, d + 1) if s < e]
        if a > b or c > d or not pairs:
            continue
        for day in range(1, 8):
            hits = [s <= day < e for s, e in pairs]
            expected = "certain" if all(hits) else "possible" if any(hits) else "no"
            assert holds_on(_span((a, b), (c, d)), _d(day)) == expected


def test_across_versions():
    versions = [{"on": _r(_d(16))}, {"on": _r(_d(17))}]
    assert [across_versions([holds_on(v, _d(day)) for v in versions]) for day in (15, 16, 17)] == ["no", "possible", "possible"]


# --- files ---

def test_main(tmp_path, capsys):
    docs = _docs()
    dump(tmp_path / "registry" / "polities.json", docs.pop("polities"))
    dump(tmp_path / "sources.json", docs.pop("sources"))
    for name, doc in docs.items():
        dump(tmp_path / "mataram" / f"{name}.json", doc)
    args = ["--dir", str(tmp_path), "--registry", str(tmp_path / "registry")]
    assert main(args) == 0
    (tmp_path / "mataram" / "thread.json").unlink()
    assert main(args) == 0
    (tmp_path / "mataram" / "gaps.json").unlink()
    assert main(args) == 1
    assert "gaps.json" in capsys.readouterr().err


def test_repository_claims_are_valid():
    assert main(["--dir", str(DEFAULT_DIR)]) == 0
