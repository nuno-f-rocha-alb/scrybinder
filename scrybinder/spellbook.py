"""Two-card combos of a deck from Commander Spellbook (commanderspellbook.com). It has a public API; this asks its `find-my-combos`
endpoint once per card list and keeps the answer on disk. What leaves the computer is the deck's card names and quantities (main deck and
commander only), nothing else and nothing from the collection. It is opt-in (the `spellbook_enabled` setting), never runs on its own (the
user presses "Check for combos"), and fails with a clear message when Spellbook cannot be reached.
The shape of the answer (`results.included` and `results.almost_included`, each variant with `uses[].card.name` and `requires`) follows the
service's open-source backend (views/find_my_combos.py); it has not been called live from here, so it is read defensively: an unexpected answer is an error."""
import hashlib
import json
import re
import time
from pathlib import Path

import httpx

from . import __version__, db as dbmod

URL = "https://backend.commanderspellbook.com/find-my-combos"
HEADERS = {"User-Agent": f"Scrybinder/{__version__} (+https://github.com/nuno-f-rocha-alb/scrybinder)", "Accept": "application/json"}
MIN_AGE = 24 * 3600  # a saved answer is used for this long
MAX_BYTES = 5_000_000
TRANSPORT = None  # tests put an httpx transport here (nothing in the tests reaches the network)


def body(cards: list[dict]) -> dict:
    """The request for the deck's cards (dicts with name, quantity, board): main deck and commander only, a name once, sorted."""
    main, cmd = {}, {}
    for c in cards:
        if c["board"] in ("main", "commander"):
            side = cmd if c["board"] == "commander" else main
            side[c["name"]] = side.get(c["name"], 0) + c["quantity"]
    return {"main": [{"card": n, "quantity": q} for n, q in sorted(main.items())],
            "commanders": [{"card": n, "quantity": q} for n, q in sorted(cmd.items())]}


def _path(req: dict, data_dir) -> Path:
    key = hashlib.sha1(json.dumps(req, sort_keys=True).encode("utf-8")).hexdigest()  # a name never reaches a path
    return Path(data_dir) / "spellbook" / f"{key}.json"


def cached(req: dict, data_dir) -> dict | None:
    """The saved answer for exactly this card list, of any age, or None. Never asks the network."""
    try:
        saved = json.loads(_path(req, data_dir).read_text(encoding="utf-8"))
        if not (isinstance(saved.get("combos"), list) and isinstance(saved.get("fetched"), (int, float))):
            return None
        if "potential" in saved:  # keep only well-formed entries: a hand-edited file must not break every search
            saved["potential"] = [p for p in saved["potential"] if isinstance(p, dict) and isinstance(p.get("have"), str) and isinstance(p.get("missing"), str)] if isinstance(saved["potential"], list) else []
        return saved
    except (OSError, ValueError, AttributeError):
        return None


def enabled(db) -> bool:
    """Whether the user turned Commander Spellbook on (the `spellbook_enabled` setting)."""
    r = db.execute("SELECT value FROM meta WHERE key='spellbook_enabled'").fetchone()
    return bool(r and r[0] == "1")


def known(db, cards: list[dict], data_dir=None) -> dict | None:
    """The saved answer for exactly this card list (dicts with name, quantity, board) when Spellbook is on, else None. Never asks the network."""
    if not enabled(db):
        return None
    return cached(body(cards), dbmod.DATA_DIR if data_dir is None else data_dir)


def _key(name: str) -> str:
    return re.sub(r"\s+", " ", name.split(" // ")[0].strip().lower())


def _sent(req: dict) -> dict:
    return {_key(c["card"]): c["card"] for c in req["main"] + req["commanders"]}


def _results(raw: dict) -> dict:
    results = raw.get("results") if isinstance(raw, dict) else None
    if not isinstance(results, dict) or not isinstance(results.get("included"), list):
        raise ValueError("Commander Spellbook answered something unexpected")
    return results


def _pairs(variants) -> list[list[str]]:
    """The names of the two cards of each variant that is only two cards (no template, which would be a third), as the answer spells them."""
    out = []
    for v in variants if isinstance(variants, list) else []:
        try:
            names = [u["card"]["name"] for u in v["uses"]]
            if not v.get("requires") and len(names) == 2 and _key(names[0]) != _key(names[1]):
                out.append(names)
        except (KeyError, TypeError, AttributeError):
            continue  # a malformed variant
    return out


def _combos(raw: dict, req: dict) -> list[list[str]]:
    """The two-card variants whose cards are both in the sent list, as [a, b] with the deck's own names."""
    sent, out = _sent(req), []
    for names in _pairs(_results(raw)["included"]):
        if all(_key(n) in sent for n in names):
            pair = sorted(sent[_key(n)] for n in names)
            if pair not in out:
                out.append(pair)
    return out


def _potential(raw: dict, req: dict) -> list[dict]:
    """The two-card variants (`almost_included`: one card short) with one card in the sent list: {have: the deck's card, missing: the other}.
    The answer carries them under `almost_included` (snake case), or `almostIncluded` if the service ever camel-cases its keys."""
    results = _results(raw)
    sent, out = _sent(req), []
    for names in _pairs(results.get("almost_included", results.get("almostIncluded"))):
        have = [n for n in names if _key(n) in sent]
        if len(have) == 1:
            item = {"have": sent[_key(have[0])], "missing": next(n for n in names if _key(n) not in sent)}
            if item not in out:
                out.append(item)
    return sorted(out, key=lambda p: (p["missing"], p["have"]))


def fetch(req: dict, data_dir, now: float | None = None) -> dict:
    """{fetched, stale, combos, potential} for the card list. A saved answer under a day old is used as it is; Spellbook is asked otherwise, and a
    saved answer of any age stands in when it cannot be reached (`stale`). Raises ValueError with a message to show."""
    if not req["main"] and not req["commanders"]:
        raise ValueError("this deck has no cards to check")
    now = time.time() if now is None else now
    saved = cached(req, data_dir)
    if saved and "potential" in saved and now - saved.get("fetched", 0) < MIN_AGE:  # an answer saved before potential combos existed is asked again
        return {**saved, "stale": False}
    data = None
    try:
        with httpx.Client(transport=TRANSPORT, timeout=30, follow_redirects=False, headers=HEADERS) as client:
            r = client.post(URL, json=req)
        if r.status_code != 200 or len(r.content) > MAX_BYTES:
            raise httpx.HTTPError(f"status {r.status_code}")
        raw = r.json()
        data = {"fetched": now, "combos": _combos(raw, req), "potential": _potential(raw, req)}
    except ValueError as e:  # an unexpected answer, or a body that is not JSON
        if str(e).startswith("Commander Spellbook answered"):
            raise
    except httpx.HTTPError:
        pass
    if data is None:
        if saved:
            return {**saved, "stale": True}
        raise ValueError("could not get the combos from Commander Spellbook: check your connection and try again")
    path = _path(req, data_dir)  # shortcut: one small file per checked card list is never pruned, delete the old ones (30 days) when the folder grows
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8")
    tmp.replace(path)
    return {**data, "stale": False}
