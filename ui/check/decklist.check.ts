// Run: npx tsx check/decklist.check.ts  (from ui/)
import { listDecks } from "../src/decks";
import type { DeckInfo, DeckSort, Format } from "../src/decks";
import assert from "node:assert/strict";

const deck = (id: number, name: string, format: Format, created_at: string, cost: number, description = ""): DeckInfo => ({
  id, name, format, description, created_at, folder_id: null,
  summary: { cards: 0, assigned: 0, available: 0, missing: 0, proxies: 0, cost_to_complete: cost },
});
// in the server's order: last changed first
const decks = [
  deck(2, "Zombies", "modern", "2026-01-02T00:00:00Z", 5),
  deck(3, "atraxa", "commander", "2026-01-03T00:00:00Z", 40, "Proliferate"),
  deck(1, "Éowyn", "commander", "2026-01-01T00:00:00Z", 5, "Humanos e anões"),
  deck(4, "Burn", "modern", "2026-01-03T00:00:00Z", 0),
];
const ids = (q = "", format: Format | "" = "", sort: DeckSort = "changed") => listDecks(decks, q, format, sort).map((d) => d.id);

// search: name and description, case and accents ignored, spaces around it dropped
assert.deepEqual(ids("ZOMB"), [2]);
assert.deepEqual(ids("eowyn"), [1]);
assert.deepEqual(ids("ÉOW"), [1]);
assert.deepEqual(ids("  prolif "), [3]);
assert.deepEqual(ids("anoes"), [1]);
assert.deepEqual(ids("   "), [2, 3, 1, 4]);
assert.deepEqual(ids("nothing here"), []);

// format, alone and with a search
assert.deepEqual(ids("", "modern"), [2, 4]);
assert.deepEqual(ids("o", "commander"), [3, 1]);
assert.deepEqual(ids("", "pauper"), []);

// orders
assert.deepEqual(ids("", "", "changed"), [2, 3, 1, 4]);
assert.deepEqual(ids("", "", "name"), [3, 4, 1, 2]);
assert.deepEqual(ids("", "", "newest"), [4, 3, 2, 1]);  // same date: the later deck first
assert.deepEqual(ids("", "", "cost"), [3, 2, 1, 4]);  // highest first; equal costs keep the server's order
assert.deepEqual(decks.map((d) => d.id), [2, 3, 1, 4]);  // the list given is not reordered
console.log("decklist.check ok");
