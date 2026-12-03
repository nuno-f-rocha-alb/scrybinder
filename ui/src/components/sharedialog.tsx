import { useEffect, useState } from "react";
import { IconCopy, IconExternalLink, IconRefresh, IconTrash } from "@tabler/icons-react";
import { api } from "../api";
import { Field, Modal, openExternal, useToast } from "./ui";
import { Select } from "./select";
import { DeckInclude, INCLUDE_ALL } from "./deckinclude";
import type { ListSummary } from "./addtolist";

type Summary = { configured: boolean; kind: string; title: string; lines: number; cards: number; bytes: number; existing: { id: string; url: string; expires_at: string | null; replies: boolean } | null };
type Made = { id: string; url: string; expires: string | null; lines: number; cards: number };
export type Shared = { id: string; kind: string; title: string; url: string; created_at: string; expires_at: string | null; can_update: boolean; ref: string | null; replies: boolean };
type Reply = { rid: string; card: string; card_name: string; kind: "want" | "have"; section: string; name: string; contact: string; offers: { id: string; name: string }[]; at: string };

const day = (s: string | null) => (s ? s.slice(0, 10) : "");
const copy = (text: string, toast: (m: string, e?: boolean) => void) => navigator.clipboard.writeText(text).then(() => toast("Link copied")).catch(() => toast("Could not copy", true));

/** Makes a share link for `spec` (what to share: {kind, deck_id | trade_id | list_id | ids | filters}). Nothing leaves the computer until "Create link". */
export default function ShareDialog({ spec, title, collection, onClose }: { spec: Record<string, unknown>; title: string; collection?: boolean; onClose: () => void }) {
  const [name, setName] = useState(title);
  const [note, setNote] = useState("");
  const [prices, setPrices] = useState(false);
  const [locations, setLocations] = useState(false);
  const [cash, setCash] = useState(false);
  const [pre, setPre] = useState<Summary | null>(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const [made, setMade] = useState<Made | null>(null);
  const [links, setLinks] = useState(false);
  const { toast, node } = useToast();
  const [include, setInclude] = useState(INCLUDE_ALL);
  const [chosen, setChosen] = useState(false);  // an update keeps the saved choice unless it is changed here
  const deck = spec.kind === "deck";
  const list = spec.kind === "list";
  const [replies, setReplies] = useState(false);  // people who open the link can answer "I want this" / "I have this"
  const [mode, setMode] = useState<"offer" | "looking">("offer");
  const [wantsId, setWantsId] = useState("");
  const [others, setOthers] = useState<ListSummary[]>([]);
  const [repliesChosen, setRepliesChosen] = useState(false);  // an update keeps what the link has unless it is changed here
  useEffect(() => { if (list && replies && !others.length) api<ListSummary[]>("/lists").then((l) => setOthers(l.filter((x) => x.id !== spec.list_id))).catch(() => {}); }, [list, replies]); // eslint-disable-line react-hooks/exhaustive-deps
  const replyFields = list ? { replies: replies ? mode : null, wants_list_id: replies && mode === "offer" && wantsId ? Number(wantsId) : null } : {};
  const what = deck ? { ...spec, include } : { ...spec, ...replyFields };  // a deck can leave out cards by where they are
  const body = { ...what, title: name, note, prices, locations, cash };

  useEffect(() => {
    if (deck && !include.length) { setPre(null); setErr(""); return; }
    let live = true;  // an older answer must not replace a newer one
    api<Summary>("/share/preview", { method: "POST", body: JSON.stringify({ ...what, prices, locations, cash }) }).then((r) => { if (live) { setPre(r); setErr(""); } })
      .catch((e) => { if (live) { setPre(null); setErr(e.message); } });
    return () => { live = false; };
  }, [JSON.stringify(what), prices, locations, cash]); // eslint-disable-line react-hooks/exhaustive-deps

  const create = async () => {
    setBusy(true);
    try { setMade(await api<Made>("/share", { method: "POST", body: JSON.stringify(body) })); setErr(""); }
    catch (e) { setErr((e as Error).message); } finally { setBusy(false); }
  };
  const update = async (id: string) => {  // the same link, with the cards as they are now and the options chosen here
    setBusy(true);
    try { setMade(await api<Made>(`/shares/${id}`, { method: "PUT", body: JSON.stringify({ title: name, note, prices, locations, cash, ...(deck && chosen ? { include } : {}), ...(list && repliesChosen ? replyFields : {}) }) })); setErr(""); }
    catch (e) { setErr((e as Error).message); } finally { setBusy(false); }
  };
  const old = pre?.existing;

  if (links) return <SharedLinks onClose={() => setLinks(false)} />;
  return (
    <Modal title="Share" onClose={onClose}>
      <h2 className="mb-1 text-lg font-semibold">Share a link</h2>
      <p className="mb-4 text-sm text-mute">A copy of the list is kept on the Scrybinder share service for 30 days. Anyone with the link can see it. Notes, locations, purchase prices{spec.kind === "trade" ? " and the other person" : ""} are never sent{collection ? " (locations only if you tick the box)" : ""}.</p>
      {!made && <div className="space-y-3">
        <Field label="Title"><input className="field" value={name} maxLength={200} onChange={(e) => setName(e.target.value)} /></Field>
        <Field label="Message for the viewer (optional)"><textarea className="field" rows={2} maxLength={1000} value={note} onChange={(e) => setNote(e.target.value)} /></Field>
        {deck && <DeckInclude value={include} onChange={(v) => { setInclude(v); setChosen(true); }} />}
        <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={prices} onChange={(e) => setPrices(e.target.checked)} />Include Cardmarket prices</label>
        {spec.kind === "trade" && <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={cash} onChange={(e) => setCash(e.target.checked)} />Include the cash (what was paid or received)</label>}
        {collection && <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={locations} onChange={(e) => setLocations(e.target.checked)} />Include where each card is (its location)</label>}
        {list && <div className="space-y-3 rounded-xl border border-line p-3">
          <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={replies} onChange={(e) => { setReplies(e.target.checked); setRepliesChosen(true); }} />Let people reply from the link</label>
          {!repliesChosen && old?.replies && <p className="text-sm text-mute">The link you already made takes replies. <b>Update link</b> keeps that unless you change it here.</p>}
          {replies && <>
            <Field label="These cards are"><Select className="field" value={mode} onChange={(e) => { setMode(e.target.value as "offer" | "looking"); setRepliesChosen(true); }}>
              <option value="offer">Cards I offer (people can say “I want this”)</option>
              <option value="looking">Cards I am looking for (people can say “I have this”)</option></Select></Field>
            {mode === "offer" && <Field label="What I am looking for (optional)"><Select className="field" value={wantsId} onChange={(e) => { setWantsId(e.target.value); setRepliesChosen(true); }}>
              <option value="">No wants list</option>{others.map((l) => <option key={l.id} value={String(l.id)}>{l.name} ({l.lines} lines)</option>)}</Select></Field>}
            <p className="text-sm text-mute">People who reply leave a name and a contact. Only you can read them (in Lists, under <b>Replies</b>) and they are kept up to 30 days.</p>
          </>}
        </div>}
        <p className="text-sm text-mute" aria-live="polite">{pre ? `${pre.cards} cards in ${pre.lines} lines (${Math.max(1, Math.round(pre.bytes / 1024))} KB) will be sent.` : err ? "" : "Checking…"}</p>
        {pre && !pre.configured && <p role="alert" className="text-sm text-gold">Sharing is not set up in this build: the share service has not been deployed yet (see share/README.md).</p>}
        {err && <p role="alert" className="text-sm text-danger">{err}</p>}
        {old && <p className="rounded-xl border border-dashed border-accent/50 p-3 text-sm">You already shared this (<span className="break-all text-mute">{old.url}</span>). <b>Update link</b> puts what you have now under the same address and gives it 30 more days; <b>Create a new link</b> makes a second one.</p>}
        <div className="flex flex-wrap gap-2">
          {old && <button className="btn-primary" disabled={!pre?.configured || busy} onClick={() => update(old.id)}>{busy ? "Updating…" : "Update link"}</button>}
          <button className={old ? "btn-ghost" : "btn-primary"} disabled={!pre || !pre.configured || busy} onClick={create}>{busy ? "Creating…" : old ? "Create a new link" : "Create link"}</button>
          <button className="btn-ghost" onClick={onClose}>Cancel</button>
          <button className="btn-ghost ml-auto" onClick={() => setLinks(true)}>Your shared links</button>
        </div>
      </div>}
      {made && <div className="space-y-3">
        <input className="field" readOnly value={made.url} aria-label="Share link" onFocus={(e) => e.currentTarget.select()} />
        <p className="text-sm text-mute">{made.cards} cards. The link works until {day(made.expires)}. You can update it later (same address) or delete it from "Your shared links".</p>
        <div className="flex flex-wrap gap-2">
          <button className="btn-primary" onClick={() => copy(made.url, toast)}><IconCopy className="size-4" />Copy link</button>
          <button className="btn-ghost" onClick={() => openExternal(made.url)}><IconExternalLink className="size-4" />Open</button>
          <button className="btn-ghost" onClick={onClose}>Done</button>
        </div>
      </div>}
      {node}
    </Modal>
  );
}

/** The links made from this computer, with Copy, Open and Delete (which also removes the copy from the share service). */
export function SharedLinks({ onClose }: { onClose?: () => void }) {
  const [list, setList] = useState<Shared[] | null>(null);
  const [busy, setBusy] = useState("");
  const { toast, node } = useToast();
  const load = () => api<Shared[]>("/shares").then(setList).catch((e) => toast(e.message, true));
  useEffect(() => { load(); }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const remove = async (s: Shared) => {
    if (!window.confirm(`Delete the link "${s.title}"? Anyone who has it will no longer be able to open it.`)) return;
    setBusy(s.id);
    try { await api(`/shares/${s.id}`, { method: "DELETE" }); toast("Link deleted"); await load(); } catch (e) { toast((e as Error).message, true); } finally { setBusy(""); }
  };
  const update = async (s: Shared) => {
    setBusy(s.id);
    try { await api(`/shares/${s.id}`, { method: "PUT", body: JSON.stringify({}) }); toast("Link updated: same address, the cards as they are now"); await load(); }
    catch (e) { toast((e as Error).message, true); } finally { setBusy(""); }
  };
  const expired = (s: Shared) => !!s.expires_at && s.expires_at < new Date().toISOString();
  const body = (
    <div>
      {onClose && <h2 className="mb-3 text-lg font-semibold">Your shared links</h2>}
      {!list && <p className="text-mute">Loading…</p>}
      {list && !list.length && <p className="text-mute">You have not shared anything yet.</p>}
      <ul className="space-y-2">
        {list?.map((s) => (
          <li key={s.id} className={`flex flex-wrap items-center gap-x-3 gap-y-1 rounded-xl border border-line bg-surface p-3 ${expired(s) ? "opacity-60" : ""}`}>
            <span className="min-w-0 flex-1 truncate font-medium">{s.title} <span className="font-normal text-mute">· {s.kind} · {expired(s) ? "expired" : `until ${day(s.expires_at)}`}</span></span>
            <button className="btn-ghost !py-1" onClick={() => copy(s.url, toast)} disabled={expired(s)}><IconCopy className="size-4" />Copy</button>
            <button className="btn-ghost !py-1" onClick={() => openExternal(s.url)} disabled={expired(s)}><IconExternalLink className="size-4" />Open</button>
            <button className="btn-ghost !py-1" onClick={() => update(s)} disabled={expired(s) || !s.can_update || busy === s.id}
              title={!s.can_update ? "Made by an older version: make a new link" : "Put the cards as they are now under this same link (30 more days)"}><IconRefresh className="size-4" />Update</button>
            <button className="btn-danger !py-1" onClick={() => remove(s)} disabled={busy === s.id} aria-label={`Delete ${s.title}`}><IconTrash className="size-4" />Delete</button>
          </li>
        ))}
      </ul>
      {node}
    </div>
  );
  return onClose ? <Modal title="Your shared links" onClose={onClose} wide>{body}<div className="mt-4"><button className="btn-ghost" onClick={onClose}>Close</button></div></Modal> : body;
}

/** What people answered on the links of a list ("I want this" / "I have this"): who, how to reach them, what they offer. Only this computer can read it (the link's secret token). */
export function Replies({ links, onClose }: { links: Shared[]; onClose: () => void }) {
  const [data, setData] = useState<Record<string, Reply[]> | null>(null);
  const [busy, setBusy] = useState("");
  const { toast, node } = useToast();
  const load = async () => {
    const out: Record<string, Reply[]> = {};
    for (const l of links) {  // one after another: they share one connection to the share service
      try { out[l.id] = await api<Reply[]>(`/shares/${l.id}/requests`); } catch (e) { out[l.id] = []; toast(`${l.title}: ${(e as Error).message}`, true); }
    }
    setData(out);
  };
  useEffect(() => { load(); }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const remove = async (l: Shared, r: Reply) => {
    setBusy(r.rid);
    try { await api(`/shares/${l.id}/requests/${encodeURIComponent(r.rid)}`, { method: "DELETE" }); toast("Reply removed"); await load(); } catch (e) { toast((e as Error).message, true); } finally { setBusy(""); }
  };
  return (
    <Modal title="Replies" onClose={onClose} wide>
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-lg font-semibold">Replies to your shared link{links.length > 1 ? "s" : ""}</h2>
        <button className="btn-ghost !py-1" onClick={() => { setData(null); load(); }}><IconRefresh className="size-4" />Refresh</button>
      </div>
      <p className="mb-4 text-sm text-mute">Names and contacts are kept on the share service for up to 30 days. Remove a reply if it is fake or done.</p>
      {!data && <p className="text-mute">Loading…</p>}
      {data && links.map((l) => {
        const rs = data[l.id] ?? [];
        const cards = [...new Set(rs.map((r) => `${r.kind}:${r.card}`))];
        return (
          <section key={l.id} className="mb-5">
            <h3 className="mb-2 font-medium">{l.title} <span className="font-normal text-mute">· {rs.length} {rs.length === 1 ? "reply" : "replies"}</span></h3>
            {!rs.length && <p className="rounded-xl border border-dashed border-line p-4 text-mute">Nobody has replied yet. Replies show up here when you open this page again.</p>}
            <ul className="space-y-3">
              {cards.map((k) => {
                const group = rs.filter((r) => `${r.kind}:${r.card}` === k);
                return (
                  <li key={k} className="rounded-xl border border-line bg-surface p-3">
                    <div className="mb-2 font-medium">{group[0].card_name} <span className="font-normal text-mute">· {group.length} {group[0].kind === "want" ? (group.length === 1 ? "person wants" : "people want") : (group.length === 1 ? "person has" : "people have")} this</span></div>
                    <ul className="space-y-2">
                      {group.map((r) => (
                        <li key={r.rid} className="flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
                          <b>{r.name}</b>
                          <span className="select-all break-all">{r.contact}</span>
                          {r.offers.length > 0 && <span className="text-mute">would give: {r.offers.map((o) => o.name).join(", ")}</span>}
                          <span className="text-mute tabular-nums">{r.at.slice(0, 10)}</span>
                          <button className="btn-danger ml-auto !py-1" disabled={busy === r.rid} aria-label={`Remove the reply of ${r.name} on ${r.card_name}`} onClick={() => remove(l, r)}><IconTrash className="size-4" />Remove</button>
                        </li>
                      ))}
                    </ul>
                  </li>
                );
              })}
            </ul>
          </section>
        );
      })}
      <div className="mt-4"><button className="btn-ghost" onClick={onClose}>Close</button></div>
      {node}
    </Modal>
  );
}
