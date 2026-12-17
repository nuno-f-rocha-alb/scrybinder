import json

import httpx
import pytest

from scrybinder import spellbook

CARDS = [
    {"name": "Thassa's Oracle", "quantity": 1, "board": "main"}, {"name": "Demonic Consultation", "quantity": 1, "board": "main"},
    {"name": "Forest", "quantity": 30, "board": "main"}, {"name": "Atraxa", "quantity": 1, "board": "commander"},
    {"name": "Considered Card", "quantity": 1, "board": "maybe"}, {"name": "Side Card", "quantity": 1, "board": "side"},
    {"name": "Boom // Bust", "quantity": 1, "board": "main"}]


def variant(*names):
    return {"uses": [{"card": {"name": n}, "quantity": 1} for n in names]}


ANSWER = {"results": {"included": [
    variant("thassa's oracle", "DEMONIC CONSULTATION"),   # case differs: still the deck's cards
    variant("Thassa's Oracle", "Demonic Consultation", "Forest"),  # three cards: not a two-card combo
    variant("Thassa's Oracle", "Card Not In The Deck"),   # a card outside the list
    variant("Atraxa", "Boom"),                             # a front-face name matches "Boom // Bust"
    {"uses": "garbage"}, {"nothing": 1}],
    "almost_included": [
        variant("thassa's oracle", "Tainted Pact"),            # one card short of a two-card combo: potential
        variant("Tainted Pact", "Thassa's Oracle"),            # the same pair the other way round: once
        variant("Atraxa", "Boom // Bust"),                    # both in the deck: not "almost"
        variant("Card Not In The Deck", "Another Missing"),   # none of the deck's cards: nothing to say
        variant("Thassa's Oracle", "Third Card", "Fourth Card"),  # more than two cards
        {**variant("Demonic Consultation", "Needs A Template"), "requires": [{"template": {"name": "any sac outlet"}}]},  # a template is a third card
        variant("Boom", "Mana Drain"),                         # a front-face name matches "Boom // Bust"
        {"uses": "garbage"}]}}


@pytest.fixture
def net(monkeypatch):
    """A stand-in for Commander Spellbook: records requests, answers with `box['answer']` (a callable or a status)."""
    box = {"requests": [], "status": 200, "content": json.dumps(ANSWER).encode(), "fail": False}

    def handler(request):
        box["requests"].append(request)
        if box["fail"]:
            raise httpx.ConnectError("offline")
        return httpx.Response(box["status"], content=box["content"])

    monkeypatch.setattr(spellbook, "TRANSPORT", httpx.MockTransport(handler))
    return box


def test_body_has_only_names_and_quantities_of_main_and_commander():
    b = spellbook.body(CARDS)
    assert set(b) == {"main", "commanders"}
    assert b["commanders"] == [{"card": "Atraxa", "quantity": 1}]
    names = [c["card"] for c in b["main"]]
    assert names == sorted(names) and "Considered Card" not in names and "Side Card" not in names
    assert {"card": "Forest", "quantity": 30} in b["main"]
    assert all(set(c) == {"card", "quantity"} for c in b["main"] + b["commanders"])


def test_fetch_keeps_two_card_combos_inside_the_list_with_the_decks_names(tmp_path, net):
    r = spellbook.fetch(spellbook.body(CARDS), tmp_path, now=1000)
    assert r["combos"] == [["Demonic Consultation", "Thassa's Oracle"], ["Atraxa", "Boom // Bust"]] and (r["fetched"], r["stale"]) == (1000, False)
    [req] = net["requests"]
    sent = json.loads(req.content)
    assert set(sent) == {"main", "commanders"} and str(req.url) == spellbook.URL and req.headers["user-agent"].startswith("Scrybinder/")


def test_fetch_also_keeps_the_two_card_combos_one_card_short(tmp_path, net):
    r = spellbook.fetch(spellbook.body(CARDS), tmp_path, now=1000)
    assert r["potential"] == [{"have": "Boom // Bust", "missing": "Mana Drain"}, {"have": "Thassa's Oracle", "missing": "Tainted Pact"}]
    net["content"] = json.dumps({"results": {"included": [], "almostIncluded": [variant("Forest", "Gaea's Cradle")]}}).encode()
    other = spellbook.body(CARDS + [{"name": "Island", "quantity": 1, "board": "main"}])  # another list: asked again; camel-cased keys also read
    assert spellbook.fetch(other, tmp_path, now=1000)["potential"] == [{"have": "Forest", "missing": "Gaea's Cradle"}]


def test_an_answer_saved_before_potential_combos_still_reads(tmp_path):
    req = spellbook.body(CARDS)
    path = spellbook._path(req, tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text('{"fetched": 5, "combos": []}', encoding="utf-8")
    assert spellbook.cached(req, tmp_path)["combos"] == [] and spellbook.cached(req, tmp_path).get("potential", []) == []


def test_a_fresh_saved_answer_makes_no_request_and_another_list_does_not_share_it(tmp_path, net):
    req = spellbook.body(CARDS)
    spellbook.fetch(req, tmp_path, now=1000)
    assert spellbook.fetch(req, tmp_path, now=1000 + 3600)["stale"] is False and len(net["requests"]) == 1
    assert spellbook.cached(req, tmp_path)["combos"]
    other = spellbook.body(CARDS + [{"name": "Island", "quantity": 1, "board": "main"}])
    assert spellbook.cached(other, tmp_path) is None  # another card list is another answer
    moved = spellbook.body([{**c, "board": "main" if c["name"] == "Atraxa" else c["board"]} for c in CARDS])
    assert spellbook.cached(moved, tmp_path) is None  # so is the same names with the commander moved
    assert len(list((tmp_path / "spellbook").glob("*.json"))) == 1  # file names are hashes, never card names


def test_unreachable_uses_a_saved_copy_of_any_age_else_says_so(tmp_path, net):
    req = spellbook.body(CARDS)
    net["fail"] = True
    with pytest.raises(ValueError, match="could not get the combos"):
        spellbook.fetch(req, tmp_path, now=1000)
    net["fail"] = False
    spellbook.fetch(req, tmp_path, now=1000)
    net["fail"] = True
    r = spellbook.fetch(req, tmp_path, now=1000 + 10 * 24 * 3600)
    assert r["stale"] is True and r["combos"]


@pytest.mark.parametrize("status, content", [(500, b"{}"), (301, b""), (200, b"x" * (spellbook.MAX_BYTES + 1))], ids=["server-error", "redirect", "oversize"])
def test_bad_status_redirect_or_oversize_is_an_error(tmp_path, net, status, content):
    net.update(status=status, content=content)
    with pytest.raises(ValueError, match="could not get the combos"):
        spellbook.fetch(spellbook.body(CARDS), tmp_path)


@pytest.mark.parametrize("content", [b"not json", b'{"results": {}}', b'{"results": {"included": "x"}}', b"[]"])
def test_an_unexpected_answer_is_a_clear_error_and_is_not_saved(tmp_path, net, content):
    net["content"] = content
    with pytest.raises(ValueError, match="answered something unexpected|could not get"):
        spellbook.fetch(spellbook.body(CARDS), tmp_path)
    assert spellbook.cached(spellbook.body(CARDS), tmp_path) is None


def test_an_empty_deck_asks_nothing(tmp_path, net):
    with pytest.raises(ValueError, match="no cards"):
        spellbook.fetch(spellbook.body([]), tmp_path)
    assert net["requests"] == []


def test_an_old_saved_answer_without_potential_is_asked_again_and_a_malformed_one_is_cleaned(tmp_path, net):
    req = spellbook.body(CARDS)
    path = spellbook._path(req, tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text('{"fetched": 1000, "combos": []}', encoding="utf-8")
    assert spellbook.fetch(req, tmp_path, now=1000 + 60)["potential"] and len(net["requests"]) == 1
    path.write_text('{"fetched": 1000, "combos": [], "potential": [{"have": "A"}, 5, {"have": "A", "missing": "B"}]}', encoding="utf-8")
    assert spellbook.cached(req, tmp_path)["potential"] == [{"have": "A", "missing": "B"}]
