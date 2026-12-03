// Scrybinder share service: keeps a share document for 30 days under a random id.
//   POST   /api/share            body = share document  -> {id, delete_token, expires}
//   GET    /api/share/:id        -> the document (CORS: the viewer only)
//   PUT    /api/share/:id        header X-Delete-Token, body = share document -> {id, expires}: same link, new cards, 30 more days
//   DELETE /api/share/:id        header X-Delete-Token   -> {ok}
//   Replies (only on a list whose sections carry `ask`, see validate.js): one KV key per reply, `req:<id>:<sec>:<card>:<h>`, the reply itself in the key's metadata
//   POST   /api/share/:id/requests            {sec, card, kind: want|have, name, contact, offers?, website?} -> {ok}   (anyone; CORS: the viewer)
//   GET    /api/share/:id/requests            header X-Delete-Token -> {requests: [...]}
//   DELETE /api/share/:id/requests/:rid       header X-Delete-Token -> {ok}
// GET /api/share/:id then also carries `counts` ({"<sec>:<card>": n}) when the list takes replies: never names or contacts.
// No accounts, no cookies, no logging of bodies. Bindings: SHARES (KV), RATE and RATE_REQ (optional rate limiters), VIEWER_ORIGIN, TTL_DAYS.
import { MAX_BYTES, validate } from "./validate.js";

const ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";
const ID_RE = /^[0-9A-Za-z]{12}$/;

const randomId = () => {
  const b = new Uint8Array(12);
  let out = "";
  while (out.length < 12) {
    crypto.getRandomValues(b);
    for (const x of b) if (x < 248 && out.length < 12) out += ALPHABET[x % 62];  // 248 = 62 * 4: no modulo bias
  }
  return out;
};
const sha256 = async (s) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)))].map((x) => x.toString(16).padStart(2, "0")).join("");
const same = (a, b) => {  // constant time for equal-length hex strings
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
};

const json = (body, status = 200, extra = {}) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", ...extra } });
const err = (status, message, extra) => json({ error: message }, status, extra);

// --- replies: a name and a contact left on a card of a list whose sections carry `ask` ---
const CARD_RE = /^[0-9A-Za-z-]{1,64}$/;
const RID_RE = /^(\d{1,2}):([0-9A-Za-z-]{1,64}):([0-9a-f]{16})$/;
const MAX_REPLY_BYTES = 4096, MAX_PER_LINK = 500, MAX_PER_CARD = 50, MAX_OFFERS = 10;
const ttlSeconds = (env) => Math.max(1, Number(env.TTL_DAYS) || 30) * 86400;
const clean = (v, max) => (typeof v === "string" ? v.replace(/[\u0000-\u001f\u007f]+/g, " ").replace(/\s+/g, " ").trim().slice(0, max).trim() : "");
const takesReplies = (doc) => doc.sections.some((s) => s.ask);

async function listReplies(env, id, prefix = "") {
  const out = [];
  let cursor;
  do {
    const r = await env.SHARES.list({ prefix: `req:${id}:${prefix}`, cursor });
    out.push(...r.keys);
    cursor = r.list_complete ? undefined : r.cursor;
  } while (cursor);
  return out;
}

// A reply belongs to a section and a card of the document as it is now: after an update that dropped or moved them it is stale.
const fits = (doc, sec, card, kind) => { const s = doc.sections[Number(sec)]; return !!s && s.ask === kind && s.cards.some((c) => c.id === card); };
const isStale = (doc, k) => { const [, , sec, card] = k.name.split(":"); return !fits(doc, sec, card, k.metadata?.kind); };

async function replyCounts(env, id, doc) {  // shortcut: one list() per view of a link that takes replies; the free KV plan allows about 1000 a day, cache them or use a Durable Object when that bites
  const counts = {};
  for (const k of (await listReplies(env, id)).filter((k) => !isStale(doc, k))) {
    const [, , sec, card] = k.name.split(":");
    counts[`${sec}:${card}`] = (counts[`${sec}:${card}`] || 0) + 1;
  }
  return counts;
}

async function repliesRoute(request, env, id, rid, cors) {
  if (request.method === "POST" && !rid) {
    if (!(request.headers.get("Content-Type") || "").toLowerCase().startsWith("application/json")) return err(415, "send application/json", cors);
    if (env.RATE_REQ) {
      const { success } = await env.RATE_REQ.limit({ key: request.headers.get("CF-Connecting-IP") || "unknown" });
      if (!success) return err(429, "too many replies, try again in a minute", cors);
    }
    if (Number(request.headers.get("Content-Length") || 0) > MAX_REPLY_BYTES) return err(413, "too big", cors);
    const raw = await request.text();
    if (new TextEncoder().encode(raw).length > MAX_REPLY_BYTES) return err(413, "too big", cors);
    let b;
    try { b = JSON.parse(raw); } catch { return err(422, "the body is not JSON", cors); }
    if (!b || typeof b !== "object" || Array.isArray(b)) return err(422, "send a JSON object", cors);
    if (b.website) return json({ ok: true }, 200, cors);  // honeypot: people never see this field, so nothing is kept
    const rec = await env.SHARES.get(id, "json");
    if (!rec) return err(404, "this link has expired or never existed", cors);
    const section = Number.isInteger(b.sec) ? rec.doc.sections[b.sec] : undefined;
    if (!["want", "have"].includes(b.kind) || section?.ask !== b.kind) return err(422, "this list does not take that reply", cors);
    if (typeof b.card !== "string" || !CARD_RE.test(b.card) || !section.cards.some((c) => c.id === b.card)) return err(422, "that card is not in the list", cors);
    const name = clean(b.name, 40), contact = clean(b.contact, 80);
    if (!name) return err(422, "write your name", cors);
    if (!contact) return err(422, "write a way to reach you", cors);
    let offers = [];
    if (b.kind === "want" && b.offers !== undefined) {
      if (!Array.isArray(b.offers)) return err(422, "offers: a list of cards", cors);
      offers = [...new Set(b.offers)];
      if (offers.length > MAX_OFFERS) return err(422, `offer up to ${MAX_OFFERS} cards`, cors);
      const mine = new Set(rec.doc.sections.filter((s) => s.ask === "have").flatMap((s) => s.cards.map((c) => c.id)));
      if (offers.some((o) => typeof o !== "string" || !mine.has(o))) return err(422, "you can only offer cards from the wants list", cors);
    }
    const key = `req:${id}:${b.sec}:${b.card}:${(await sha256(contact.toLowerCase())).slice(0, 16)}`;  // the same contact on the same card replaces its earlier reply
    const all = await listReplies(env, id);
    if (!all.some((k) => k.name === key)) {  // soft caps: KV is eventually consistent
      if (all.length >= MAX_PER_LINK) return err(429, "this list cannot take more replies", cors);
      if (all.filter((k) => k.name.startsWith(`req:${id}:${b.sec}:${b.card}:`)).length >= MAX_PER_CARD) return err(429, "this card cannot take more replies", cors);
    }
    const metadata = { kind: b.kind, name, contact, offers, at: new Date().toISOString() };  // KV keeps up to 1 KB of metadata per key and list() returns it: no read per reply
    if (new TextEncoder().encode(JSON.stringify(metadata)).length > 1000) return err(422, "that is too long", cors);
    await env.SHARES.put(key, "1", { expirationTtl: ttlSeconds(env), metadata });
    return json({ ok: true }, 200, cors);
  }

  const rec = await env.SHARES.get(id, "json");
  if (!rec) return err(404, "not found");
  if (!same(await sha256(request.headers.get("X-Delete-Token") || ""), rec.h)) return err(403, "wrong delete token");
  if (request.method === "GET" && !rid) {
    const requests = (await listReplies(env, id)).filter((k) => !isStale(rec.doc, k)).map((k) => {
      const [, , sec, card, h] = k.name.split(":");
      return { rid: `${sec}:${card}:${h}`, sec: Number(sec), card, ...k.metadata };
    });
    return json({ requests });
  }
  if (request.method === "DELETE" && rid) {
    let p = null;
    try { p = RID_RE.exec(decodeURIComponent(rid)); } catch { /* not a reply id */ }
    if (!p) return err(404, "not found");
    await env.SHARES.delete(`req:${id}:${p[1]}:${p[2]}:${p[3]}`);
    return json({ ok: true });
  }
  return err(405, "method not allowed");
}

const esc = (v) => String(v).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const KINDS = { deck: "Deck", list: "List", trade: "Trade", collection: "Collection" };
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

// The address people are given: chat apps (WhatsApp, Telegram, Discord) read the preview tags of THIS page, which they cannot do from the
// static viewer (it is the same page for every list), then people are sent on to the viewer. Everything from the document is escaped.
export function previewPage(id, doc, env) {
  const viewer = (env.VIEWER_URL || "https://nuno-f-rocha-alb.github.io/scrybinder/").replace(/\/?$/, "/");
  const target = `${viewer}?id=${id}`;
  let title = "Scrybinder share", desc = "A deck, list, trade or collection shared from Scrybinder.", image = `${viewer}og.png`;
  if (doc) {
    const lines = doc.sections.flatMap((s) => s.cards);
    const cards = lines.reduce((n, c) => n + c.qty, 0);
    const value = doc.prices ? lines.reduce((n, c) => n + (c.price || 0) * c.qty, 0) : null;
    title = doc.title.slice(0, 90);
    desc = [KINDS[doc.kind] || doc.kind, `${cards} ${cards === 1 ? "card" : "cards"}`, doc.meta?.format, value != null ? `about ${value.toFixed(2)} EUR` : null].filter(Boolean).join(" · ");
    if (doc.note) desc += ` — ${doc.note.replace(/\s+/g, " ").slice(0, 120)}`;
    const first = lines.find((c) => UUID.test(c.id));
    if (first) image = `https://cards.scryfall.io/art_crop/front/${first.id[0]}/${first.id[1]}/${first.id}.jpg`;  // the art of the first card (the commander of a deck)
  }
  const t = esc(`${title} · Scrybinder`), d = esc(desc.slice(0, 200)), u = esc(target), i = esc(image);
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>${t}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="${d}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Scrybinder">
<meta property="og:title" content="${t}"><meta property="og:description" content="${d}">
<meta property="og:url" content="${u}"><meta property="og:image" content="${i}"><meta property="og:image:alt" content="${esc(title)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="${t}"><meta name="twitter:description" content="${d}"><meta name="twitter:image" content="${i}">
<meta http-equiv="refresh" content="0;url=${u}"><link rel="canonical" href="${u}"></head>
<body style="font-family:system-ui,sans-serif;background:#0e1118;color:#e8e8ec;padding:2rem"><p>Opening <a style="color:#8b6cf0" href="${u}">${esc(title)}</a>…</p></body></html>`;
}

export async function handle(request, env) {
  const url = new URL(request.url);
  const page = url.pathname.match(/^\/s\/([0-9A-Za-z]{12})$/);
  if (page && (request.method === "GET" || request.method === "HEAD")) {
    const rec = await env.SHARES.get(page[1], "json");
    return new Response(request.method === "HEAD" ? null : previewPage(page[1], rec?.doc, env), {
      status: rec ? 200 : 404,
      headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=300", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
        "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; img-src https:" },
    });
  }
  const cors = env.VIEWER_ORIGIN ? { "Access-Control-Allow-Origin": env.VIEWER_ORIGIN, Vary: "Origin" } : {};
  const rq = url.pathname.match(/^\/api\/share\/([0-9A-Za-z]{12})\/requests(?:\/(.+))?$/);
  const m = rq || url.pathname.match(/^\/api\/share(?:\/([^/]+))?$/);
  if (!m) return err(404, "not found");
  const id = m[1];

  if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: { ...cors, "Access-Control-Allow-Methods": "GET, POST", "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Max-Age": "86400" } });
  if (rq) return repliesRoute(request, env, id, rq[2], cors);

  if (request.method === "POST" && !id) {
    if (!(request.headers.get("Content-Type") || "").toLowerCase().startsWith("application/json")) return err(415, "send application/json");
    if (env.RATE) {
      const { success } = await env.RATE.limit({ key: request.headers.get("CF-Connecting-IP") || "unknown" });
      if (!success) return err(429, "too many shares, try again in a minute");
    }
    if (Number(request.headers.get("Content-Length") || 0) > MAX_BYTES) return err(413, "too big");
    const raw = await request.text();
    if (new TextEncoder().encode(raw).length > MAX_BYTES) return err(413, "too big");
    let doc;
    try {
      doc = validate(JSON.parse(raw));
    } catch (e) {
      return err(422, e instanceof SyntaxError ? "the body is not JSON" : e.message);
    }
    const ttl = Math.max(1, Number(env.TTL_DAYS) || 30) * 86400;
    const token = [...crypto.getRandomValues(new Uint8Array(24))].map((x) => x.toString(16).padStart(2, "0")).join("");
    const newId = randomId();
    const expires = new Date(Date.now() + ttl * 1000).toISOString();
    await env.SHARES.put(newId, JSON.stringify({ doc, h: await sha256(token), expires }), { expirationTtl: ttl });
    return json({ id: newId, delete_token: token, expires });
  }

  if (id && !ID_RE.test(id)) return err(404, "not found", cors);

  if (request.method === "GET" && id) {
    const rec = await env.SHARES.get(id, "json");
    if (!rec) return err(404, "this link has expired or never existed", cors);
    return json(takesReplies(rec.doc) ? { ...rec.doc, counts: await replyCounts(env, id, rec.doc) } : rec.doc, 200, cors);
  }

  if (request.method === "PUT" && id) {  // the same link with the current cards: needs the delete token and gives the link a new 30 days
    const rec = await env.SHARES.get(id, "json");
    if (!rec) return err(404, "this link has expired or never existed");
    if (!same(await sha256(request.headers.get("X-Delete-Token") || ""), rec.h)) return err(403, "wrong delete token");
    if (!(request.headers.get("Content-Type") || "").toLowerCase().startsWith("application/json")) return err(415, "send application/json");
    if (Number(request.headers.get("Content-Length") || 0) > MAX_BYTES) return err(413, "too big");
    const raw = await request.text();
    if (new TextEncoder().encode(raw).length > MAX_BYTES) return err(413, "too big");
    let doc;
    try {
      doc = validate(JSON.parse(raw));
    } catch (e) {
      return err(422, e instanceof SyntaxError ? "the body is not JSON" : e.message);
    }
    const ttl = Math.max(1, Number(env.TTL_DAYS) || 30) * 86400;
    const expires = new Date(Date.now() + ttl * 1000).toISOString();
    await env.SHARES.put(id, JSON.stringify({ doc, h: rec.h, expires }), { expirationTtl: ttl });
    if (takesReplies(rec.doc)) await Promise.allSettled((await listReplies(env, id)).filter((k) => isStale(doc, k)).map((k) => env.SHARES.delete(k.name)));  // replies to cards or sections the update removed
    return json({ id, expires });
  }

  if (request.method === "DELETE" && id) {
    const rec = await env.SHARES.get(id, "json");
    if (!rec) return err(404, "not found");
    const token = request.headers.get("X-Delete-Token") || "";
    if (!same(await sha256(token), rec.h)) return err(403, "wrong delete token");
    await env.SHARES.delete(id);  // first: this is what makes the replies unreachable, whatever happens to them next
    if (takesReplies(rec.doc)) await Promise.allSettled((await listReplies(env, id)).map((k) => env.SHARES.delete(k.name)));  // shortcut: the free plan caps the operations of one request (about 50): the rest of a long list of replies expires on its own in 30 days
    return json({ ok: true });
  }
  return err(405, "method not allowed");
}

export default { fetch: (request, env) => handle(request, env) };
