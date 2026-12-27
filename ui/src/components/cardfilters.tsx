import type { ReactNode } from "react";
import { IconAdjustmentsHorizontal } from "@tabler/icons-react";
import { ManaCost } from "./mana";

const COLORS = ["W", "U", "B", "R", "G", "C"];
const NAME: Record<string, string> = { W: "White", U: "Blue", B: "Black", R: "Red", G: "Green", C: "Colourless" };

export type CardFilterValues = { text: string; type: string; colors: string[]; lo: string; hi: string };
export const NO_CARD_FILTERS: CardFilterValues = { text: "", type: "", colors: [], lo: "", hi: "" };
export const hasCardFilters = (f: CardFilterValues) => !!(f.text || f.type || f.colors.length || f.lo || f.hi);
/** The filters as the query parameters (and share filters) the backend takes; empty ones filter nothing. */
export const cardParams = (f: CardFilterValues) => ({ text: f.text, type: f.type, colors: f.colors.join(""), cmc_min: f.lo, cmc_max: f.hi });

export function FiltersButton({ active, open, onClick }: { active: boolean; open: boolean; onClick: () => void }) {
  return <button className={`btn-ghost ${active ? "!border-accent" : ""}`} aria-expanded={open} onClick={onClick}><IconAdjustmentsHorizontal className="size-4" />Filters{active ? " •" : ""}</button>;
}

/** The fields of the card filters, as cells of the caller's grid. `sort` is a cell of its own after the mana value; `extra` sits after the colours. */
export default function CardFilters({ value, onChange, canClear, onClear, sort, extra }: {
  value: CardFilterValues; onChange: (v: CardFilterValues) => void; canClear: boolean; onClear: () => void; sort?: ReactNode; extra?: ReactNode;
}) {
  const set = (v: Partial<CardFilterValues>) => onChange({ ...value, ...v });
  const { colors } = value;
  const toggle = (c: string) => set({ colors: colors.includes(c) ? colors.filter((x) => x !== c) : c === "C" ? ["C"] : [...colors.filter((x) => x !== "C"), c] });
  return (
    <>
      <label className="block text-xs text-mute"><span className="mb-1 block">Rules text</span><input className="field" value={value.text} onChange={(e) => set({ text: e.target.value })} placeholder="e.g. draw a card" /></label>
      <label className="block text-xs text-mute"><span className="mb-1 block">Type</span><input className="field" value={value.type} onChange={(e) => set({ type: e.target.value })} placeholder="e.g. legendary creature" /></label>
      <div className="text-xs text-mute"><span className="mb-1 block">Mana value</span>
        <span className="flex items-center gap-2">
          <input className="field" type="number" min={0} aria-label="Mana value from" placeholder="from" value={value.lo} onChange={(e) => set({ lo: e.target.value })} />
          <input className="field" type="number" min={0} aria-label="Mana value to" placeholder="to" value={value.hi} onChange={(e) => set({ hi: e.target.value })} /></span></div>
      {sort}
      <div className={`sm:col-span-2 ${sort ? "lg:col-span-3" : ""}`}><span className="mb-1 block text-xs text-mute">Colours (all of the chosen ones)</span>
        <span className="flex flex-wrap items-center gap-2" role="group" aria-label="Colours">
          {COLORS.map((c) => (
            <button key={c} aria-pressed={colors.includes(c)} aria-label={NAME[c]} title={NAME[c]} onClick={() => toggle(c)}
              className={`flex cursor-pointer items-center gap-1.5 rounded-lg border px-2 py-1 text-xs outline-none focus-visible:ring-2 focus-visible:ring-accent ${colors.includes(c) ? "border-accent bg-accent-soft text-ink" : "border-line text-mute hover:bg-raised"}`}>
              <ManaCost cost={`{${c}}`} />{NAME[c]}</button>
          ))}
          {extra}
        </span></div>
      <div className="flex items-end justify-end"><button className="btn-ghost !py-1 text-xs" disabled={!canClear} onClick={onClear}>Clear filters</button></div>
    </>
  );
}
