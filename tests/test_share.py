import json

import httpx
import pytest
from fastapi.testclient import TestClient

from scrybinder import collection, decks, share, trades
from scrybinder.api import create_app

ID = "AbCdEfGhIjKl"


def _cards(db):
    return [r[0] for r in db.execute("SELECT id FROM cards WHERE id != 'dfc-1' ORDER BY id LIMIT 3")]


def _oracle(db, sid):
    return db.execute("SELECT oracle_id FROM cards WHERE id=?", (sid,)).fetchone()[0]


class Worker:
    """A stand-in for the share Worker: keeps what it is sent."""

    def __init__(self):
        self.store, self.requests = {}, []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.method == "POST":
            self.store[ID] = json.loads(request.content)
            return httpx.Response(200, json={"id": ID, "delete_token": "secret", "expires": "2099-01-01T00:00:00Z"})
        if request.method == "GET":
            doc = self.store.get(request.url.path.rsplit("/", 1)[1])
            return httpx.Response(200, json=doc) if doc else httpx.Response(404, json={"error": "gone"})
        if request.method == "PUT":
            if request.headers.get("x-delete-token") != "secret":
                return httpx.Response(403, json={"error": "wrong delete token"})
            self.store[request.url.path.rsplit("/", 1)[1]] = json.loads(request.content)
            return httpx.Response(200, json={"id": ID, "expires": "2099-02-01T00:00:00Z"})
        if request.method == "DELETE":
            if request.headers.get("x-delete-token") != "secret":
                return httpx.Response(403)
            self.store.pop(request.url.path.rsplit("/", 1)[1], None)
            return httpx.Response(200, json={"ok": True})
        return httpx.Response(404)


@pytest.fixture
def worker(monkeypatch):
    w = Worker()
    monkeypatch.setattr(share, "SHARE_API", "https://w.example")
    monkeypatch.setattr(share, "SHARE_VIEWER", "https://v.example/share")
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(w))
    return w


def _deck(db):
    a, b, c = _cards(db)
    d = decks.create(db, "Test deck", "commander")
    decks.add_card(db, d, _oracle(db, a), 1, "commander", a)
    decks.add_card(db, d, _oracle(db, b), 3, "main", b, finish="foil")
    decks.add_card(db, d, _oracle(db, c), 1, "maybe", c)
    return d, (a, b, c)


def test_deck_document_has_boards_prices_only_when_asked(db):
    d, (a, b, c) = _deck(db)
    doc = share.deck_doc(db, d)
    assert [s["name"] for s in doc["sections"]] == ["Commander", "Main", "Maybeboard"]  # empty sideboard is left out
    main = doc["sections"][1]["cards"][0]
    assert (main["id"], main["qty"], main["finish"]) == (b, 3, "foil") and "price" not in main
    assert doc["meta"] == {"format": "commander"} and not doc["prices"]
    priced = share.deck_doc(db, d, prices=True)
    assert priced["sections"][1]["cards"][0]["price"] == 3.0  # the foil price of the fixture card


def test_trade_document_never_carries_who_cash_or_note(db):
    a, b, _ = _cards(db)
    row = collection.add(db, scryfall_id=a)
    t = trades.create(db, "Secret Rui", "private note", 12.5)
    trades.add_out(db, t, row)
    trades.add_in(db, t, b, 2)
    doc = share.trade_doc(db, t, prices=True)
    text = json.dumps(doc)
    assert "Secret Rui" not in text and "private note" not in text and "12.5" not in text
    assert [s["name"] for s in doc["sections"]] == ["Giving", "Getting"]
    assert doc["sections"][1]["cards"][0]["qty"] == 2 and doc["sections"][1]["cards"][0]["price"] == 1.5


def test_collection_document_merges_locations_and_never_sends_private_fields(db):
    a, b, _ = _cards(db)
    r1 = collection.add(db, scryfall_id=a, quantity=2, location="Box", purchase_price=9.99, notes="mine")
    r2 = collection.add(db, scryfall_id=a, quantity=1, location="Bin")
    collection.add(db, scryfall_id=b, proxy=1)
    doc = share.collection_doc(db, ids=[r1, r2, 999])
    cards = doc["sections"][0]["cards"]
    assert [(c["id"], c["qty"]) for c in cards] == [(a, 3)]  # merged, the proxy and the missing id left out
    text = json.dumps(doc)
    assert "9.99" not in text and "mine" not in text and "Box" not in text
    assert {c.get("loc") for c in share.collection_doc(db, ids=[r1, r2], locations=True)["sections"][0]["cards"]} == {"Box", "Bin"}
    assert share.collection_doc(db, filters={"location": ["Bin"]})["sections"][0]["cards"][0]["qty"] == 1
    with pytest.raises(ValueError, match="nothing to share"):
        share.collection_doc(db, ids=[])


def test_too_many_lines_is_refused(db, monkeypatch):
    a, b, _ = _cards(db)
    monkeypatch.setattr(share, "MAX_LINES", 1)
    ids = [collection.add(db, scryfall_id=a), collection.add(db, scryfall_id=b)]
    with pytest.raises(ValueError, match="too many"):
        share.collection_doc(db, ids=ids)


def test_parse_rejects_bad_documents():
    ok = {"format": "scrybinder-share", "v": 1, "kind": "deck", "title": "t", "sections": [{"name": "Main", "cards": [{"id": "x", "qty": 1}]}]}
    assert share.parse(ok)["sections"][0]["cards"][0]["qty"] == 1
    for bad in (None, {}, {**ok, "v": 2}, {**ok, "kind": "x"}, {**ok, "sections": []},
                {**ok, "sections": [{"cards": [{"id": "x", "qty": 0}]}]}, {**ok, "sections": [{"cards": [{"id": "x", "qty": 1, "finish": "gold"}]}]},
                {**ok, "sections": [{"cards": [{"id": 5, "qty": 1}]}]}, {**ok, "sections": [{"cards": [{"id": "x", "qty": 1, "price": -1}]}]}):
        with pytest.raises(ValueError):
            share.parse(bad)


def test_deck_round_trip_through_import(db):
    d, (a, b, c) = _deck(db)
    text = json.dumps(share.deck_doc(db, d))
    got = share.import_text(db, text)
    assert got["kind"] == "deck" and got["cards"] == 5 and got["skipped"] == []
    new = decks.get(db, got["deck_id"])
    assert new["format"] == "commander"
    assert {(c["board"], c["quantity"], c["finish"]) for c in new["cards"]} == {("commander", 1, None), ("main", 3, "foil"), ("maybe", 1, None)}


def test_collection_import_into_a_location_and_unknown_cards_skipped(db):
    a, b, _ = _cards(db)
    doc = {"format": "scrybinder-share", "v": 1, "kind": "collection", "title": "c", "sections": [{"cards": [
        {"id": a, "name": "A", "qty": 2, "finish": "foil", "cond": "LP"}, {"id": "no-such-card", "name": "Ghost", "qty": 1}]}]}
    got = share.import_text(db, json.dumps(doc), "From Rui")
    assert got["cards"] == 2 and got["skipped"] == ["Ghost"]
    row = db.execute("SELECT quantity, finish, condition, location FROM collection WHERE scryfall_id=?", (a,)).fetchone()
    assert tuple(row) == (2, "foil", "LP", "From Rui")
    with pytest.raises(ValueError, match="reserved"):
        share.import_text(db, json.dumps(doc), "Deck: X")
    doc["kind"] = "trade"
    with pytest.raises(ValueError, match="only for looking"):
        share.import_text(db, json.dumps(doc))
    with pytest.raises(ValueError, match="not JSON"):
        share.import_text(db, "just text")


def test_create_and_delete_a_link(db, worker):
    d, _ = _deck(db)
    got = share.create_link(db, share.deck_doc(db, d))
    assert got["url"] == "https://w.example/s/" + ID and got["cards"] == 5  # the Worker page: it carries the preview tags and sends people to the viewer
    assert worker.store[ID]["kind"] == "deck"
    assert "secret" not in json.dumps(share.listing(db))  # the delete token never leaves the app
    share.delete_link(db, ID)
    assert share.listing(db) == [] and ID not in worker.store
    assert worker.requests[-1].headers["x-delete-token"] == "secret"


def test_unreachable_worker_keeps_the_row(db, monkeypatch, worker):
    d, _ = _deck(db)
    share.create_link(db, share.deck_doc(db, d))

    def boom(request):
        raise httpx.ConnectError("down")
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(boom))
    with pytest.raises(share.Unreachable):
        share.delete_link(db, ID)
    assert len(share.listing(db)) == 1
    with pytest.raises(share.Unreachable):
        share.create_link(db, share.deck_doc(db, d))


def test_not_configured(db, monkeypatch):
    monkeypatch.setattr(share, "SHARE_API", "")
    monkeypatch.delenv("SCRYBINDER_SHARE_API", raising=False)
    d, _ = _deck(db)
    with pytest.raises(share.NotConfigured):
        share.create_link(db, share.deck_doc(db, d))


def test_share_routes(db, worker):
    c = TestClient(create_app(db, token="t", allowed_hosts={"testserver"}))
    c.get("/api/status?t=t")
    d, _ = _deck(db)
    pre = c.post("/api/share/preview", json={"kind": "deck", "deck_id": d}).json()
    assert (pre["lines"], pre["cards"]) == (3, 5)
    made = c.post("/api/share", json={"kind": "deck", "deck_id": d, "title": "Mine", "prices": True}).json()
    assert made["url"].endswith("/s/" + ID) and worker.store[ID]["title"] == "Mine"
    assert [s["id"] for s in c.get("/api/shares").json()] == [ID]
    assert c.post("/api/share", json={"kind": "nope"}).status_code == 422
    assert c.delete("/api/shares/" + ID).status_code == 200 and c.delete("/api/shares/" + ID).status_code == 404
    got = c.post("/api/import-share", content=json.dumps(share.deck_doc(db, d)))
    assert got.status_code == 200 and got.json()["cards"] == 5


def test_a_worker_answer_with_a_odd_id_is_refused(db, monkeypatch):
    monkeypatch.setattr(share, "SHARE_API", "https://w.example")
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(lambda r: httpx.Response(200, json={"id": "../../x", "delete_token": "t"})))
    d, _ = _deck(db)
    with pytest.raises(share.Unreachable, match="unexpected"):
        share.create_link(db, share.deck_doc(db, d))
    assert share.listing(db) == []


def test_card_search_sample_is_a_printing_with_an_image(db):
    a = db.execute("SELECT id FROM cards WHERE id != 'dfc-1' LIMIT 1").fetchone()[0]
    oid = db.execute("SELECT oracle_id FROM cards WHERE id=?", (a,)).fetchone()[0]
    row = dict(db.execute("SELECT * FROM cards WHERE id=?", (a,)).fetchone())
    row.update(id="newer-no-image", released_at="2030-01-01", image_normal=None, image_small=None)
    db.execute(f"INSERT INTO cards ({','.join(row)}) VALUES ({','.join('?' * len(row))})", list(row.values()))
    db.execute("INSERT INTO cards_fts(rowid, name) SELECT rowid, name FROM cards WHERE id='newer-no-image'")
    name = db.execute("SELECT name FROM cards WHERE id=?", (a,)).fetchone()[0]
    c = TestClient(create_app(db, token="t", allowed_hosts={"testserver"}))
    c.get("/api/status?t=t")
    hits = c.get("/api/cards/search", params={"q": name.split()[0]}).json()
    assert next(h for h in hits if h["oracle_id"] == oid)["sample_id"] == a  # not the newest printing, which has no picture


def test_trade_cash_goes_only_when_asked(db):
    from scrybinder import trades as tr
    a, b, _ = _cards(db)
    t = tr.create(db, "Secret Rui", "note", -5.5)  # the sender paid 5.50
    tr.add_in(db, t, b, 1)
    assert "meta" not in share.trade_doc(db, t)
    doc = share.trade_doc(db, t, prices=True, cash=True)
    assert doc["meta"] == {"cash": -5.5} and "Secret Rui" not in json.dumps(doc)
    assert share.parse(doc)["meta"] == {"cash": -5.5}
    deck_like = {**doc, "kind": "list"}
    assert "meta" not in share.parse(deck_like)  # only a trade carries cash
    assert share.build(db, {"kind": "trade", "trade_id": t, "cash": True})["meta"]["cash"] == -5.5


def test_update_a_link_keeps_the_address_and_sends_the_new_cards(db, worker):
    a, b, c = _cards(db)
    d, _ = _deck(db)
    spec = {"kind": "deck", "deck_id": d, "title": "Mine", "prices": False}
    first = share.create_link(db, share.build(db, spec), spec)
    assert share.existing(db, {"kind": "deck", "deck_id": d})["id"] == ID
    assert share.listing(db)[0]["can_update"] is True and "spec" not in share.listing(db)[0]
    decks.add_card(db, d, _oracle(db, c), 2, "side", c)  # the deck changes after the link was made
    got = share.update_link(db, ID, {"prices": True, "kind": "trade", "deck_id": 999})  # a new option is used, another source is not
    assert got["url"] == first["url"] and got["cards"] == 7
    assert worker.store[ID]["prices"] is True and any(s["name"] == "Sideboard" for s in worker.store[ID]["sections"])
    assert share.listing(db)[0]["expires_at"] == "2099-02-01T00:00:00Z"
    assert [r.method for r in worker.requests][-1] == "PUT"


def test_a_link_without_its_spec_or_that_was_deleted_cannot_be_updated(db, worker):
    d, _ = _deck(db)
    share.create_link(db, share.deck_doc(db, d))  # made without a spec (an older version)
    assert share.listing(db)[0]["can_update"] is False
    with pytest.raises(ValueError, match="older version"):
        share.update_link(db, ID)
    db.execute("UPDATE shares SET spec=?, ref=? WHERE id=?", (json.dumps({"kind": "deck", "deck_id": d}), f"deck:{d}", ID))
    db.execute("UPDATE shares SET delete_token='wrong' WHERE id=?", (ID,))
    with pytest.raises(ValueError, match="wrong delete token"):
        share.update_link(db, ID)
    with pytest.raises(KeyError):
        share.update_link(db, "nope")


def test_update_route_and_existing_in_the_preview(db, worker):
    c = TestClient(create_app(db, token="t", allowed_hosts={"testserver"}))
    c.get("/api/status?t=t")
    d, _ = _deck(db)
    assert c.post("/api/share/preview", json={"kind": "deck", "deck_id": d}).json()["existing"] is None
    c.post("/api/share", json={"kind": "deck", "deck_id": d})
    assert c.post("/api/share/preview", json={"kind": "deck", "deck_id": d}).json()["existing"]["id"] == ID
    assert c.put(f"/api/shares/{ID}", json={"note": "now with a note"}).status_code == 200
    assert worker.store[ID]["note"] == "now with a note"
    assert c.put("/api/shares/nope", json={}).status_code == 404


def test_lines_carry_what_the_viewer_groups_and_sorts_by(db):
    a, _, _ = _cards(db)
    db.execute("UPDATE oracle_cards SET type_line='Legendary Creature — Human', cmc=3, colors='[\"W\",\"B\"]' WHERE oracle_id=?", (_oracle(db, a),))
    db.execute("UPDATE cards SET rarity='rare' WHERE id=?", (a,))
    row = collection.add(db, scryfall_id=a)
    line = share.collection_doc(db, ids=[row])["sections"][0]["cards"][0]
    assert (line["ty"], line["mv"], line["co"], line["ra"]) == ("Legendary Creature — Human", 3, "WB", "rare")
    kept = share.parse({"format": "scrybinder-share", "v": 1, "kind": "collection", "sections": [{"cards": [{**line, "co": "X!", "ra": "godly", "mv": -4, "ty": "x" * 200}]}]})
    c = kept["sections"][0]["cards"][0]
    assert "co" not in c and "ra" not in c and "mv" not in c and len(c["ty"]) == 80  # bad values are dropped, a long type is cut
    ok = share.parse({"format": "scrybinder-share", "v": 1, "kind": "collection", "sections": [{"cards": [line]}]})["sections"][0]["cards"][0]
    assert (ok["ty"], ok["mv"], ok["co"], ok["ra"]) == ("Legendary Creature — Human", 3, "WB", "rare")


def test_import_from_a_link(db, worker):
    d, _ = _deck(db)
    share.create_link(db, share.deck_doc(db, d))
    got = share.import_text(db, share.fetch_link(f"https://v.example/share/?id={ID}"))  # the whole link
    assert got["kind"] == "deck" and got["cards"] == 5
    assert share.import_text(db, share.fetch_link("  " + ID + " "))["kind"] == "deck"  # or just the id
    assert share.import_text(db, share.fetch_link(f"https://w.example/s/{ID}"))["kind"] == "deck"  # or the address the app gives out
    assert worker.requests[-1].method == "GET" and str(worker.requests[-1].url) == "https://w.example/api/share/" + ID  # always the configured service
    for bad in ("", "hello", "https://evil.example/?id=short", f"https://evil.example/x?id={ID}extra"):
        with pytest.raises(ValueError, match="does not look like"):
            share.fetch_link(bad)
    with pytest.raises(ValueError, match="expired or was deleted"):
        share.fetch_link("https://v.example/?id=ZzZzZzZzZzZz")


def test_import_link_route_and_trades_are_only_for_looking(db, worker):
    a, b, _ = _cards(db)
    from scrybinder import trades as tr
    t = tr.create(db)
    tr.add_in(db, t, b, 1)
    share.create_link(db, share.trade_doc(db, t))
    c = TestClient(create_app(db, token="t", allowed_hosts={"testserver"}))
    c.get("/api/status?t=t")
    assert c.post("/api/import-share-link", json={"url": "?id=" + ID}).status_code == 422  # a trade cannot be imported
    d, _ = _deck(db)
    worker.store[ID] = share.deck_doc(db, d)
    ok = c.post("/api/import-share-link", json={"url": f"http://x/?id={ID}"})
    assert ok.status_code == 200 and ok.json()["cards"] == 5
    assert c.post("/api/import-share-link", json={"url": "nope"}).status_code == 422


def test_trade_document_carries_the_condition_unless_it_is_near_mint(db):
    a, b, _ = _cards(db)
    lp = collection.add(db, scryfall_id=a, condition="LP")
    nm = collection.add(db, scryfall_id=b)
    t = trades.create(db, "Rui")
    trades.add_out(db, t, lp)
    trades.add_out(db, t, nm)
    out = share.trade_doc(db, t)["sections"][0]["cards"]
    assert {c["id"]: c.get("cond") for c in out} == {a: "LP", b: None}


# --- replies on a shared list ---

def _two_lists(db):
    a, b, c = _cards(db)
    from scrybinder import lists
    mine, wants = lists.create(db, "Binder"), lists.create(db, "Wants")
    lists.add_items(db, mine, [{"scryfall_id": a, "quantity": 2}, {"scryfall_id": b, "quantity": 1}])
    lists.add_items(db, wants, [{"scryfall_id": c, "quantity": 1}])
    return mine, wants, (a, b, c)


def test_list_document_says_which_cards_people_can_reply_to(db):
    mine, wants, (a, b, c) = _two_lists(db)
    asks = lambda spec: [(s["name"], s.get("ask")) for s in share.build(db, {"kind": "list", "list_id": mine, **spec})["sections"]]
    assert asks({}) == [("Cards", None)]
    assert asks({"replies": "offer"}) == [("Cards", "want")]
    assert asks({"replies": "offer", "wants_list_id": wants}) == [("Cards", "want"), ("Wants", "have")]
    assert asks({"replies": "looking", "wants_list_id": wants}) == [("Cards", "have")]  # a wants list is only paired with cards on offer
    for bad in ({"replies": "yes"}, {"replies": "offer", "wants_list_id": mine}, {"replies": "offer", "wants_list_id": True}):
        with pytest.raises(ValueError):
            share.build(db, {"kind": "list", "list_id": mine, **bad})
    with pytest.raises(ValueError, match="no longer exists"):
        share.build(db, {"kind": "list", "list_id": mine, "replies": "offer", "wants_list_id": 999})


def test_ask_survives_parse_for_lists_only_and_import_skips_the_senders_wants(db):
    mine, wants, (a, b, c) = _two_lists(db)
    doc = share.build(db, {"kind": "list", "list_id": mine, "replies": "offer", "wants_list_id": wants})
    assert [s.get("ask") for s in share.parse(doc)["sections"]] == ["want", "have"]
    assert share.parse({**doc, "kind": "deck"})["sections"][0].get("ask") is None
    assert share.parse({**doc, "sections": [{**doc["sections"][0], "ask": "nope"}]})["sections"][0].get("ask") is None
    got = share.import_text(db, json.dumps(doc))
    assert got["cards"] == 3  # the two lines of the binder (2 + 1 cards), not the wanted card
    only = share.build(db, {"kind": "list", "list_id": wants, "replies": "looking"})
    assert share.import_text(db, json.dumps(only))["cards"] == 1  # a wants list on its own is imported as it is


class Replies:
    """A stand-in for the Worker's reply routes."""

    def __init__(self, items=None, doc=None):
        self.items, self.doc, self.seen = items or [], doc, []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.seen.append(request)
        path = request.url.raw_path.decode()
        if request.method == "POST" and path == "/api/share":
            return httpx.Response(200, json={"id": ID, "delete_token": "secret", "expires": "2099-01-01T00:00:00Z"})
        if request.method == "PUT":
            return httpx.Response(200, json={"id": ID, "expires": "2099-02-01T00:00:00Z"})
        if "/requests" in path and request.headers.get("x-delete-token") != "secret":
            return httpx.Response(403, json={"error": "wrong delete token"})
        if request.method == "GET" and path.endswith("/requests"):
            return httpx.Response(200, json={"requests": self.items})
        if request.method == "GET":
            return httpx.Response(200, json=self.doc)
        if request.method == "DELETE" and "/requests/" in path:
            return httpx.Response(200, json={"ok": True})
        return httpx.Response(404)


def test_the_owner_reads_and_removes_replies(db, monkeypatch):
    mine, wants, (a, b, c) = _two_lists(db)
    spec = {"kind": "list", "list_id": mine, "replies": "offer", "wants_list_id": wants}
    doc = share.build(db, spec)
    rid1, rid2 = f"0:{a}:" + "a" * 16, f"1:{c}:" + "b" * 16
    w = Replies([
        {"rid": rid1, "sec": 0, "card": a, "kind": "want", "name": "Ana", "contact": "ana#1", "offers": [c, 5], "at": "2026-12-01T10:00:00Z"},
        {"rid": rid2, "sec": 1, "card": c, "kind": "have", "name": "Rui", "contact": "rui@x.pt", "offers": [], "at": "2026-12-02T10:00:00Z"},
        {"rid": "../x", "sec": 0, "card": a, "name": "bad"},  # a reply id that is not ours is ignored
    ], doc)
    monkeypatch.setattr(share, "SHARE_API", "https://w.example")
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(w))
    share.create_link(db, doc, spec)
    row = share.listing(db)[0]
    assert (row["replies"], row["ref"]) == (True, f"list:{mine}")
    got = share.replies(db, ID)
    assert [g["name"] for g in got] == ["Rui", "Ana"]  # newest first
    assert got[0]["section"] == "Wants" and got[1]["card_name"] == doc["sections"][0]["cards"][0]["name"]
    assert [o["id"] for o in got[1]["offers"]] == [c] and got[1]["offers"][0]["name"] == doc["sections"][1]["cards"][0]["name"]
    assert any(r.headers.get("x-delete-token") == "secret" for r in w.seen if r.url.path.endswith("/requests"))
    share.remove_reply(db, ID, rid2)
    assert w.seen[-1].method == "DELETE" and w.seen[-1].url.raw_path.decode() == f"/api/share/{ID}/requests/{rid2.replace(':', '%3A')}"
    for bad in ("", "nonsense", "0:a:b", "0:../x:" + "a" * 16):
        with pytest.raises(ValueError, match="not a reply"):
            share.remove_reply(db, ID, bad)
    with pytest.raises(KeyError):
        share.replies(db, "ZzZzZzZzZzZz")
    with pytest.raises(KeyError):
        share.remove_reply(db, "ZzZzZzZzZzZz", rid1)


def test_reply_errors_are_sentences_and_an_unreachable_service_is_reported(db, monkeypatch):
    mine, _, _ = _two_lists(db)
    spec = {"kind": "list", "list_id": mine, "replies": "offer"}
    w = Replies([], share.build(db, spec))
    monkeypatch.setattr(share, "SHARE_API", "https://w.example")
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(w))
    share.create_link(db, share.build(db, spec), spec)
    db.execute("UPDATE shares SET delete_token='wrong'")
    with pytest.raises(ValueError, match="wrong delete token"):
        share.replies(db, ID)
    def boom(request):
        raise httpx.ConnectError("down")
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(boom))
    with pytest.raises(share.Unreachable):
        share.replies(db, ID)
    with pytest.raises(share.Unreachable, match="not removed"):
        share.remove_reply(db, ID, f"0:abc:" + "a" * 16)


def test_updating_a_link_keeps_its_replies_unless_they_are_turned_off(db, monkeypatch):
    mine, wants, _ = _two_lists(db)
    spec = {"kind": "list", "list_id": mine, "replies": "offer", "wants_list_id": wants}
    w = Replies([], share.build(db, spec))
    monkeypatch.setattr(share, "SHARE_API", "https://w.example")
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(w))
    share.create_link(db, share.build(db, spec), spec)
    sent = lambda: [json.loads(r.content) for r in w.seen if r.method == "PUT"][-1]
    share.update_link(db, ID)
    assert [s.get("ask") for s in sent()["sections"]] == ["want", "have"]
    share.update_link(db, ID, {"replies": None})
    assert [s.get("ask") for s in sent()["sections"]] == [None] and share.listing(db)[0]["replies"] is False


def test_reply_routes(db, monkeypatch):
    mine, wants, _ = _two_lists(db)
    spec = {"kind": "list", "list_id": mine, "replies": "offer"}
    w = Replies([{"rid": "0:abc:" + "a" * 16, "sec": 0, "card": "abc", "kind": "want", "name": "Ana", "contact": "x", "offers": [], "at": "2026-12-01T00:00:00Z"}], share.build(db, spec))
    monkeypatch.setattr(share, "SHARE_API", "https://w.example")
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(w))
    c = TestClient(create_app(db, token="t", allowed_hosts={"testserver"}))
    c.get("/api/status?t=t")
    assert c.post("/api/share", json=spec).status_code == 200
    assert c.get("/api/shares").json()[0]["replies"] is True
    assert c.get(f"/api/shares/{ID}/requests").json()[0]["name"] == "Ana"
    assert c.delete(f"/api/shares/{ID}/requests/0:abc:{'a' * 16}").status_code == 200
    assert c.delete(f"/api/shares/{ID}/requests/nonsense").status_code == 422
    assert c.get("/api/shares/ZzZzZzZzZzZz/requests").status_code == 404


def test_a_wants_list_that_was_deleted_or_an_empty_list_is_a_sentence_not_a_crash(db):
    mine, wants, _ = _two_lists(db)
    from scrybinder import lists
    lists.delete(db, wants)
    with pytest.raises(ValueError, match="no longer exists"):
        share.build(db, {"kind": "list", "list_id": mine, "replies": "offer", "wants_list_id": wants})
    empty = lists.create(db, "Empty")
    with pytest.raises(ValueError, match="nothing to share"):
        share.build(db, {"kind": "list", "list_id": empty, "replies": "offer"})


def test_a_strange_answer_from_the_service_is_reported_not_a_crash(db, monkeypatch):
    mine, _, _ = _two_lists(db)
    spec = {"kind": "list", "list_id": mine, "replies": "offer"}
    w = Replies([], share.build(db, spec))
    monkeypatch.setattr(share, "SHARE_API", "https://w.example")
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(w))
    share.create_link(db, share.build(db, spec), spec)
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(lambda r: httpx.Response(200, text="<html>oops</html>")))
    with pytest.raises(share.Unreachable, match="unexpected"):
        share.replies(db, ID)
    monkeypatch.setattr(share, "TRANSPORT", httpx.MockTransport(lambda r: httpx.Response(200, json={"requests": "nope"})))
    with pytest.raises(share.Unreachable, match="unexpected"):
        share.replies(db, ID)
