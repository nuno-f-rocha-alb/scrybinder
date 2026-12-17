"""Two-card combos of a deck from Commander Spellbook (commanderspellbook.com). It has a public API; this asks its `find-my-combos`
endpoint once per card list and keeps the answer on disk. What leaves the computer is the deck's card names and quantities (main deck and
commander only), nothing else and nothing from the collection. It is opt-in (the `spellbook_enabled` setting), never runs on its own (the
user presses "Check for combos"), and fails with a clear message when Spellbook cannot be reached.
The shape of the answer (`results.included`, each variant with `uses[].card.name`) is read defensively: an unexpected answer is an error."""
import hashlib
import json
import re
import time
from pathlib import Path

import httpx

from . import __version__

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
        return saved if isinstance(saved.get("combos"), list) and isinstance(saved.get("fetched"), (int, float)) else None
    except (OSError, ValueError, AttributeError):
        return None


def _key(name: str) -> str:
    return re.sub(r"\s+", " ", name.split(" // ")[0].strip().lower())


def _combos(raw: dict, req: dict) -> list[list[str]]:
    """The variants that use exactly two cards of the sent list, as [a, b] with the deck's own names."""
    sent = {}
    for c in req["main"] + req["commanders"]:
        sent[_key(c["card"])] = c["card"]
    results = raw.get("results") if isinstance(raw, dict) else None
    if not isinstance(results, dict) or not isinstance(results.get("included"), list):
        raise ValueError("Commander Spellbook answered something unexpected")
    out = []
    for v in results["included"]:
        try:
            names = [sent[_key(u["card"]["name"])] for u in v["uses"]]
        except (KeyError, TypeError, AttributeError):
            continue  # a malformed variant, or one with a card outside the list
        if len(names) == 2 and names[0] != names[1] and sorted(names) not in out:
            out.append(sorted(names))
    return out


def fetch(req: dict, data_dir, now: float | None = None) -> dict:
    """{fetched, stale, combos} for the card list. A saved answer under a day old is used as it is; Spellbook is asked otherwise, and a
    saved answer of any age stands in when it cannot be reached (`stale`). Raises ValueError with a message to show."""
    if not req["main"] and not req["commanders"]:
        raise ValueError("this deck has no cards to check")
    now = time.time() if now is None else now
    saved = cached(req, data_dir)
    if saved and now - saved.get("fetched", 0) < MIN_AGE:
        return {**saved, "stale": False}
    data = None
    try:
        with httpx.Client(transport=TRANSPORT, timeout=30, follow_redirects=False, headers=HEADERS) as client:
            r = client.post(URL, json=req)
        if r.status_code != 200 or len(r.content) > MAX_BYTES:
            raise httpx.HTTPError(f"status {r.status_code}")
        data = {"fetched": now, "combos": _combos(r.json(), req)}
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
