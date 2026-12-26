"""A bulk import over an existing database writes only what changed, and ends with the same content as before."""
import json

from scrybinder import collection, scryfall

CARD = {"id": "r1", "oracle_id": "o-r1", "name": "Old Name", "set": "zzz", "collector_number": "1", "finishes": ["nonfoil"],
        "prices": {"eur": "1.00", "eur_foil": "2.00"}, "image_uris": {"normal": "n1"}, "illustration_id": "i1"}


def _import(db, tmp_path, *cards):
    f = tmp_path / "bulk.json"
    f.write_text(json.dumps(list(cards)), encoding="utf-8")
    scryfall.import_bulk(db, f)


def _row(db):
    return dict(db.execute("SELECT rowid, * FROM cards WHERE id='r1'").fetchone())


def _found(db, name):
    return [r[0] for r in db.execute("SELECT k.id FROM cards_fts f JOIN cards k ON k.rowid = f.rowid WHERE cards_fts MATCH ?", (collection._fts(name),))]


def test_reimport_updates_prices_and_other_fields(db, tmp_path):
    _import(db, tmp_path, CARD)
    first = _row(db)

    _import(db, tmp_path, CARD | {"prices": {"eur": "5.00", "eur_etched": "7.00"}})  # prices alone; one disappears
    r = _row(db)
    assert (r["eur"], r["sf_eur"], r["eur_foil"], r["sf_eur_foil"], r["eur_etched"]) == (5.0, 5.0, None, None, 7.0)
    assert r["rowid"] == first["rowid"] and r["name"] == "Old Name"

    _import(db, tmp_path, CARD | {"name": "New Name", "image_uris": {"normal": "n2"}, "illustration_id": "i2"})
    r = _row(db)
    assert (r["name"], r["image_normal"], r["eur"], r["eur_etched"]) == ("New Name", "n2", 1.0, None)
    assert _found(db, "new name") == ["r1"] and not _found(db, "old name")
    assert tuple(db.execute("SELECT illustration_id, image_normal FROM card_faces WHERE card_id='r1'").fetchone()) == ("i2", "n2")


def test_reimport_keeps_cards_gone_from_the_bulk_and_the_last_of_two_wins(db, tmp_path):
    _import(db, tmp_path, CARD)
    _import(db, tmp_path, CARD | {"id": "r2", "prices": {"eur": "3.00"}}, CARD | {"id": "r2", "prices": {"eur": "4.00"}})
    assert _row(db)["name"] == "Old Name"
    assert tuple(db.execute("SELECT eur, sf_eur FROM cards WHERE id='r2'").fetchone()) == (4.0, 4.0)
