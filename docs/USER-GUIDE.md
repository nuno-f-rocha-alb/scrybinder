# Scrybinder user guide

The manual for Scrybinder 0.9.0. For what the app is, how to install it and what it sends over the network, start with the [README](../README.md). How the recognition works inside is in [How it works](HOW-IT-WORKS.md); where your data lives is in [Data, storage and formats](DATA.md).

**Contents:** [Scanning](#scanning) · [Scanning overlapping cards](#scanning-overlapping-cards) · [Scanning a binder page](#scanning-a-binder-page) · [Reviewing the list](#reviewing-the-list) · [Your collection](#your-collection) · [Adding cards by name](#adding-cards-by-name) · [Importing and exporting](#importing-and-exporting) · [Decks](#decks) · [Trades, lists and sharing](#trades-lists-and-sharing) · [The visual index](#the-visual-index) · [GPU acceleration](#gpu-acceleration) · [Accuracy and limitations](#accuracy-and-limitations) · [Troubleshooting](#troubleshooting)

## Scanning

- **Photos** tab: drop or choose image files. **Folder** tab: watch a folder that another program saves into — only files that appear *after* you press Start are processed (what is already in the folder is ignored). **Camera** tab: a webcam or an HDMI capture card.
- **What the photos show** (Photos and Folder tabs): **Auto** is the default and tells, for every photo, a single card from a binder page (several whole card outlines) and from overlapping cards (few outlines and at least two titles that can be read, Windows only). If it guesses wrong, choose **One card**, **Binder page** or **Overlapping** yourself. For one card per photo: a plain background, light from the side, not from beside the lens.
- **Only these sets** (Scan page) limits the scan to the sets you choose (for example The List and its promo set), so a card is never named as another printing of the same card. A card with no printing in those sets comes out as not recognised.
- Live cameras: a fixed overhead stand and a stable light work best. Virtual cameras that only speak Media Foundation (for example Sony *Imaging Edge Webcam*) show a black picture to OpenCV — use a UVC webcam or an HDMI capture card instead.
- The capture triggers when a card stays still for 0.3 s and re-arms when it leaves the frame. Every capture shows in the list at once, marked as being read, so you can carry on with the next card. If the camera does not pick a card up (or a read is stuck), press *Scan the card now*. A card the camera reads again right after itself (it is still on the stand) is not counted twice: fix the quantity with − / +, or show another card.
- Photos and folders: identical cards in a row add up. `N` marks the next card as foil / a new entry (foil is not detected from the picture: press `N` before showing it). In the one-by-one confirmation mode (turn *List mode* off): `Enter` accept, `Esc` discard, `←`/`→` change printing, `F` foil, `C` condition, `L` language, `+`/`-` quantity.

## Scanning overlapping cards

**Experimental, and not yet tried by hand in the installed app.** Leave **Auto** on (or choose **Overlapping**) in the Scan page (Photos and Folder tabs) and drop a photo of cards laid in a fan (each partly covered by the next, side by side or stacked). Every card is found by its title, which the app reads with Windows' own text recognition (nothing is sent anywhere); half a title is enough, because card names are a closed list. The printing is then confirmed by comparing the photo with the card images the app has downloaded (the visual index). Cards whose title was read but not confirmed come out with low confidence. It is experimental and Windows only: the title of every card has to show, and a stray entry can appear where text on a card looked like a title, so check the list.

## Scanning a binder page

Leave **Auto** on (or choose **Binder page**) in the Scan page (it applies to the Photos and Folder tabs) and drop a photo of a whole binder page: up to 9 cards are found and each one lands in the review list as its own entry, with "N cards detected" shown after the upload.

- Shoot the page **upright** and as large as you can: photos are used up to 4500 px, and each card needs about 600 px of height to be read reliably. Keep the cards in their pockets.
- The pockets are found from their outline, and an empty pocket is told from a card by the light and dark bands of a card (title bar, art, text box), so a glossy empty pocket is not taken for one.
- Pages filled row by row (the last page of a binder) and pages with some empty pockets work, and a page holding a single card is read like a normal photo. Very strong reflections can hide a card.
- It was measured on black binders. On 10 real pages (73 cards) it found all 73 cards, counted no empty pocket, and 66 of the 73 names were right with the visual index; the rest were hard cards flagged "Please check".
- The live camera still reads one card at a time.

## Reviewing the list

Scanned cards wait in a temporary list; only **Add to collection** writes to your collection. Each entry shows your photo and the printing it was matched to — **hover either image to see it enlarged**, and open **Printing** to compare the other candidates (hover those too) when the read is flagged "Check the printing" or "Please check". Change finish, quantity, condition and language per entry. Identical entries add up.

## Your collection

The **Cards** page lists your collection as a grid or a table. Click a card to edit it; its rules text, legality in every format and rulings are shown under the fields. Right-click for the card menu (edit, add a copy, view details, add to a deck, select, delete, links).

- **Locations.** The location filter takes several locations at once (tick them; none ticked is all). *New location* makes an empty one. Tick two or more and choose *Merge the ticked locations…* to put their cards into one: the name starts as the first one you ticked and you can change it. The bin icon next to a location deletes it: its cards go to "(no location)" or are deleted with it (a copy of the deleted rows is saved in `data/trash`). The locations of decks (see [Decks](#decks)) cannot be merged or deleted: they go with the deck.
- **Filters.** *Filters* narrows the list by rules text, type, colours (all of the chosen ones) and mana value, the same as when searching for cards in a deck. *Select all* and *Share* act on what the filters show.
- **Group and sort.** Group by location (the default), name, colour, rarity, set, type or nothing, and sort by name, set, price, most recent, mana value or popularity. Outside the location grouping, the same card in several locations is one card with the total quantity; its editor lists the quantity in each location and lets you switch between them.
- **Cards in decks.** The deck mark on a card says it is in a deck; click it (or the deck's name in the editor) to open that deck on that card. Changing or deleting a row whose copies are assigned to a deck asks you to *Release and continue*.
- **Card size.** The size / columns control sits next to the sort. **Ctrl + mouse wheel** over any card grid in the app (collection, decks, suggestions, add) makes the cards bigger or smaller.
- **Change printing and move.** *Change printing…* in a card's editor moves a row to another printing of the same card and finish without deleting and adding it again (copies assigned to decks stay assigned; a row that ends up identical to another is merged into it). *Move to…* in the right-click menu moves some or all copies to another location.
- **Spare cards.** The *Spare cards* button lists the copies that are in no deck (a trade binder), with a *keep N of each card* setting; copy the list as text or download it as CSV.
- **Value over time.** The collection's value is noted each time the card prices are updated, and a small line with the last days sits under the total.
- **Sets.** The *Sets* page shows how much of each set you own; *Missing* on a set lists the printings you do not own with the price to complete it (it follows *Group printings* and the location), to copy as text or download as CSV.
- **Prices.** By default prices are the EUR (Cardmarket) values Scryfall passes on. *Settings → Prices (Cardmarket)* (off by default, see [the network table](../README.md#security-and-privacy)) prices your cards from Cardmarket's own price guide instead, using the trend, average or low price as you choose.
- **Backup.** *Settings → Backup & restore* saves the whole database (collection, decks, card data; not images, the visual index or logs) to one file, and restores one: the file is checked first, the restore is applied at the next start and the database it replaces is kept as `scrybinder.db.before-restore`.
- The whole collection loads at once; the images load as they scroll into view.

## Adding cards by name

The **Add** page finds a card by name and lets you pick the exact printing from every printing Scryfall knows. The search shows each card as one picture (its newest printing); clicking it opens a window with all its printings, and with the finish, quantity, condition, language, location and purchase price. It stays open so you can add another copy or another printing, and *Add to a deck…* puts the card in a deck instead.

![Choosing a printing on the Add page](images/add.jpg)

## Importing and exporting

| Format | Import | Export |
|---|---|---|
| **ManaBox** CSV | yes — lossless round trip (the Scryfall id is kept) | yes |
| **Moxfield** collection CSV | yes — it carries no Scryfall id, so each row is matched by **edition and collector number** (rows that cannot be matched are listed, not dropped silently) | yes (the location goes into `Tags`) |
| **Cardmarket** stock list | — | yes (condition and language mappings are approximate) |

Importing the same file twice adds the cards twice. A share link (yours or someone else's) can be pasted on the same page, or the file downloaded from it (`.scrybinder.json`) chosen: a deck becomes a new deck, a list a list, a collection goes into a location you choose. Deck lists are plain text and have their own import and export on the deck page (see [Decks](#decks)).

## Decks

The **Decks** page holds your decks, optionally in folders (one level; deleting a folder keeps its decks). A deck is its own list: it can hold cards you do not own, and what is missing is counted so you know what to buy.

- **Finding a deck.** The box at the top of the Decks page searches names and descriptions; next to it, filter by format and sort by last change, name, age or cost to complete.
- **Description.** The deck page has a *Description / synergy* field for how the deck works; it is saved when you leave it.
- **Building.** Create a deck (optionally from a pasted list), then search for cards to add: by name, with filters for rules text, type, colours, mana value and *only cards I own*. *Only legal* hides cards that are banned in the deck's format or outside the commander's colour identity. Each card sits in the **main deck, sideboard, commander** or **maybeboard** (the maybeboard never counts).
- **Formats.** Commander, Standard, Pioneer, Modern, Legacy, Vintage and Pauper have full deck rules; *Casual* has none. The legality panel (click the status in the bottom bar) lists what is wrong: banned or not legal cards, copy limits (with the exceptions for basic lands and cards like *Relentless Rats*), 60-card size and sideboard, and for Commander the 100 cards, singleton, who may be a commander and which pairs are allowed (Partner, Partner with, Friends forever, Background, Doctor's companion), colour identity and the number of game changers. Legality comes from the Scryfall data; Brawl, Oathbreaker and companions are not checked. (Commander Brackets are shown separately, see below.)
- **Your copies.** Click the status of a card to reserve **copies of your collection** for it. The status says whether a card is *assigned* (every copy is in this deck), *available* (you own free copies you can assign), *in other decks* (your copies are reserved elsewhere, and which) or *missing* (what you would have to buy, with its cost). A card tagged **proxy** is in the deck but is not a real copy: it never counts as missing and never enters your collection. Lowering or deleting a collection row that is assigned to a deck is refused, naming the decks (free the copies in the deck first); *Assign free copies* in the deck header reserves every free copy a deck still needs. When a copy you need is held by another deck, *Take from <deck>* in that dialog moves it over (the other deck shows the card as missing again).
- **Views.** List, Compact, Grid, Stacks (with *Every copy*) and Spoiler, grouped by type, colour, mana value, tag or collection status and sorted by name, mana value or price. The big card on the left follows the pointer and stays on the last card.
- **Statistics.** Mana curve, symbols against land sources per colour (with a warning when a colour has too few sources), types and tags, average mana value, price and cost to complete, and the chance of having enough lands or coloured sources by a given turn. Click a bar to see those cards.
- **Lists.** *Import list* and *Export list* use the common text format, `4 Lightning Bolt` or `1 Sol Ring (C21) 263 #ramp`, with `Commander`, `Deck`, `Sideboard` and `Maybeboard` sections; lines that match no card are listed. The first time, the card rules are filled from the card database you already downloaded (no new download). *Import list* and *New deck* also take a **link to a public deck** on Moxfield, Archidekt or ManaBox: the page is read once and the cards go into the same checked import.
- **Locations.** Every deck is also a location in your collection, `Deck: <name>` (`(2)`, `(3)`… for decks with the same name). Reserving copies for a deck card moves those copies there (a row is split when only some of it is reserved); freeing them, lowering the quantity or removing the card or the deck moves them to "(no location)". Nothing is moved by adding a card, and old reservations stay where they were until you change that card.
- **Visual, Find copies, Snapshots.** The *Visual* tab shows the deck as one picture, the cards of each type stacked so that only their title bars show, the commander first and the sideboard apart; *Download image* saves it as a PNG. *Find copies* lists the free copies you own of the cards the deck still needs, by the location they are in, with *Add* (or *Add all from here*) so you can fetch them from the binder in one go. *Snapshots* saves a named copy of the card list, compares it with the deck now (cards added, removed and changed, and what that costs at today's prices) and restores it (the deck as it is now is saved as a snapshot first; tags and assigned copies are not part of a snapshot).
- **Shopping list.** On the Decks page, *Shopping list* gathers every card still missing across all your decks, with the decks that need it and the total in EUR, to copy as text (for a Cardmarket want list) or download as CSV.
- **Selecting.** *Select* (or the card menu) lets you pick several cards and, in one go, add the missing copies to your collection, reserve free copies, move them between boards or remove them. Right-click a deck on the Decks page for Open, Duplicate, Export list, Move to folder and Delete.
- **Suggestions (Commander).** The *Suggestions* tab lists cards for your commander (or pair) with the share of decks that play them, their synergy, and how many you own and have free; *Add* puts one in the deck; *Remove cards* lists the cards already in the deck that fit it least (outside the commander's colours, not legal, or played by the fewest decks of this commander) with a *Remove* button. Sort by popularity, synergy, name, colour, mana value or owned first, group by category or colour, filter by what you own. It starts from your own collection by popularity; *Turn on EDHREC suggestions* asks `json.edhrec.com` for the commander's page (one request per commander, kept on your computer for a day; only the commander's name is sent). The data comes from [EDHREC](https://edhrec.com), which has no official API: if it changes, the tab says so and the collection list still works.
- **Commander Brackets.** A Commander deck shows its bracket (Wizards of the Coast's guide: Game Changers, extra turns, two-card combos, mass land denial) next to its format; the *Brackets* section says why and lets you set the bracket your table agreed on. Game Changers are marked in the deck, in search results and in suggestions, and adding a card that would raise the bracket or go over your target shows a warning (it never blocks anything). Two-card combos come from Commander Spellbook, off by default (*Settings*); without it the bracket is a minimum. After a check the section also lists the cards that are one card short of a two-card combo, and search results and suggestions say when a card would finish one. Brackets are a conversation tool, not rules.
- **Metagame (Pauper).** The *Metagame* tab of a Pauper deck lists the archetypes of [MTGGoldfish](https://www.mtggoldfish.com/metagame/pauper) or [MTGTop8](https://www.mtgtop8.com/format?f=PAU) with their share of the metagame, a sample list each and how much of it you own; *Create deck* makes a Pauper deck from a list. *Popular cards* shows the cards those lists play, most played first, for the main deck or the sideboard, limited to your deck's colours, with what you own and *Add*; archetypes show how much of their list your deck already has. *Matchups* goes through the field archetype by archetype: what they play, what they bring against you from the sideboard, which of your cards that hits, what to bring in and what could come out, and a suggested 15-card sideboard that covers the metagame by share. There are no win rates to read, so all of it is estimated from card text (graveyard cards, artifacts, fliers, burn, colours...): good to rank by, not to quote. It is off until you turn it on: Scrybinder then reads about 30 pages per source (a refresh takes a minute or two, one page a second), kept on your computer for a day; nothing from your collection is sent. The sites have no API, so if they change their pages the tab says it found nothing.
- **Playtest.** The *Playtest* tab goldfishes the deck alone: a shuffled library, opening hand with London mulligan, the turn phases, a free battlefield (drag cards anywhere, drop one on another to attach an aura or equipment), graveyard, exile, the command zone, scry and surveil, and rule warnings that only warn (704.5j, 704.5f, 704.5m, 514.1). The *−* / *+* buttons next to the battlefield title (or Ctrl + wheel) zoom the whole table, cards and playmat together, up to 300%. The *Full screen* button (or `F`) makes the Playtest cover the whole screen, and `Esc` leaves it. **Settings > Playmat** sets the table's background: your own images from the `playmats` folder of the data folder, or the art of any card (dimmed and a little blurred, because Scryfall's art is small).

## Trades, lists and sharing

- **Trades.** The *Trades* tab keeps a record of in-person trades and sales. A trade starts as a **pending draft**: the cards going out (picked from your collection, or cards you own but never added), the cards coming in, who, a note, a date and the cash received or paid, with the net value at market prices (or a price you set per card). A draft changes nothing. **Confirm** takes the outgoing copies out of your collection (never copies held by a deck; a card in several locations goes out from all of them) and adds the incoming ones; confirmed trades stay in a history with their prices frozen. *Even out with cash* sets the cash so the net is zero and *Copy as text* gives you the offer as plain text. There is no undo for a confirmed trade.
- **Lists.** The *Lists* tab holds named sets of cards you pick (a trade binder, cards for sale, a wants list). Right-click a card in *Cards*, in a deck or in the deck search and choose *Add to a list…*, or select several cards and press *Add to list*. A list can hold cards you do not own, shows how many copies of each you own, can start from a location (a binder, a box, a deck), and can be copied as text or saved as CSV. A list is not a location: it moves nothing, and a card can be in several lists.
- **Share links.** *Share* on a deck, a trade, a list or the *Cards* page (the cards shown, or the ones you select) makes a link. Nothing leaves your computer until you press *Create link*. The link opens a web page with the cards and their images (from Scryfall), with *Copy as text* and *Download JSON* (the app imports that file: a deck becomes a new deck, a collection is added to a location you choose, a list becomes a list). What is sent: cards, quantities and finishes, and only if you tick them Cardmarket prices, locations (collections) and a trade's cash. Never notes, purchase prices or the other person of a trade. A link works for 30 days; *Update link* puts the cards as they are now under the same address (and 30 more days), and *Import / Export > Shared links* lists your links with *Copy*, *Open*, *Update* and *Delete* (which also removes the copy from the share service). **Replies.** When you share a *list*, tick *Let people reply from the link*: whoever opens it can press *I want this* on the cards you offer (and tick cards of a wants list you paired with it that they would give), or *I have this* on the cards you are looking for, leaving a name and a contact. The page shows how many people said it, never who. You read the names and contacts, and remove any of them, under *Replies* on the list page. Nothing in your collection changes. Replies are kept on the share service for up to 30 days, only your computer can read them, and the page tells the visitor so. The share service is a small Cloudflare Worker and the page is a static site on GitHub Pages, both in [`share/`](../share/) with the steps to run your own.

## The visual index

The visual index is a local file of vectors (one for the whole card and some for its artwork) computed from Scryfall's card images with a DINOv2 vision model. It is what lets Scrybinder tell printings apart.

*Settings → Visual index*:

- **Build pilot index** — your collection, all reprints of those cards and a few thousand other printings (about 5,000–8,000 faces depending on your collection; 7,634 for the author's).
- **Build full index…** — every printing: ~112,000 images, ~12 GB of disk. It shows an estimate first and asks you to confirm.
- It can be **stopped and resumed**, and running it again only adds new printings (new sets).
- While it runs, Settings shows the counter and what is going on: *downloading images* (limited by Scryfall to 10 images per second) or *computing vectors* (the DINOv2 model).

How long it takes depends on where the model runs. The images always come from Scryfall at 10 per second, which is the floor:

| | One block of 2,048 faces | Pilot (~7,600 faces) | Full (~112,000 faces) |
|---|---|---|---|
| **CPU** (a 6-thread desktop CPU) | ~3.4 min download + ~13 min vectors | ~1 hour | ~15 hours |
| **NVIDIA GPU** | ~3.4 min: the download is the limit | ~13 minutes | ~3 hours |

The CPU figures were measured (0.38 s per face for the vectors on a 6-thread desktop CPU; yours will differ). The GPU figures are the download floor — the vectors are fast there — and a real data point agrees: on an RTX 5070 Ti, 2,064 faces took 5–6 minutes, almost all of it waiting for Scryfall.

Without the index, or without PyTorch, Scrybinder falls back to OCR-only identification. From source, or for scripting, the same job is available on the command line:

```bash
uv sync --extra vision
uv run scrybinder-index --pilot
uv run scrybinder-index --all
```

## GPU acceleration

The installed Windows app runs the visual model on the **CPU** (that is the PyTorch it ships). If you have an NVIDIA GPU, it can use it instead. In the installed app:

1. *Settings → GPU acceleration* shows your GPU and a button **Enable GPU acceleration (2.0 GB download)** (2.8 GB for drivers that stop at CUDA 12.8 or 12.9). The section only offers it when it finds an NVIDIA GPU whose driver supports CUDA 12.8 or newer.
2. Scrybinder downloads the CUDA build of PyTorch (version 2.14.1 for CUDA 13 drivers, 2.11.0 for CUDA 12.8–12.9) from `download.pytorch.org` into your data folder (`gpu/`), checks it against a checksum written in the program, unpacks it, and **tests it on your GPU** before keeping it. If anything fails, it deletes the download and the app stays as it was.
3. Restart Scrybinder. Settings then says **In use** and shows the GPU as the device the visual model runs on.
4. **Remove GPU support** deletes it (the removal completes when you restart). If a driver update ever breaks it, start Scrybinder with the environment variable `SCRYBINDER_NO_GPU=1` and it ignores the GPU build.

If you run from source instead: `uv sync --extra vision-cuda`.

## Accuracy and limitations

Measured on our own test photos (see [How it works](HOW-IT-WORKS.md#evaluation)): about 95 % of printings were right on a mixed set of 44 real photos after tuning on them, and 86 % (printing) / 97 % (illustration) / 96 % (top-5) on 300 synthetic photos with the full index. Most errors are the *same card printed identically* — The List vs the original, prerelease vs promo-pack stamps — where the image genuinely does not tell them apart; those are flagged for review.

### Speed and how sure the reading is

Measured on 300 synthetic photos (the same set as above, full index), reading each rectified card the way the live camera does. Test PC: AMD Ryzen 5 5600, RTX 5070 Ti (GPU on). Synthetic photos have noise, blur and glare, so they are slower to read than a clean card; use the times as a guide.

| | OCR + visual model | OCR only (no visual index) |
|---|---|---|
| Time per card, median | 0.97 s | 0.89 s |
| Time per card, mean / slowest 10 % | 1.9 s / 3.9 s | 1.8 s / 3.6 s |
| Right printing (top-1) | 85 % | 32 % |
| Right illustration | 98 % | 48 % |
| Right printing within the top 5 | 97 % | 53 % |

How much to trust a read — the confidence the app shows on each entry, with the share of reads it covers and how often the first suggestion was the right printing:

| Confidence | Share of reads | Right printing |
|---|---|---|
| High (OCR + visual model) | 61 % | 98 % |
| Medium | 20 % | 83 % |
| Low | 19 % | 47 % |

Check the Medium and Low entries before adding them; with High, the first suggestion was right in 98 out of 100 reads. Without the visual index (OCR only) 24 % of the reads find no card at all and only 18 % reach High, so build the index (Settings). The capture itself adds about 0.3 s (the card must be still) and the first card after opening Scan waits while the model loads (about 30 s on the test PC).

Known limits: Room/split cards (the artwork box does not exist), very strong holographic foils, serialized cards (identical art — you confirm), cards photographed through glare or sleeves, very dark borderless cards, sets newer than your card database or index, and non-Latin scripts for OCR (artwork still works). A live camera needs good light. Always glance at the list before adding.

## Troubleshooting

| Problem | What to do |
|---|---|
| **Building the visual index looks stuck** (the counter stays at 2000 or so) | On a CPU, computing the vectors of one block of 2,048 faces takes about 13 minutes (after its download). Newer versions show "computing vectors…" and the percentage. Try **Build pilot index** instead of the full one, or enable the GPU. Stop works and the work is kept in blocks. |
| Windows says the app is from an unknown publisher | The builds are not code-signed. *More info → Run anyway*; compare the file's hash with `SHA256SUMS`. |
| The app closes or misbehaves | It writes `app.log` (errors and what the camera did) and `crash.log` (the stack when the process dies from a native crash) in the data folder ([where](DATA.md)). Attach them when you report a problem. If the camera does not detect a card, press *Save a debug frame* (Scan → Camera) with the card in place: the whole frame and the outline the app found go to `debug/` in the data folder. |
| Scan reads names but never uses the artwork | The visual index is not built (or PyTorch is missing in a source build). *Settings → Visual index*. |
| **GPU acceleration** is not offered | It needs the installed Windows app, an NVIDIA GPU and a driver with CUDA 12.8 or newer. From source use `uv sync --extra vision-cuda`. |
| Settings says PyTorch **fell back to the CPU** | The GPU build is installed but CUDA did not start (often a driver problem). Update the NVIDIA driver, or press *Remove GPU support*, or start with `SCRYBINDER_NO_GPU=1`. |
| The folder watcher ignores my existing photos | By design it only processes files that appear after you press Start. Use the Photos tab for existing files. |
| A binder page gives the wrong number of cards | Shoot it upright, closer, without a strong reflection; a card with almost no detail can be missed. The list shows what was found, and you can add the rest by hand. |
| Camera shows a black picture | Virtual cameras that only speak Media Foundation (Sony Imaging Edge Webcam) do not work with OpenCV: use a UVC webcam or an HDMI capture card. |
| Tesseract not found (source builds) | Install it and put it on your `PATH`, or set `SCRYBINDER_TESSERACT` to the executable. |
| I want to start over | Close the app and delete the data folder (or just `index/` and `images/`, which can be rebuilt). Back up `scrybinder.db` first if you want to keep your collection. |
