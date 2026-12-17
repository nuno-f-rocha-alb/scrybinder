// Run: npx tsx check/bracket.check.ts  (from ui/)
import { bracketWarning } from "../src/decks";
import type { Bracket, BracketInfo } from "../src/decks";
import assert from "node:assert/strict";

const info = (bracket: 2 | 3 | 4 | 5, target: number | null, over: string[][], reasons: string[] = []): Bracket => ({
  applies: true, bracket, label: bracket === 2 ? "1-2" : String(bracket), target, at_least: false, combos_checked: true,
  counts: { game_changers: 0, fast_mana: 0, extra_turns: 0, land_denial: 0, combos: 0 },
  cards: { game_changers: [], fast_mana: [], extra_turns: [], land_denial: [], combos: [] },
  reasons: reasons.map((message) => ({ rule: "game_changers", bracket, message, cards: [] })),
  over_target: over.map((cards, i) => ({ rule: `r${i}`, message: `over ${cards.length}`, cards })),
  limits: {}, spellbook: { enabled: false, fetched: null, stale: false },
} as BracketInfo);

// no warning before the first load, outside Commander, or when nothing got worse
assert.equal(bracketWarning(null, info(3, null, [])), null);
assert.equal(bracketWarning({ applies: false }, info(3, null, [])), null);
assert.equal(bracketWarning(info(3, null, []), { applies: false }), null);
assert.equal(bracketWarning(info(3, null, []), info(3, null, [])), null);
assert.equal(bracketWarning(info(4, null, []), info(3, null, [])), null);  // the bracket went down

// the bracket rose: names the change and the reasons
assert.equal(bracketWarning(info(3, null, []), info(4, null, [], ["4 Game Changers: bracket 3 allows 3"])), "Bracket 3 → 4: 4 Game Changers: bracket 3 allows 3");
assert.equal(bracketWarning(info(2, 3, []), info(3, 3, [], ["1 Game Changer: bracket 1-2 allows none"])), "Bracket 1-2 → 3: 1 Game Changer: bracket 1-2 allows none");

// same bracket, same target, more cards over the target
assert.match(bracketWarning(info(4, 3, [["a"]]), info(4, 3, [["a", "b"]]))!, /^Over your bracket 3 target: /);
assert.match(bracketWarning(info(3, 2, []), info(3, 2, [["a"]]))!, /^Over your bracket 2 target: /);
assert.equal(bracketWarning(info(4, 3, [["a", "b"]]), info(4, 3, [["a"]])), null);  // fewer cards over: no warning
assert.equal(bracketWarning(info(4, 3, [["a"]]), info(4, 3, [["a"]])), null);
assert.equal(bracketWarning(info(3, null, []), info(3, 2, [["a"]])), null);  // the user changed the target: not a card change
console.log("bracket.check ok");
