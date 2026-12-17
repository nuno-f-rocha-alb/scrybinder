# Data, storage and formats

## Where things are stored

| Location | When |
|---|---|
| `./data` | running from a source checkout |
| `%LOCALAPPDATA%\Scrybinder` | installed Windows build |
| `~/Library/Application Support/Scrybinder` | installed macOS build |
| `~/.local/share/scrybinder` (or `$XDG_DATA_HOME/scrybinder`) | installed Linux build |
| `<app folder>/data` | portable zip: a `data` folder or a `portable.txt` next to the executable |
| `$SCRYBINDER_DATA` | overrides everything above |

Inside that folder:

| Path | Content |
|---|---|
| `scrybinder.db` | SQLite (WAL): the card data, your collection, decks (with snapshots and assigned copies), trades, lists, your share links (and their delete tokens), the collection's value history, Cardmarket matches, set totals, the scan log and settings |
| `bulk/` | the downloaded Scryfall bulk file |
| `images/{small,normal,large}/` | cached card images (the visual index uses `normal`, ~100 KB each); `images/art/` holds the card art used as a Playtest background |
| `icons/` | set icons (SVG), downloaded once each |
| `cardmarket/` | the Cardmarket price guide and product list, only with *Use Cardmarket prices* |
| `edhrec/`, `pauper/`, `spellbook/` | one-day caches of the EDHREC commander pages, the Pauper metagame pages and the Commander Spellbook answers, only if you turned those on |
| `playmats/` | your own playmat images for the Playtest (only files in this folder are used); `cache/playmats/` holds the resized copies |
| `update/` | files of an in-app update while it is being applied (empty otherwise) |
| `index/` | the visual index (vectors, `rows.db`, manifest) |
| `gpu/` | the CUDA build of PyTorch, only if you enabled GPU acceleration in Settings (~2 GB; Remove GPU support deletes it) |
| `captures/` | scan captures and `reads.json` (the unsaved scan list) |
| `debug/` | the last 30 whole camera frames (a raw JPEG, the same with the detected card outline drawn, and the outline's corners), saved each time the camera captures a card and by *Save a debug frame* on the Scan page; for reports about cards that are not detected |
| `trash/` | JSON copies of rows removed by bulk delete |
| `app.log` | what the app does and every error, including those of background threads and the web server (rotated, 1 MB, 3 old copies) |
| `crash.log` | the Python stack of every thread when the process dies from a native crash (a driver, a DLL), with a line (and the time) when each run starts and when it ends normally: a stack with no "ended normally" line after it belongs to the run that started above it |
| `scrybinder.log` | the program's own output in packaged builds that run without a console (the web server's lines, what libraries print); every line starts with the time |

**Back up** the database alone with *Settings → Backup & restore* (one file; images, the visual index and logs are not in it), or the whole folder by copying it while the app is closed (the database uses WAL, so copy `-wal`/`-shm` too, or use `sqlite3 scrybinder.db ".backup copy.db"`). `images/` and `index/` can be rebuilt; `scrybinder.db` and `captures/` cannot.

## Collection model

Rows are aggregated by (printing, finish, condition, language, location, altered, signed, misprint, proxy) with a quantity: the same card in two boxes is two rows, and *Move* merges rows automatically. The printing is always the Scryfall id of the exact printing. Prices are the EUR (Cardmarket) values from Scryfall's bulk data for the row's finish.

## Network use

| Host | What for |
|---|---|
| `api.scryfall.com` | bulk-data metadata (one call per update), set list |
| `*.scryfall.io` (cards, svgs) | card images and set icons, ≥ 100 ms apart |
| `api.github.com`, `github.com` | only when you check for updates (or *Check on start-up* is on): the list of releases and the update package (checksum verified) |
| `api2.moxfield.com`, `archidekt.com`, `manabox.app` | only when you import a deck from a link: the public deck at that link |
| `huggingface.co` | the DINOv2 weights, once, when the visual index is first used (source builds; the installed app ships them) |
| `download.pytorch.org` | the CUDA build of PyTorch, only if you press *Enable GPU acceleration* (checksum verified) |
| `downloads.s3.cardmarket.com` | only with *Use Cardmarket prices*: the price guide and product list, once a day (kept in `cardmarket/`; the product list is also searchable in a card's details, to pick its product by hand) |
| `mtgjson.com` | only with *Also find Cardmarket products with MTGJSON*: `cardIdentifiers.csv.gz` (~15 MB) once a day, for the Cardmarket product (`mcmId`) of printings Scryfall has none for; a product you pick by hand always wins |
| `www.mtggoldfish.com`, `www.mtgtop8.com` | only with the Pauper metagame turned on in a Pauper deck: the metagame page and one sample list per archetype (about 60 pages, one a second), kept in `pauper/` for a day; nothing from your collection is sent |
| `json.edhrec.com` | only with *EDHREC suggestions* turned on in a Commander deck: the commander's page (one request per commander, kept in `edhrec/` for a day); only the commander's name is sent |
| the share service (`*.workers.dev`) and viewer (`*.github.io`) | only when you press *Create link*, *Update* or *Delete* in the Share dialog (and when you open a list's *Replies*): the deck, trade or list you chose, kept 30 days; never notes, purchase prices, locations unless ticked, or a trade's person; replies to a shared list are kept up to 30 days and only your computer can read them |
| `backend.commanderspellbook.com` | only with *Check combos with Commander Spellbook* (Settings), and only when you press *Check for combos* in a Commander deck's Brackets section: the deck's card names and quantities (main deck and commander, nothing from your collection) in one POST (the answer's two-card combos and the ones one card short are kept); the answer is kept in `spellbook/` (named by a hash of the card list) for a day |

Scrybinder sends `User-Agent: Scrybinder/<version>` as Scryfall's guidelines require. It updates the bulk data at most once a day.

## Import / export

* **ManaBox** CSV — round trip is lossless (ManaBox id, condition, flags, price, date).
* **Moxfield** collection CSV — the location goes into `Tags`.
* **Cardmarket** stock list — by `cardmarketId`; condition and language mappings are approximate (NM→NM, LP→EX, MP→GD, HP→PL, DMG→PO). Cards without a `cardmarketId` or with a language Cardmarket has no code for are skipped. Check a small file before uploading stock.
