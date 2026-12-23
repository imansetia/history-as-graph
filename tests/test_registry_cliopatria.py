"""Tests for hag.registry.extract_cliopatria (R1-03). Invented features, no download."""
import json
import zipfile

from hag.registry.extract_cliopatria import extract, main, read_features


def _feature(name, box, qid="", years=(1300, 1350), kind="POLITY"):
    w, s, e, n = box
    ring = [[w, s], [e, s], [e, n], [w, n], [w, s]]
    return {"type": "Feature", "properties": {"Name": name, "FromYear": years[0], "ToYear": years[1], "Type": kind,
            "Wikipedia": "", "Wikidata": qid}, "geometry": {"type": "MultiPolygon", "coordinates": [[ring]]}}


JAWA, EROPA = (106, -8, 112, -6), (0, 45, 10, 50)
FEATURES = [
    _feature("Dalam", JAWA, "Q1", (1351, 1400)),
    _feature("Dalam", EROPA, "Q1", (-3, 1350)),  # other phase of the same polity
    _feature("Dalam", JAWA, "Q2"),
    _feature("Imperium", (-60, -30, 100, 60)),  # one corner row only touches the box
    _feature("Jauh", EROPA),
    _feature("Kesultanan Benih", (-60, -30, 100, 60)),
    _feature("Dikenal", (-60, -30, 100, 60), "Q7"),
    _feature("Aruba", (-70, 12, -69, 13), "Q21203"),  # homonym of seed "Aru", far away
    _feature("Relasi", JAWA, kind="RELATION"),
]
for touching in (FEATURES[3], FEATURES[5], FEATURES[6]):
    touching["geometry"]["coordinates"].append([[[95, 5], [96, 5], [96, 6], [95, 5]]])


def test_extract_match_reasons_and_phases() -> None:
    items = {(i["name"], i["qid"]): i for i in extract(FEATURES, {"Q7", "Q21203"}, {"benih"})}
    assert {k: i["match"] for k, i in items.items()} == {
        ("Dalam", "Q1"): ["centroid"], ("Dalam", "Q2"): ["centroid"], ("Imperium", None): ["overlap"],
        ("Kesultanan Benih", None): ["name"], ("Dikenal", "Q7"): ["qid"],
    }
    # every phase is kept, in order, with 3 BCE as astronomical -2
    assert [(p["from"], p["to"]) for p in items["Dalam", "Q1"]["phases"]] == [(-2, 1350), (1351, 1400)]
    assert "geometry" not in json.dumps(list(items.values()))


def test_reader_and_checksum_guard(tmp_path) -> None:
    path = tmp_path / "x.zip"
    with zipfile.ZipFile(path, "w") as archive:
        rows = ",\n".join(json.dumps(f).replace('{"type": "Feature"', '{ "type": "Feature"', 1) for f in FEATURES)
        archive.writestr("cliopatria.geojson", '{\n"type": "FeatureCollection",\n"features": [\n' + rows + "\n]\n}\n")
    assert list(read_features(path)) == FEATURES
    assert main([str(path), "--dir", str(tmp_path)]) == 1  # not the pinned file
    assert not (tmp_path / "raw").exists()
