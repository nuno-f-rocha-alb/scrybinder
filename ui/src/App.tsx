import { useEffect, useRef, useState } from "react";
import { IconAlertTriangle, IconArrowUp, IconCards, IconPlus, IconScan, IconArrowsExchange, IconList, IconSettings, IconStack2, IconSwitchVertical } from "@tabler/icons-react";
import { api, Status } from "./api";
import { Sidebar, SidebarFooter, SidebarGroup, SidebarHeader, SidebarItem, SidebarSection } from "./components/sidebar";
import Collection from "./pages/Collection";
import Decks from "./pages/Decks";
import Trades from "./pages/Trades";
import Lists from "./pages/Lists";
import Sets from "./pages/Sets";
import Scan from "./pages/Scan";
import Add from "./pages/Add";
import ImportExport from "./pages/ImportExport";
import Settings from "./pages/Settings";

const PAGES = { collection: "Cards", sets: "Sets", decks: "Decks", trades: "Trades", lists: "Lists", scan: "Scan", add: "Add", io: "Import / Export", settings: "Settings" } as const;
type Page = keyof typeof PAGES;
const ICON = { decks: IconStack2, trades: IconArrowsExchange, lists: IconList, scan: IconScan, add: IconPlus, io: IconSwitchVertical, settings: IconSettings };

export default function App() {
  const [page, setPage] = useState<Page>("collection");
  const [open, setOpen] = useState(true);
  const [filter, setFilter] = useState<{ set?: string; location?: string }>({});
  const [deckTarget, setDeckTarget] = useState<{ deckId: number; oracleId?: string; n: number } | undefined>();  // `n` makes a repeat of the same target reopen it
  const [decksN, setDecksN] = useState(0);  // clicking Decks again remounts it, which closes an open deck
  const [status, setStatus] = useState<Status | null>(null);
  const refresh = () => api<Status>("/status").then(setStatus).catch(() => {});
  useEffect(() => { refresh(); }, [page]);
  const main = useRef<HTMLElement>(null);
  const [far, setFar] = useState(false);  // scrolled down more than one screen: "Back to top" shows
  const measure = () => setFar(!!main.current && main.current.scrollTop > main.current.clientHeight);
  useEffect(measure, [page]);  // a page change may not fire a scroll event
  const toTop = () => {
    const m = main.current;
    if (!m) return;
    m.scrollTo({ top: 0, behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    m.focus({ preventScroll: true });  // the button is about to go: keep the keyboard focus on the page
  };

  const needBulk = status && status.cards_in_db === 0;
  return (
    <div className="flex h-full">
      <Sidebar>
        <SidebarHeader>
          <img src="/favicon.svg" alt="" className="size-7 shrink-0" />
          <span className="text-[15px] font-semibold tracking-tight">Scrybinder</span>
        </SidebarHeader>
        <SidebarSection>
          <SidebarGroup icon={<IconCards className="size-[18px]" stroke={1.75} />} label="Collection" active={page === "collection" || page === "sets"}
            open={open} onToggle={() => {
              if (page === "collection" || page === "sets") setOpen(!open);
              else { setFilter({}); setPage("collection"); setOpen(true); }
            }}>
            <SidebarItem active={page === "collection"} onClick={() => { setFilter({}); setPage("collection"); }}>Cards</SidebarItem>
            <SidebarItem active={page === "sets"} onClick={() => setPage("sets")}>Sets</SidebarItem>
          </SidebarGroup>
          {(["decks", "trades", "lists", "scan", "add", "io", "settings"] as const).map((p) => {
            const I = ICON[p];
            return <SidebarItem key={p} icon={<I className="size-[18px]" stroke={1.75} />} active={page === p} badge={p === "settings" && status?.update_available ? <span className="size-2 rounded-full bg-accent" title={`Scrybinder ${status.update_available} is available`} /> : undefined}
              onClick={() => { if (p === "decks") { setDeckTarget(undefined); setDecksN((n) => n + 1); } setPage(p); }}>{PAGES[p]}</SidebarItem>;
          })}
        </SidebarSection>
        <SidebarFooter>Card data and images © Scryfall<br />Scrybinder is not affiliated with Wizards of the Coast.</SidebarFooter>
      </Sidebar>
      <div className="relative flex min-w-0 flex-1 flex-col">
      <div className="relative flex min-h-0 flex-1 flex-col">
      {/* `relative` makes main the containing block of an absolute child (an sr-only label), so it scrolls here instead of adding a second scroll bar to the page */}
      <main ref={main} tabIndex={-1} onScroll={measure} className="relative min-h-0 flex-1 overflow-y-auto outline-none">
        {status && (needBulk || status.bulk_stale) && page !== "settings" && (
          <button onClick={() => setPage("settings")}
            className="flex w-full cursor-pointer items-center gap-2 border-b border-gold/30 bg-gold/10 px-6 py-2.5 text-left text-sm text-gold">
            <IconAlertTriangle className="size-4 shrink-0" />
            {needBulk ? "The card database is empty. Download the Scryfall bulk data in Settings to get started."
              : `The card database is ${Math.floor(status.bulk_age_days ?? 0)} days old. Update it in Settings.`}
          </button>
        )}
        <div className="mx-auto max-w-[2600px] p-6 min-[1800px]:px-10">
          {page === "collection" && <Collection key={`${filter.set}|${filter.location}`} initialSet={filter.set} initialLocation={filter.location}
            onOpenDeck={(deckId, oracleId) => { setDeckTarget({ deckId, oracleId, n: Date.now() }); setPage("decks"); }} />}
          {page === "sets" && <Sets onOpen={(set, location) => { setFilter({ set, location }); setPage("collection"); }} />}
          {page === "decks" && <Decks key={`${deckTarget?.n}|${decksN}`} target={deckTarget} />}
          {page === "trades" && <Trades />}
          {page === "lists" && <Lists />}
          {page === "scan" && <Scan />}
          {page === "add" && <Add />}
          {page === "io" && <ImportExport />}
          {page === "settings" && <Settings status={status} refresh={refresh} />}
        </div>
      </main>
      {far && <button onClick={toTop} aria-label="Back to top" title="Back to top"
        className="absolute bottom-4 right-6 z-30 cursor-pointer rounded-full border border-line bg-surface p-2.5 text-mute shadow-lg shadow-black/30 outline-none hover:bg-raised hover:text-ink focus-visible:ring-2 focus-visible:ring-accent">
        <IconArrowUp className="size-5" aria-hidden /></button>}
      </div>
      <div id="status-root" />  {/* a page can pin a bar here, under the scrolling area */}
      <div id="drawer-root" className="pointer-events-none absolute inset-0 z-40" />
      </div>
    </div>
  );
}
