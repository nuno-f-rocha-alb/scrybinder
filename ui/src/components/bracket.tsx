import { useState } from "react";
import { IconAlertTriangle, IconBolt, IconCheck, IconClockPlus, IconDiamond, IconExternalLink, IconInfoCircle, IconMountainOff, IconScale, IconX } from "@tabler/icons-react";
import { api } from "../api";
import { BRACKET_NAMES, BracketFlag, BracketInfo, FLAG_LABEL, RowBracket } from "../decks";
import { Select } from "./select";
import { openExternal } from "./ui";

const ICON: Record<BracketFlag, typeof IconDiamond> = { game_changer: IconDiamond, fast_mana: IconBolt, extra_turns: IconClockPlus, land_denial: IconMountainOff };
const LABEL = (b: number) => (b === 2 ? "1-2" : String(b));
const NAME = (b: number) => (b === 2 ? "Exhibition or Battlecruiser" : BRACKET_NAMES[b]);

/** What a card is for Commander brackets: an icon and, unless `compact`, the word (the word is also the tooltip and the accessible name). */
export function BracketMarks({ flags, compact = false, className = "" }: { flags?: BracketFlag[]; compact?: boolean; className?: string }) {
  if (!flags?.length) return null;
  return (
    <span className={`inline-flex shrink-0 items-center gap-1.5 ${className}`}>
      {flags.map((f) => {
        const Icon = ICON[f];
        return (
          <span key={f} className="inline-flex items-center gap-0.5 text-[10.5px] font-medium text-gold" title={FLAG_LABEL[f]} {...(compact ? { role: "img", "aria-label": FLAG_LABEL[f] } : {})}>
            <Icon className="size-3.5" aria-hidden />{!compact && FLAG_LABEL[f]}
          </span>
        );
      })}
    </span>
  );
}

/** For a card you could add: what it is, and a gold line when it would raise the bracket or go over the target. */
export function BracketAdd({ b, compact = false }: { b?: RowBracket; compact?: boolean }) {
  if (!b?.flags.length && !b?.raises && !b?.breaks_target && !b?.completes?.length) return null;
  const warn = [b.completes?.length ? `Makes a two-card combo with ${b.completes.join(", ")}` : "", b.raises ? `Would make this a bracket ${LABEL(b.after!)} deck` : b.breaks_target ? "Goes over your bracket target" : ""].filter(Boolean).join(" · ");
  return (
    <span className="inline-flex flex-wrap items-center gap-x-2 gap-y-0.5">
      <BracketMarks flags={b.flags} compact={compact} />
      {warn && <span className="inline-flex items-center gap-1 text-[11px] text-gold" role="note"><IconAlertTriangle className="size-3.5" aria-hidden />{warn}</span>}
    </span>
  );
}

/** The deck's bracket in the header: gold with a warning icon above its target, green with a check at or below it. */
export function BracketBadge({ info, onClick }: { info: BracketInfo; onClick: () => void }) {
  const over = info.over_target.length > 0;
  const text = `${info.at_least ? "At least bracket" : "Bracket"} ${info.label}${info.target ? ` · target ${info.target}` : ""}`;
  return (
    <button className={`inline-flex cursor-pointer items-center gap-1 rounded-md px-1.5 py-0.5 text-sm outline-none hover:bg-raised focus-visible:ring-2 focus-visible:ring-accent ${over ? "text-gold" : info.target ? "text-ok" : "text-ink"}`}
      onClick={onClick} title={over ? "Over your target bracket: open the Brackets section" : "Open the Brackets section"}>
      {over ? <IconAlertTriangle className="size-4" aria-hidden /> : info.target ? <IconCheck className="size-4" aria-hidden /> : <IconScale className="size-4" aria-hidden />}
      {text}{over && <span className="sr-only"> (over target)</span>}
    </button>
  );
}

const RULES: [keyof BracketInfo["counts"], string][] = [["game_changers", "Game Changers"], ["fast_mana", "of them fast mana"], ["extra_turns", "Extra turns"], ["combos", "Two-card combos"], ["land_denial", "Mass land denial"]];

/** The Brackets section of the legality panel: why the deck is in its bracket, the target, and the combo check. */
export function BracketPanel({ deckId, info, onChanged, toast, onCard, onClose }: {
  deckId: number; info: BracketInfo; onChanged: () => void; toast: (m: string, err?: boolean) => void; onCard: (name: string) => void; onClose: () => void;
}) {
  const [busy, setBusy] = useState(false);
  const limits = info.limits[String(info.target ? Math.max(info.target, 2) : info.bracket)];
  const run = (p: Promise<unknown>) => { setBusy(true); p.then(onChanged).catch((e) => toast((e as Error).message, true)).finally(() => setBusy(false)); };
  const names = (cards: (string | string[])[]) => [...new Set(cards.flat())];
  const limit = (k: keyof BracketInfo["counts"]) => (k === "combos" ? (limits.combos ? null : 0) : limits[k]);
  const byMissing = new Map<string, string[]>();
  for (const p of info.spellbook.potential) byMissing.set(p.missing, [...(byMissing.get(p.missing) ?? []), p.have]);
  const missing = [...byMissing.entries()];
  return (
    <section className="mb-4 rounded-xl border border-line bg-surface p-4" aria-label="Commander Brackets">
      <div className="mb-2 flex items-center gap-2">
        <h3 className="text-sm font-semibold">
          {info.at_least ? "At least bracket " : "Bracket "}{info.label} · {NAME(info.bracket)}
          {info.over_target.length > 0 && <span className="ml-2 inline-flex items-center gap-1 font-normal text-gold"><IconAlertTriangle className="size-4" aria-hidden />over your bracket {info.target} target</span>}
        </h3>
        <button className="ml-auto flex size-6 items-center justify-center rounded-md text-mute hover:bg-raised hover:text-ink" aria-label="Close the Brackets section" onClick={onClose}><IconX className="size-4" /></button>
      </div>
      <p className="mb-3 text-xs text-mute">Brackets are a way to talk about power level before a game, not rules. This is the lowest bracket the deck's cards fit; synergy, tutors and how the deck feels are not measured. Agree the details with your table.</p>

      {info.reasons.length > 0 && (
        <ul className="mb-3 space-y-1">
          {info.reasons.map((r) => (
            <li key={r.rule} className="flex items-start gap-2 text-sm"><IconInfoCircle className="mt-0.5 size-4 shrink-0 text-gold" aria-label="Why" />
              <span>{r.message}{": "}{names(r.cards).map((n, i) => <span key={n}>{i > 0 && ", "}<button className="cursor-pointer text-accent hover:underline" onClick={() => onCard(n)}>{n}</button></span>)}</span></li>
          ))}
        </ul>
      )}

      <dl className="mb-3 grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-2" aria-label={`Counts against the limits of bracket ${info.target ?? info.label}`}>
        {RULES.map(([k, label]) => {
          const n = info.counts[k], max = limit(k), over = n !== null && max !== null && n > max;
          return (
            <div key={k} className="rounded-md bg-raised px-2 py-1.5">
              <dt className="text-[11px] text-mute">{label}</dt>
              <dd className={`flex items-center gap-1 text-sm font-medium tabular-nums ${over ? "text-gold" : ""}`}>
                {over && <IconAlertTriangle className="size-3.5" aria-label="Over the limit" />}
                {n === null ? "not checked" : n}{n !== null && <span className="text-xs font-normal text-mute">{max === null ? " (no limit)" : max === 0 ? " (none allowed)" : ` of ${max}`}</span>}
              </dd>
            </div>
          );
        })}
      </dl>

      {info.spellbook.potential.length > 0 && (
        <div className="mb-3 text-sm">
          <h4 className="mb-1 text-xs font-semibold text-mute">One card short of a two-card combo ({missing.length})</h4>
          <ul className="space-y-0.5">
            {missing.slice(0, 10).map(([card, partners]) => (
              <li key={card}><button className="cursor-pointer text-accent hover:underline" onClick={() => onCard(card)}>{card}</button>{" with "}{partners.join(", ")}</li>
            ))}
          </ul>
          <p className="mt-1 text-xs text-mute">{missing.length > 10 ? `And ${missing.length - 10} more. ` : ""}Adding any of these puts the deck in bracket 4 or above (two-card combos are allowed from bracket 4).</p>
        </div>
      )}

      <div className="flex flex-wrap items-end gap-4">
        <label className="block text-xs text-mute"><span className="mb-1 block">Target bracket</span>
          <Select className="field w-auto" value={info.target ?? ""} disabled={busy} onChange={(e) => run(api(`/decks/${deckId}`, { method: "PATCH", body: JSON.stringify({ bracket_target: e.target.value === "" ? null : Number(e.target.value) }) }))}>
            <option value="">No target</option>
            {[1, 2, 3, 4, 5].map((b) => <option key={b} value={b}>{b} · {BRACKET_NAMES[b]}</option>)}
          </Select></label>
        {info.spellbook.enabled ? (
          <div className="text-xs text-mute">
            <button className="btn-ghost" disabled={busy} onClick={() => run(api(`/decks/${deckId}/bracket/combos`, { method: "POST" }))}>{busy ? "Checking…" : "Check for combos"}</button>
            <span className="ml-2" role="status">
              {info.combos_checked ? `Checked${info.spellbook.fetched ? " " + new Date(info.spellbook.fetched * 1000).toLocaleDateString() : ""}${info.spellbook.stale ? ": Commander Spellbook could not be reached, this is a saved copy" : ""}` : "Combos not checked for this card list"}
            </span>
            <button className="ml-2 inline-flex cursor-pointer items-center gap-1 text-accent hover:underline" onClick={() => openExternal("https://commanderspellbook.com")}>Commander Spellbook <IconExternalLink className="size-3.5" aria-hidden /></button>
          </div>
        ) : (
          <div className="max-w-xl text-xs text-mute">
            <p>Two-card combos come from Commander Spellbook. Turning this on sends the card names of this deck (main deck and commander, nothing from your collection) to <code>backend.commanderspellbook.com</code> when you press <em>Check for combos</em>. Until then the bracket is a minimum.</p>
            <button className="btn-ghost mt-2" disabled={busy} onClick={() => run(api("/spellbook", { method: "POST", body: JSON.stringify({ enabled: true }) }))}>Turn on combo checks</button>
          </div>
        )}
      </div>
    </section>
  );
}
