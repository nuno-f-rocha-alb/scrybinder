"""The deck builder's card filters on the collection: the list, the ids behind "Select all" (bulk delete) and the share link agree."""
import pytest
from fastapi.testclient import TestClient

from scrybinder import collection, share
from scrybinder.api import create_app
from test_oraclesearch import odb  # noqa: F401  (g1 Elves, r1 Bolt, gu Gold Wizard, art Sol_Ring, big Big Thing, tok a token with no oracle entry)

CASES = [  # filter, the printings it keeps
    (dict(text="draw card"), {"gu"}),
    (dict(type="legendary wizard"), {"gu"}),
    (dict(colors="G"), {"g1", "gu", "big"}),
    (dict(colors="gu"), {"gu"}),
    (dict(colors="C"), {"art"}),
    (dict(cmc_min="4"), {"gu", "big"}),
    (dict(cmc_max=1), {"g1", "r1", "art"}),
    (dict(cmc_min="4", cmc_max="4", colors="U", type="creature", text="draw"), {"gu"}),
    (dict(text="", colors="", type="", cmc_min="", cmc_max=None), {"g1", "r1", "gu", "art", "big", "tok"}),  # none set: the token stays
]


@pytest.fixture
def full(odb):
    for sid in ("g1", "r1", "gu", "art", "big", "tok"):
        collection.add(odb, scryfall_id=sid, location="Box")
    collection.add(odb, scryfall_id="g1", location="Bin", quantity=2)
    collection.add(odb, scryfall_id="gu", location="Bin")
    return odb


def _ids(res):
    return sorted(p["id"] for r in res["rows"] for p in r["places"])


@pytest.mark.parametrize("card,kept", CASES)
def test_each_filter_and_the_ids_match_the_list(full, card, kept):
    want = sorted(r[0] for r in full.execute("SELECT id, scryfall_id FROM collection") if r[1] in kept)
    assert sorted(collection.matching_ids(full, **card)) == want
    for group in collection.GROUPS:
        for sort in ("name", "cmc", "popularity"):
            res = collection.search(full, group=group, sort=sort, **card)
            assert _ids(res) == want and res["total_cards"] == len(want) + (1 if "g1" in kept else 0)  # the Bin's g1 row holds 2
            assert res["total_rows"] == (len(want) if group == "location" else len(kept))


def test_filters_combine_with_the_others(full):
    assert [r["scryfall_id"] for r in collection.search(full, location="Bin", colors="U")["rows"]] == ["gu"]
    assert collection.matching_ids(full, q="bolt", colors="G") == []


def test_sort_by_mana_value_and_popularity(full):
    order = lambda **k: [r["scryfall_id"] for r in collection.search(full, group="none", **k)["rows"]]
    assert order(sort="cmc") == ["r1", "g1", "art", "gu", "big", "tok"]  # by name inside a value; no oracle entry last
    assert order(sort="popularity") == ["r1", "g1", "tok", "big", "gu", "art"]  # EDHREC rank, then the unranked by name
    by_color = collection.search(full, group="color", sort="cmc")["rows"]  # a group that already joins the oracle cards
    assert [r["scryfall_id"] for r in by_color if r["group"] == "Green"] == ["g1", "big"]


def test_share_of_the_filtered_cards(full):
    cards = share.build(full, {"kind": "collection", "filters": {"colors": "G", "cmc_max": "4", "text": None}})["sections"][0]["cards"]
    assert {c["id"]: c["qty"] for c in cards} == {"g1": 3, "gu": 2}
    for bad in ({"colors": "X"}, {"colors": 1}, {"type": ["x"]}, {"cmc_min": "a"}, {"cmc_max": [1]}):
        with pytest.raises(ValueError):
            share.build(full, {"kind": "collection", "filters": bad})


def test_api_same_rows_and_422(full):
    c = TestClient(create_app(full, token="t", allowed_hosts={"testserver"}))
    c.get("/api/status?t=t")
    params = {"colors": "G", "type": "creature", "cmc_min": "1", "cmc_max": "4", "text": "", "location": "Bin"}
    listed = c.get("/api/collection", params={**params, "group": "name"}).json()
    ids = c.get("/api/collection/ids", params=params).json()["ids"]
    assert sorted(ids) == _ids(listed) and len(ids) == 2
    for bad in ({"colors": "X"}, {"colors": "CG"}, {"cmc_min": "a"}, {"cmc_max": "b"}):
        for url in ("/api/collection", "/api/collection/ids"):
            r = c.get(url, params=bad)
            assert r.status_code == 422 and r.json()["detail"], (url, bad)
        assert c.post("/api/share/preview", json={"kind": "collection", "filters": bad}).status_code == 422, bad


def test_set_missing_follows_the_card_filters(db):
    code = db.execute("SELECT set_code FROM cards WHERE digital=0 AND oracle_id IN (SELECT oracle_id FROM oracle_cards)").fetchone()[0]
    all_ids = {m["scryfall_id"] for m in collection.set_missing(db, code)["missing"]}
    assert all_ids
    assert collection.set_missing(db, code, type="zzz")["missing"] == []
    assert {m["scryfall_id"] for m in collection.set_missing(db, code, cmc_min="0")["missing"]} == all_ids
