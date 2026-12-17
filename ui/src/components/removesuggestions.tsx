import { useEffect, useState } from "react";
import { IconAlertTriangle, IconTrash } from "@tabler/icons-react";
import { api } from "../api";
import { CardImg, HoverZoom } from "./ui";
import { GridControls, sourceFor, useCardGrid } from "./cardgrid";
import { ManaCost } from "./mana";
import { BracketMarks } from "./bracket";
import type { RowBracket } from "../decks";

type Line = { id: number; oracle_id: string; name: string; mana_cost: string | null; quantity: number; image_id: string | null; problem: boolean; reason: string; bracket?: RowBracket };
type Result = { source: "edhrec" | "collection"; stale: boolean; commander: { names: string[] }; cards: Line[] };

/** The cards of a Commander deck that fit it least, worst first: outside the commander's colours or not legal, then the ones the commander's
 * EDHREC decks play least (or, without EDHREC, the least popular overall). Each can be taken out of the deck. */
export default function RemoveSuggestions({ deckId, onChanged, toast }: { deckId: number; onChanged: () => void; toast: (m: string, err?: boolean) => void }) {
  const [res, setRes] = useState<Result | null>(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(true);
  const [q, setQ] = useState("");
  const grid = useCardGrid();

  useEffect(() => {
    let live = true;
    setBusy(true); setErr("");
    api<{ enabled: boolean }>("/edhrec").then((r) => api<Result>(`/decks/${deckId}/suggestions?kind=remove&source=${r.enabled ? "edhrec" : "collection"}`))
      .then((r) => { if (live) setRes(r); }).catch((e) => { if (live) { setRes(null); setErr(e.message); } }).finally(() => { if (live) setBusy(false); });
    return () => { live = false; };
  }, [deckId]);

  const remove = (c: Line) => api(`/decks/${deckId}/cards/${c.id}`, { method: "DELETE" })
    .then(() => { setRes((r) => r && { ...r, cards: r.cards.filter((x) => x.id !== c.id) }); toast(`${c.name} removed from the deck`); onChanged(); }).catch((e) => toast(e.message, true));
  const shown = (res?.cards ?? []).filter((c) => c.name.toLowerCase().includes(q.trim().toLowerCase()));

  return (
    <div>
      {res && (
        <p className="mb-4 text-sm text-mute">
          {res.source === "edhrec" ? "Ranked by how few of this commander's decks on EDHREC play each card." : "Ranked by overall popularity. Turn on EDHREC suggestions in Add cards to rank by this commander's decks."}
          {" "}Cards outside the commander's colours or not legal in Commander come first.
          {res.stale && <span className="ml-2 text-gold" role="status">EDHREC could not be reached: using a saved copy.</span>}
        </p>
      )}
      {err && <p className="mb-4 rounded-xl border border-danger/40 bg-danger/10 p-3 text-sm text-danger" role="alert">{err}</p>}
      {busy && <p className="text-mute">Loading…</p>}
      {res && (
        <div className="mb-4 flex flex-wrap items-center gap-3">
          <input className="field w-56" placeholder="Search in the deck…" aria-label="Search in these cards" value={q} onChange={(e) => setQ(e.target.value)} />
          <GridControls g={grid} />
          <span className="text-xs text-mute tabular-nums">{shown.length} cards</span>
        </div>
      )}
      {res && !busy && shown.length === 0 && <div className="rounded-2xl border border-dashed border-line p-10 text-center text-mute">{res.cards.length ? "No card matches the search." : "There are no cards in the main deck to suggest removing."}</div>}
      <div ref={grid.setGridEl}>
        <div className="grid gap-4" style={grid.style}>
          {shown.map((c) => (
            <div key={c.id} className="flex flex-col">
              <HoverZoom className="relative" zoom={c.image_id ? <CardImg id={c.image_id} size="large" /> : null}>
                {c.image_id ? <CardImg id={c.image_id} size={sourceFor(grid.tilePx)} className="shadow-lg shadow-black/50" /> : <div className="flex aspect-[63/88] items-center justify-center rounded-[4.5%] bg-raised p-2 text-center text-xs text-mute">{c.name}</div>}
                {c.quantity > 1 && <span className="absolute right-1.5 top-1.5 rounded-full bg-black/80 px-2 py-0.5 text-xs font-semibold tabular-nums">×{c.quantity}</span>}
              </HoverZoom>
              <div className="mt-2 flex items-start justify-between gap-1 text-sm font-medium"><span className="min-w-0 truncate" title={c.name}>{c.name}</span><ManaCost cost={c.mana_cost} /></div>
              <div className={`flex items-start gap-1 text-xs ${c.problem ? "text-danger" : "text-mute"}`}>
                {c.problem && <IconAlertTriangle className="mt-0.5 size-3.5 shrink-0" aria-hidden />}<span>{c.reason}</span>
              </div>
              <BracketMarks flags={c.bracket?.flags} />
              <button className="btn-ghost mt-2 !py-1" onClick={() => remove(c)} aria-label={`Remove ${c.name} from the deck`}><IconTrash className="size-4" />Remove</button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
