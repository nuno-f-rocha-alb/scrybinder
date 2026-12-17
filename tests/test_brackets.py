import pytest

from scrybinder import brackets as B

TIME_WARP = "Target player takes an extra turn after this one."
NEXUS = "Take an extra turn after this one. Exile Nexus of Fate."
WALK = "Take an extra turn after this one. Exile Walk the Aeons."
BEGIN_SKIP = "If a player would begin an extra turn, that player skips that turn instead."
REMINDER = "Whenever you take an extra turn, draw a card."  # a payoff that makes no extra turn (not intentional)


def card(name, gc=False, text="", board="main", qty=1):
    return {"name": name, "quantity": qty, "board": board, "oracle_text": text, "game_changer": gc}


def gcs(n):
    return [card(f"Game Changer {i}", gc=True) for i in range(n)]


def turns(n):
    return [card(f"Extra Turn {i}", text=TIME_WARP) for i in range(n)]


FAST = sorted(B.FAST_MANA)


@pytest.mark.parametrize("cards, expected", [
    ([], 2),
    (gcs(1), 3), (gcs(3), 3), (gcs(4), 4), (gcs(6), 4), (gcs(7), 5),
    (turns(1), 2), (turns(2), 4),
    (gcs(3) + turns(2), 4),
    ([card(FAST[0], gc=True)], 4),  # one fast-mana Game Changer is out of bracket 3
    ([card(n, gc=True) for n in FAST[:3]], 4),  # up to three fit bracket 4
    ([card(n, gc=True) for n in FAST[:4]], 5),
    ([card("Armageddon")], 5),
])
def test_bracket_from_the_pdf_table(cards, expected):
    assert B.evaluate(cards, combos=[])["bracket"] == expected


def test_a_fast_mana_card_that_is_not_a_game_changer_is_just_a_card():
    assert B.evaluate([card(FAST[0], gc=False)], combos=[])["bracket"] == 2


@pytest.mark.parametrize("name", ["Mox Opal", "Mox Amber", "Gemstone Caverns"])
def test_the_december_2026_moxen_are_fast_mana_game_changers(name):
    assert B.flags(card(name, gc=True)) == ["game_changer", "fast_mana"]
    assert B.evaluate([card(name, gc=True)], combos=[])["bracket"] == 4  # out of bracket 3


def test_a_two_card_combo_needs_bracket_four():
    deck = [card("Thassa's Oracle"), card("Demonic Consultation")]
    r = B.evaluate(deck, combos=[["Thassa's Oracle", "Demonic Consultation"]])
    assert r["bracket"] == 4 and r["counts"]["combos"] == 1 and r["cards"]["combos"] == [["Thassa's Oracle", "Demonic Consultation"]]
    assert [x["rule"] for x in r["reasons"]] == ["combos"]


def test_a_combo_only_counts_with_both_cards_in_the_counted_boards():
    combo = [["Thassa's Oracle", "Demonic Consultation"]]
    maybe = [card("Thassa's Oracle"), card("Demonic Consultation", board="maybe")]
    assert B.evaluate(maybe, combos=combo)["counts"]["combos"] == 0
    cmd = [card("Thassa's Oracle", board="commander"), card("Demonic Consultation")]
    assert B.evaluate(cmd, combos=combo)["counts"]["combos"] == 1  # the commander is a card


def test_unchecked_combos_make_the_bracket_a_floor_only_up_to_three():
    low = B.evaluate(gcs(2))
    assert low["bracket"] == 3 and low["combos_checked"] is False and low["counts"]["combos"] is None and low["at_least"] is True
    assert B.evaluate(gcs(5))["at_least"] is False  # a combo cannot raise bracket 4
    assert B.evaluate(gcs(2), combos=[])["at_least"] is False


def test_maybe_board_never_counts_commander_and_quantity_do():
    assert B.evaluate(gcs(4) + [card("Considered", gc=True, board="maybe")], combos=[])["counts"]["game_changers"] == 4
    assert B.evaluate([card("Commander", gc=True, board="commander")], combos=[])["counts"]["game_changers"] == 1
    assert B.evaluate([card("Rhystic Study", gc=True, qty=2)], combos=[])["counts"]["game_changers"] == 2


@pytest.mark.parametrize("text, yes", [
    (TIME_WARP, True), (NEXUS, True), (WALK, True),
    ("Target opponent takes 2 extra turns after this one.", True),
    ("You take that many extra turns.", True),
    ("Target player takes two extra turns after this one.", True),
    ("Some keyword (Take an extra turn after this one.)", False),  # reminder text only
    (BEGIN_SKIP, False), (REMINDER, False), ("", False), (None, False),
])
def test_extra_turn_detection(text, yes):
    assert ("extra_turns" in B.flags(card("X", text=text))) is yes


def test_flags():
    assert B.flags(card("Rhystic Study", gc=True)) == ["game_changer"]
    assert B.flags(card(FAST[0], gc=True)) == ["game_changer", "fast_mana"]
    assert B.flags(card("Armageddon")) == ["land_denial"]
    assert B.flags(card("Forest")) == []


def test_reasons_name_the_cards_that_break_the_lower_bracket():
    r = B.evaluate(gcs(4), combos=[])
    [reason] = r["reasons"]
    assert reason["rule"] == "game_changers" and reason["bracket"] == 4 and len(reason["cards"]) == 4
    assert "4 Game Changers" in reason["message"] and "3" in reason["message"]
    assert B.evaluate([], combos=[])["reasons"] == []


def test_target_limits_and_what_breaks_them():
    over = B.evaluate(gcs(4), combos=[], target=3)
    assert [x["rule"] for x in over["over_target"]] == ["game_changers"]
    assert B.evaluate(gcs(4), combos=[], target=4)["over_target"] == []
    assert B.evaluate(gcs(4), combos=[], target=5)["over_target"] == []
    assert B.evaluate([], combos=[], target=1)["over_target"] == []  # a 1-2 deck never warns against 1 or 2
    assert B.evaluate(gcs(1), combos=[], target=2)["over_target"][0]["rule"] == "game_changers"
    assert B.evaluate(gcs(1), combos=[], target=None)["over_target"] == []


def test_preview_a_card_that_raises_the_bracket_and_breaks_the_target():
    deck = gcs(3)
    new = card("Rhystic Study", gc=True)
    p = B.preview(deck, new, combos=[], target=3)
    assert p == {"flags": ["game_changer"], "after": 4, "raises": True, "breaks_target": True}
    q = B.preview(deck, card("Island"), combos=[], target=3)
    assert q == {"flags": [], "after": 3, "raises": False, "breaks_target": False}
    assert B.preview(deck, new, combos=[], target=4)["breaks_target"] is False
    assert B.preview(deck, new, combos=[], target=None)["breaks_target"] is False
    # a deck already over its target is not warned about a plain card
    assert B.preview(gcs(4), card("Island"), combos=[], target=3)["breaks_target"] is False


# --- decks: the target bracket and the deck's evaluation (database) ---
import sqlite3

from scrybinder import db as dbmod, decks


def _oracles(db, n):
    return [r[0] for r in db.execute("SELECT oracle_id FROM oracle_cards WHERE oracle_id != 'o-dfc' ORDER BY oracle_id LIMIT ?", (n,))]


def test_target_bracket_validation_and_format_change(db):
    d = decks.create(db, "Brackets", "commander")
    for t in (3, 1, 5):
        decks.update(db, d, bracket_target=t)
        assert decks.get(db, d)["bracket_target"] == t
    for bad in (0, 6, "3", True, 2.0, -1):
        with pytest.raises(ValueError):
            decks.update(db, d, bracket_target=bad)
    assert decks.get(db, d)["bracket_target"] == 5
    decks.update(db, d, name="Renamed")  # a patch that does not name the target keeps it
    assert decks.get(db, d)["bracket_target"] == 5
    decks.update(db, d, bracket_target=None)
    assert decks.get(db, d)["bracket_target"] is None
    decks.update(db, d, bracket_target=4)
    decks.update(db, d, format="modern")  # leaving Commander drops the target
    assert decks.get(db, d)["bracket_target"] is None
    with pytest.raises(ValueError, match="only Commander"):
        decks.update(db, d, bracket_target=3)
    with pytest.raises(ValueError, match="only Commander"):
        decks.update(db, d, format="casual", bracket_target=3)
    decks.update(db, d, format="commander", bracket_target=3)
    assert decks.get(db, d)["bracket_target"] == 3


def test_duplicate_keeps_the_target(db):
    d = decks.create(db, "Brackets", "commander")
    decks.update(db, d, bracket_target=4)
    assert decks.get(db, decks.duplicate(db, d))["bracket_target"] == 4


def test_deck_bracket_counts_game_changers_and_skips_the_maybe_board(db):
    d = decks.create(db, "Brackets", "commander")
    ids = _oracles(db, 6)
    db.execute(f"UPDATE oracle_cards SET game_changer=1 WHERE oracle_id IN ({','.join('?' * 4)})", ids[:4])
    for o in ids[:3]:
        decks.add_card(db, d, o)
    decks.add_card(db, d, ids[3], board="maybe")
    decks.update(db, d, bracket_target=3)
    r = decks.bracket(db, d)
    assert r["applies"] and r["bracket"] == 3 and r["counts"]["game_changers"] == 3 and r["over_target"] == [] and r["at_least"] is True
    decks.update_card(db, d, db.execute("SELECT id FROM deck_cards WHERE board='maybe'").fetchone()[0], board="main")
    r = decks.bracket(db, d)
    assert r["bracket"] == 4 and [x["rule"] for x in r["over_target"]] == ["game_changers"] and r["target"] == 3


def test_bracket_does_not_apply_outside_commander_and_the_listing_marks_commander_decks(db):
    c, m = decks.create(db, "Cmd", "commander"), decks.create(db, "Mod", "modern")
    decks.add_card(db, c, _oracles(db, 1)[0])  # an empty deck has no bracket to show
    assert decks.bracket(db, m) == {"applies": False}
    by_name = {x["name"]: x for x in decks.listing(db)}
    assert by_name["Cmd"]["bracket"] == {"bracket": 2, "label": "1-2"} and "bracket" not in by_name["Mod"]


def test_old_database_gets_the_target_column_and_reopens(tmp_path):
    path = tmp_path / "old.db"
    old = sqlite3.connect(path)
    old.execute("CREATE TABLE decks (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, format TEXT NOT NULL DEFAULT 'casual',"
                " description TEXT NOT NULL DEFAULT '')")
    old.execute("INSERT INTO decks (name, format) VALUES ('Old', 'commander')")
    old.commit()
    old.close()
    for _ in range(2):
        d = dbmod.connect(path)
        assert "bracket_target" in {r[1] for r in d.execute("PRAGMA table_info(decks)")}
        assert d.execute("SELECT name, bracket_target FROM decks").fetchone()[:] == ("Old", None)
        d.close()


# --- the API, the card search and the suggestions ---
import json

import httpx
from fastapi.testclient import TestClient

from scrybinder import oracle, spellbook, suggest
from scrybinder.api import create_app


def _client(db, tmp_path, monkeypatch):
    monkeypatch.setattr(dbmod, "DATA_DIR", tmp_path)
    c = TestClient(create_app(db, token="t", allowed_hosts={"testserver"}))
    c.get("/api/status?t=t")
    return c


def _commander_deck(db, n_gc, board_of_extra=None):
    """A Commander deck with a commander, n_gc Game Changers in the main deck, and (optionally) one more card on another board."""
    ids = _oracles(db, 8)
    d = decks.create(db, "Bracket deck", "commander")
    decks.add_card(db, d, ids[0], board="commander")
    db.execute(f"UPDATE oracle_cards SET game_changer=1 WHERE oracle_id IN ({','.join('?' * 5)})", ids[1:6])
    for o in ids[1:1 + n_gc]:
        decks.add_card(db, d, o)
    return d, ids


def test_search_marks_what_adding_a_card_does_to_the_bracket(db):
    d, ids = _commander_deck(db, 3)
    decks.update(db, d, bracket_target=3)
    rows = {r["oracle_id"]: r for r in oracle.search(db, deck=d, limit=50)["rows"]}
    gc, plain = rows[ids[4]], rows[ids[7]]
    assert gc["bracket"] == {"flags": ["game_changer"], "after": 4, "raises": True, "breaks_target": True}
    assert plain["bracket"] == {"flags": [], "after": 3, "raises": False, "breaks_target": False}
    modern = decks.create(db, "Modern", "modern")
    assert "bracket" not in oracle.search(db, deck=modern, limit=5)["rows"][0]


def test_suggestions_carry_the_flags(db, tmp_path):
    d, ids = _commander_deck(db, 1)
    for o in ids[1:8]:
        db.execute("UPDATE oracle_cards SET legalities='{\"commander\":\"legal\"}', color_identity='[]' WHERE oracle_id=?", (o,))
    db.execute("UPDATE oracle_cards SET color_identity='[]' WHERE oracle_id=?", (ids[0],))
    row = db.execute("SELECT c.id FROM cards c WHERE c.oracle_id=?", (ids[4],)).fetchone()[0]
    from scrybinder import collection
    collection.add(db, scryfall_id=row, quantity=1)
    [s] = [c for c in suggest.suggestions(db, d, tmp_path, False)["cards"] if c["oracle_id"] == ids[4]]
    assert s["bracket"]["flags"] == ["game_changer"] and s["bracket"]["raises"] is False  # a 2nd Game Changer stays in bracket 3
    mine = suggest.removals(db, d, tmp_path, False)["cards"]
    assert all("flags" in c["bracket"] and "after" not in c["bracket"] for c in mine)


def test_bracket_route_never_touches_the_network_and_sees_only_the_saved_answer(db, tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(spellbook, "TRANSPORT", httpx.MockTransport(lambda r: calls.append(r) or httpx.Response(500)))
    c = _client(db, tmp_path, monkeypatch)
    d, ids = _commander_deck(db, 0)
    assert c.get(f"/api/decks/{d}/bracket").json()["spellbook"] == {"enabled": False, "fetched": None, "stale": False, "potential": []}
    c.post("/api/spellbook", json={"enabled": True})
    r = c.get(f"/api/decks/{d}/bracket").json()
    assert r["bracket"] == 2 and r["at_least"] is True and r["combos_checked"] is False and calls == []
    m = c.get("/api/decks/999/bracket")
    assert m.status_code == 404
    modern = decks.create(db, "Modern", "modern")
    assert c.get(f"/api/decks/{modern}/bracket").json() == {"applies": False}


def test_combo_check_is_off_until_enabled_and_sends_only_the_counted_cards(db, tmp_path, monkeypatch):
    c = _client(db, tmp_path, monkeypatch)
    d, ids = _commander_deck(db, 0)
    a, b, side = ids[1], ids[2], ids[3]
    decks.add_card(db, d, a)
    decks.add_card(db, d, b)
    decks.add_card(db, d, side, board="maybe")
    name = lambda o: db.execute("SELECT name FROM oracle_cards WHERE oracle_id=?", (o,)).fetchone()[0]
    sent = []

    def answer(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json={"results": {"included": [{"uses": [{"card": {"name": name(a)}}, {"card": {"name": name(b)}}]}]}})

    monkeypatch.setattr(spellbook, "TRANSPORT", httpx.MockTransport(answer))
    assert c.post(f"/api/decks/{d}/bracket/combos").status_code == 403 and sent == []
    c.post("/api/spellbook", json={"enabled": True})
    r = c.post(f"/api/decks/{d}/bracket/combos").json()
    assert r["bracket"] == 4 and r["counts"]["combos"] == 1 and r["combos_checked"] is True and r["at_least"] is False
    assert name(side) not in json.dumps(sent[0]) and set(sent[0]) == {"main", "commanders"}
    again = c.get(f"/api/decks/{d}/bracket").json()  # the saved answer for this exact list
    assert again["bracket"] == 4 and again["spellbook"]["enabled"] is True and len(sent) == 1
    decks.add_card(db, d, ids[5])  # the list changed: the saved answer no longer applies
    assert c.get(f"/api/decks/{d}/bracket").json()["combos_checked"] is False
    monkeypatch.setattr(spellbook, "TRANSPORT", httpx.MockTransport(lambda r: httpx.Response(500)))
    assert c.post(f"/api/decks/{d}/bracket/combos").status_code == 422  # unreachable and nothing saved: a message to show


def test_deck_cards_carry_bracket_flags_without_the_rules_text(db):
    d, ids = _commander_deck(db, 2)
    cs = {c["oracle_id"]: c for c in decks.cards(db, d)}
    assert cs[ids[1]]["bracket_flags"] == ["game_changer"] and cs[ids[0]]["bracket_flags"] == []
    assert all("oracle_text" not in c for c in cs.values())


def test_a_card_already_in_the_deck_is_not_previewed_and_an_empty_deck_has_no_listing_bracket(db):
    d, ids = _commander_deck(db, 3)
    decks.update(db, d, bracket_target=3)
    rows = {r["oracle_id"]: r for r in oracle.search(db, deck=d, limit=50)["rows"]}
    assert rows[ids[1]]["bracket"] == {"flags": ["game_changer"]}  # already there: what it is, nothing about adding
    assert rows[ids[4]]["bracket"]["raises"] is True
    empty = decks.create(db, "Empty", "commander")
    assert "bracket" not in {x["id"]: x for x in decks.listing(db)}[empty]


def test_a_saved_combo_file_without_a_date_is_ignored(tmp_path):
    req = spellbook.body([{"name": "A", "quantity": 1, "board": "main"}])
    path = spellbook._path(req, tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text('{"combos": []}', encoding="utf-8")
    assert spellbook.cached(req, tmp_path) is None


def test_a_card_that_finishes_a_two_card_combo_is_marked_from_the_saved_answer(db, tmp_path, monkeypatch):
    c = _client(db, tmp_path, monkeypatch)
    d, ids = _commander_deck(db, 1)
    a, finisher, plain = ids[1], ids[7], ids[6]
    name = lambda o: db.execute("SELECT name FROM oracle_cards WHERE oracle_id=?", (o,)).fetchone()[0]
    answer = {"results": {"included": [], "almost_included": [{"uses": [{"card": {"name": name(a)}}, {"card": {"name": name(finisher)}}]}]}}
    monkeypatch.setattr(spellbook, "TRANSPORT", httpx.MockTransport(lambda r: httpx.Response(200, json=answer)))
    rows = lambda: {r["oracle_id"]: r["bracket"] for r in oracle.search(db, deck=d, limit=50)["rows"]}
    assert "completes" not in rows()[finisher]  # nothing known until the combos are checked
    c.post("/api/spellbook", json={"enabled": True})
    assert "completes" not in rows()[finisher]
    r = c.post(f"/api/decks/{d}/bracket/combos").json()
    assert r["bracket"] == 3 and r["spellbook"]["potential"] == [{"have": name(a), "missing": name(finisher)}]
    assert rows()[finisher]["completes"] == [name(a)] and rows()[finisher]["after"] == 4 and rows()[finisher]["raises"] is True
    assert "completes" not in rows()[plain] and rows()[plain]["after"] == 3
    c.post("/api/spellbook", json={"enabled": False})
    assert "completes" not in rows()[finisher]  # off again: the saved answer is not used
