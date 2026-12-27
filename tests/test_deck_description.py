import pytest
from fastapi.testclient import TestClient

from scrybinder import decks
from scrybinder.api import create_app


def test_stored_stripped_and_duplicated(db):
    d = decks.create(db, "D", description="  Tokens \n")
    assert decks.get(db, d)["description"] == "Tokens"
    decks.update(db, d, description="\n Sacrifice loop.\n\nWins with drain.  ")
    text = "Sacrifice loop.\n\nWins with drain."
    assert decks.get(db, d)["description"] == text
    decks.update(db, d, name="E")  # a patch that does not name the description keeps it
    assert decks.get(db, decks.duplicate(db, d))["description"] == text
    decks.update(db, d, description="")
    assert decks.get(db, d)["description"] == ""


def test_refused(db):
    d = decks.create(db, "D", description="keep")
    decks.update(db, d, description="x" * 5000)
    decks.update(db, d, description="keep")
    for bad in ("x" * 5001, 5, ["a"], {"a": 1}, True):
        with pytest.raises(ValueError):
            decks.update(db, d, description=bad, name="Changed")
        with pytest.raises(ValueError):
            decks.create(db, "E", description=bad)
    assert [(x["name"], x["description"]) for x in decks.listing(db)] == [("D", "keep")]  # nothing was written


def test_api(db):
    c = TestClient(create_app(db, token="t", allowed_hosts={"testserver"}))
    c.get("/api/status?t=t")
    d = c.post("/api/decks", json={"name": "A", "description": " hi "}).json()["id"]
    assert c.get(f"/api/decks/{d}").json()["description"] == "hi"
    assert c.patch(f"/api/decks/{d}", json={"description": "a\nb"}).status_code == 200
    assert c.get(f"/api/decks/{d}").json()["description"] == "a\nb"
    r = c.patch(f"/api/decks/{d}", json={"description": "x" * 5001})
    assert r.status_code == 422 and "5000" in r.text
    assert c.patch(f"/api/decks/{d}", json={"description": 5}).status_code == 422
