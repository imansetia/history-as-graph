"""Tests for hag.registry.fetch_wikidata (R1-02). No network: SPARQL and API are faked."""
import urllib.error

import pytest

from hag.registry import fetch_wikidata as fw
from hag.registry.common import dump


@pytest.mark.parametrize("time, precision, expected", [
    ("+1300-00-00T00:00:00Z", 7, (1201, 1300)),
    ("+1301-00-00T00:00:00Z", 7, (1301, 1400)),
    ("-0044-03-15T00:00:00Z", 9, (-43, -43)),
    ("-0044-03-15T00:00:00Z", 11, (-43, -43)),
    ("-0044-00-00T00:00:00Z", 8, (-48, -39)),
    ("-0005-00-00T00:00:00Z", 8, (-8, 0)),
    ("-0100-00-00T00:00:00Z", 7, (-99, 0)),
    ("+1293-00-00T00:00:00Z", 9, (1293, 1293)),
    ("+1670-00-00T00:00:00Z", 8, (1670, 1679)),
    ("+1000-00-00T00:00:00Z", 6, None),
])
def test_to_years(time, precision, expected) -> None:
    assert fw.to_years(time, precision) == expected


def _claim(value, rank="normal"):
    return {"rank": rank, "mainsnak": {"datavalue": {"value": value}}}


def _entity(qid, classes=(), **claims):
    return {"id": qid, "labels": {"id": {"value": f"Nama {qid}"}}, "aliases": {"id": [{"value": "Lain"}]},
            "claims": {"P31": [_claim({"id": c}) for c in classes], **claims}}


def _years(*pairs):
    return [_claim({"time": f"+{y}-00-00T00:00:00Z", "precision": 9}, rank) for y, rank in pairs]


ENTITIES = {
    "Q10": _entity("Q10", ["Q417175"], P571=_years((1400, "normal"), (1300, "normal"), (1100, "deprecated")),
                   P576=_years((1500, "normal"), (1450, "preferred")),
                   P625=[_claim({"latitude": 5.1, "longitude": 97.2})]),
    "Q9": {**_entity("Q9"), "labels": {}},
    "Q8": _entity("Q8", ["Q515"]),
    "Q5000": _entity("Q5000", ["Q5"]),
    "Q7": {**_entity("Q10", ["Q417175"]), "redirects": {"from": "Q7", "to": "Q10"}},
}
SEEDS = [
    {"id": "seed:a", "kind": "polity", "name": "A", "variants": ["B"], "region": "jawa"},
    {"id": "group:x", "kind": "group", "name": "X", "variants": [], "region": "jawa"},
]


def _run(known=()):
    searched = []

    def sparql(query):
        qids = ["Q417175"] if "?item wdt:P279*" in query else ["Q10"]
        return [{"item": {"value": f"http://www.wikidata.org/entity/{q}"}} for q in qids]

    def api(params):
        if params["action"] == "wbsearchentities":
            searched.append((params["search"], params["language"]))
            return {"search": [{"id": q} for q in ("Q7", "Q8", "Q9", "Q5000")] if params["search"] == "B" else []}
        if params["props"] == "labels":  # second request, for items without an id/en label
            return {"entities": {q: {"id": q, "labels": {"jv": {"value": f"Jawa {q}"}}} for q in params["ids"].split("|")}}
        # Same order as the request; Q10 is asked together with Q7, which redirects to it.
        return {"entities": {q: ENTITIES[q] for q in sorted(params["ids"].split("|"), reverse=True)}}

    items, counts = fw.collect(SEEDS, sparql, api, known)
    return {i["qid"]: i for i in items}, counts, searched


def test_collect_merges_both_channels() -> None:
    items, counts, searched = _run()
    assert list(items) == ["Q8", "Q9", "Q10"]  # numeric order, human dropped
    assert counts == {"class": 1, "name": 3, "excluded": 1, "items": 3}
    assert items["Q10"]["found_by"] == ["class", "name:seed:a"]
    assert items["Q10"]["redirected_from"] == ["Q7"]
    assert (items["Q10"]["is_polity_class"], items["Q8"]["is_polity_class"], items["Q9"]["p31"]) == (True, False, [])
    assert items["Q9"]["labels"] == {"jv": "Jawa Q9"} and items["Q8"]["labels"] == {"id": "Nama Q8"}
    assert {n for n, _ in searched} == {"A", "Kerajaan A", "Kesultanan A", "B", "Kerajaan B", "Kesultanan B"}


def test_known_candidates_are_asked_again() -> None:
    items, _, _ = _run(known=["Q7"])
    assert items["Q10"]["redirected_from"] == ["Q7"] and "candidate" in items["Q10"]["found_by"]


def test_collect_dates_and_coordinates() -> None:
    item = _run()[0]["Q10"]
    assert item["start"] == {"time": "+1300-00-00T00:00:00Z", "precision": 9}  # earliest, deprecated ignored
    assert item["end"] == {"time": "+1450-00-00T00:00:00Z", "precision": 9}  # preferred rank wins
    assert item["coord"] == [97.2, 5.1]


def test_sparql_falls_back_to_wdqs() -> None:
    class Client:
        endpoint = None

        def query(self, _):
            if self.endpoint == fw.QLEVER_ENDPOINT:
                raise urllib.error.HTTPError("u", 500, "x", None, None)
            return [self.endpoint]

    assert fw._live_sparql(Client())("q") == [fw.WDQS_ENDPOINT]


def test_api_error_in_200_response_is_retried(monkeypatch) -> None:
    replies = [{"error": {"code": "cirrussearch-too-busy-error"}}, {"error": {"code": "ratelimited"}}, {"search": []}]
    client = type("C", (), {"_http_get_json": lambda self, *_: replies.pop(0)})()
    monkeypatch.setattr(fw.time, "sleep", lambda _: None)
    assert fw._live_api(client)({"action": "x"}) == {"search": []}


def test_dropped_connection_is_retried(monkeypatch) -> None:
    replies = [ConnectionResetError("putus"), {"search": []}]

    def get(*_):
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(fw.time, "sleep", lambda _: None)
    assert fw._live_api(type("C", (), {"_http_get_json": get})())({"action": "x"}) == {"search": []}


def test_failed_fetch_keeps_old_file(tmp_path, monkeypatch) -> None:
    dump(tmp_path / "seeds.json", {"seeds": SEEDS})
    dump(tmp_path / "candidates.json", {"candidates": []})
    old = tmp_path / "raw" / "wikidata.json"
    dump(old, {"old": True})
    before = old.read_bytes()

    def fail(*_):
        raise RuntimeError("putus")

    monkeypatch.setattr(fw, "collect", fail)
    assert fw.main(["--dir", str(tmp_path)]) == 1
    assert old.read_bytes() == before
