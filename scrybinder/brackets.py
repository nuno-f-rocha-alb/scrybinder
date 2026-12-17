"""Commander Brackets (the Wizards of the Coast guide, beta of 2026-12-14): pure functions over a list of cards, no database.

A card is a dict with name, quantity, board, oracle_text and game_changer. Brackets are a conversation tool, not rules: nothing here
makes a deck illegal or blocks an action. Only the `main` and `commander` boards count (never `maybe`).

The computed bracket is the lowest one whose limits the deck respects. Brackets 1 and 2 share every card limit (they differ in intent,
which cannot be detected), so the lowest is 2 and is shown as "1-2". Two-card combos come from Commander Spellbook (see spellbook.py);
`combos=None` means they were not checked, and the result is then a floor."""
import re

COUNTED = ("main", "commander")

# The PDF names categories, not cards: these two lists are the maintainer's reading of "Permanent Fast Mana" and "Mass Land Denial".
# Fast mana counts only when the card is also a Game Changer (the PDF limits it as a category *of* Game Changers); one-shot mana is out.
FAST_MANA = frozenset({"Mana Crypt", "Mana Vault", "Grim Monolith", "Chrome Mox", "Mox Diamond", "Ancient Tomb", "Mox Opal", "Mox Amber", "Gemstone Caverns"})
MASS_LAND_DENIAL = frozenset({
    "Armageddon", "Ravages of War", "Catastrophe", "Devastation", "Jokulhaups", "Obliterate", "Decree of Annihilation", "Ruination",
    "Impending Disaster", "Cataclysm", "Apocalypse", "Sunder", "Boom // Bust", "Tsunami", "Boiling Seas", "Acid Rain", "Global Ruin",
    "Wake of Destruction"})

# An intentional extra turn: the card makes one ("takes an extra turn after this one"); a payoff or a skip effect is not.
_EXTRA = re.compile(r"(?<!whenever you )(?<!whenever a player )(?<!when you )(?<!if you )takes? (?:an|another|\d+|two|three|four|five|that many|x) extra turns?"
                    r"|extra turn after this one", re.I)
_NOT_EXTRA = re.compile(r"skips? (?:that|the|this) (?:extra )?turn|would begin an extra turn|can't take extra turns", re.I)
_REMINDER = re.compile(r"\([^)]*\)")

# bracket, max Game Changers, max of them that are fast mana, max extra turns (None = any), combos allowed. Bracket 5 has no limits; none for mass land denial below it.
ROWS = ((2, 0, 0, 1, False), (3, 3, 0, 1, False), (4, 6, 3, None, True))
LABEL = {2: "1-2", 3: "3", 4: "4", 5: "5"}
LIMITS = {str(b): {"game_changers": gc, "fast_mana": fm, "extra_turns": et, "combos": cb, "land_denial": 0} for b, gc, fm, et, cb in ROWS}
LIMITS["5"] = {"game_changers": None, "fast_mana": None, "extra_turns": None, "combos": True, "land_denial": None}
_TARGET_ROW = {1: 2, 2: 2, 3: 3, 4: 4}  # the limits a target bracket asks for (5: none)
_RULE = {"game_changer": "game_changers", "fast_mana": "fast_mana", "extra_turns": "extra_turns", "land_denial": "land_denial"}


def flags(card: dict) -> list[str]:
    """What the card is for brackets: game_changer, fast_mana (a Game Changer in the curated list), extra_turns, land_denial."""
    out = []
    if card.get("game_changer"):
        out.append("game_changer")
        if card["name"] in FAST_MANA:
            out.append("fast_mana")
    text = _REMINDER.sub("", card.get("oracle_text") or "")
    if _EXTRA.search(text) and not _NOT_EXTRA.search(text):
        out.append("extra_turns")
    if card["name"] in MASS_LAND_DENIAL:
        out.append("land_denial")
    return out


def _breaks(found: dict, combos: list, row: tuple) -> list[dict]:
    """The rules of one bracket row the deck exceeds, each {rule, cards, message} (cards: names, a combo is [a, b])."""
    b, max_gc, max_fm, max_et, combos_ok = row
    label = "1-2" if b == 2 else str(b)
    out = []
    if len(found["game_changers"]) > max_gc:
        n = len(found["game_changers"])
        out.append({"rule": "game_changers", "cards": found["game_changers"],
                    "message": f"{n} Game Changer{'s' * (n != 1)}: bracket {label} allows {'none' if max_gc == 0 else max_gc}"})
    if len(found["fast_mana"]) > max_fm:
        out.append({"rule": "fast_mana", "cards": found["fast_mana"],
                    "message": f"{len(found['fast_mana'])} permanent fast mana Game Changer{'s' * (len(found['fast_mana']) != 1)}: bracket {label} allows {'none' if max_fm == 0 else max_fm}"})
    if max_et is not None and len(found["extra_turns"]) > max_et:
        n = len(found["extra_turns"])
        out.append({"rule": "extra_turns", "cards": found["extra_turns"], "message": f"{n} extra-turn cards: bracket {label} allows {max_et}"})
    if combos and not combos_ok:
        out.append({"rule": "combos", "cards": combos, "message": f"{len(combos)} two-card combo{'s' * (len(combos) != 1)}: brackets 1 to 3 allow none"})
    if found["land_denial"]:
        out.append({"rule": "land_denial", "cards": found["land_denial"], "message": "Mass land denial: only bracket 5 allows it"})
    return out


def evaluate(cards: list[dict], combos: list | None = None, target: int | None = None) -> dict:
    """The deck's bracket. `combos`: the two-card combos found in it as [[a, b], ...], or None when they were not checked.
    `target`: the bracket the table agreed on; `over_target` lists what the deck exceeds for it (a 1-2 deck never exceeds 1 or 2)."""
    counted = [c for c in cards if c["board"] in COUNTED]
    found = {k: [] for k in ("game_changers", "fast_mana", "extra_turns", "land_denial")}
    for c in counted:
        f = flags(c)
        for flag, key in _RULE.items():
            if flag in f:
                found[key] += [c["name"]] * c["quantity"]
    names = {c["name"] for c in counted}
    inside = [list(x) for x in (combos or []) if len(x) == 2 and x[0] in names and x[1] in names]
    bracket, reasons = 5, []
    for row in ROWS:
        broken = _breaks(found, inside, row)
        if not broken:
            bracket = row[0]
            break
        reasons = broken  # what keeps the deck out of this row: why it is not lower than the bracket it lands in
    over = _breaks(found, inside, next(r for r in ROWS if r[0] == _TARGET_ROW[target])) if target in _TARGET_ROW else []
    return {
        "bracket": bracket, "label": LABEL[bracket], "target": target, "at_least": combos is None and bracket <= 3,
        "counts": {k: len(v) for k, v in found.items()} | {"combos": None if combos is None else len(inside)},
        "cards": found | {"combos": inside},
        "reasons": [r | {"bracket": bracket} for r in reasons], "over_target": over, "combos_checked": combos is not None, "limits": LIMITS}


def preview(cards: list[dict], card: dict, combos: list | None = None, target: int | None = None, before: dict | None = None) -> dict:
    """What adding one copy of `card` to the main board does: its flags, the bracket after, whether that is higher, and whether
    it adds to a rule the target bracket limits. `before`: the deck's own evaluate() result, when many cards are previewed."""
    before = before or evaluate(cards, combos, target)
    after = evaluate([*cards, {**card, "quantity": 1, "board": "main"}], combos, target)
    f = flags(card)
    mine = {_RULE[x] for x in f}
    return {"flags": f, "after": after["bracket"], "raises": after["bracket"] > before["bracket"],
            "breaks_target": any(r["rule"] in mine for r in after["over_target"])}
