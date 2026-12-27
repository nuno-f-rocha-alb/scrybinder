# Changelog

All notable changes are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.9.1] — 2026-12-27

### Added
- The Collection page has the deck builder's card filters: rules text, type, colours and mana value, and can also be sorted by mana value or popularity. *Select all* and *Share* follow what the filters show ([#210](https://github.com/nuno-f-rocha-alb/scrybinder/issues/210)).
- A deck has a *Description / synergy* field on its page ([#211](https://github.com/nuno-f-rocha-alb/scrybinder/issues/211)).
- The Decks page can search decks by name or description, filter them by format and sort them by last change, name, age or cost to complete ([#212](https://github.com/nuno-f-rocha-alb/scrybinder/issues/212)).

### Changed
- Scanning is faster with the visual index, about three times with a graphics card and almost twice without one: the card name is read again only when the artwork does not settle the card, and those reads now run in parallel (also without the index).
- The tests no longer run on macOS in CI (they were slow). macOS can still be run from source, untested.
- The daily card data update is about four times faster, and the first import almost twice as fast.
- Documentation: the README is now a short front page (what Scrybinder does, its status and limits, how to install it, and every network connection), and the manual moved to [docs/USER-GUIDE.md](docs/USER-GUIDE.md), with the Scan modes, spare cards, sets, backups, snapshots and the other features it was missing. `SECURITY.md`, `docs/DATA.md`, `docs/BUILDING.md`, `CONTRIBUTING.md`, `NOTICE.md` and `ACCESSIBILITY.md` were brought up to date, and the screenshots were retaken.

## [0.9.0] — 2026-12-17

### Added
- Commander Brackets: a Commander deck shows the bracket its cards fit (Wizards of the Coast's guide) and why, you can set the bracket your table agreed on, Game Changers are marked in the deck, in search results and in suggestions, and adding a card that would raise the bracket or go over your target shows a warning. Two-card combos can be checked with Commander Spellbook, which is off until you turn it on in Settings (it receives the deck's card names when you press *Check for combos*). After a check, the Brackets section lists the cards that are one card short of a two-card combo, and adding a card that would finish one shows a warning.

### Fixed
- The Decks page no longer shows a second scroll bar next to the page's own one.

## [0.8.17] — 2026-12-07

### Added
- Commander decks: *Suggestions → Remove cards* lists the cards of the deck that fit it least, worst first: cards outside your commander's colours or not legal in Commander, then the ones fewest decks of this commander play on EDHREC (or, without EDHREC, the least popular overall), each with the reason and a *Remove* button. Basic lands and the Considering board are left out.

### Fixed
- Adding cards to a deck: after you clicked elsewhere (for example a card in the deck list) and the results closed, pressing Enter or clicking in the Filters did not bring the results back unless you changed a filter. Now it does.

## [0.8.16] — 2026-12-03

### Added
- Shared lists can take replies: tick *Let people reply from the link* when you share a list, and whoever opens it can press *I want this* on the cards you offer (offering cards from a wants list you paired with it) or *I have this* on the cards you are looking for, leaving a name and a contact. The page shows how many people said it, and you read and remove the replies under *Replies* on the list. Nothing in your collection changes, replies are kept up to 30 days and only you can read them. *(The share service has to be redeployed for this to work on the public service.)*

## [0.8.15] — 2026-11-20

### Added
- Cardmarket prices: for a printing with no Cardmarket product, the card's details and the edit panel of the collection now have *Find the Cardmarket product*: search Cardmarket's product list by name (or paste a product id), see each product's expansion, date, price and which cards already use it, and choose the right one. The choice prices the card and is kept when prices update; *Remove my choice* undoes it.
- Cardmarket prices: an optional *Also find Cardmarket products with MTGJSON* setting (downloads MTGJSON's identifiers, ~15 MB, once a day) prices more printings that Scryfall has no Cardmarket product for, such as The List cards.
- Scan from photos or a watched folder: every photo shows in the list as soon as it is dropped or found (with its picture and name, "Reading…" or "Waiting in the queue"), so you can see what is still being read, as with the camera.

## [0.8.14] — 2026-11-20

### Added
- Scan: the *Location for the scanned cards* field now lists the locations you already have as you type (you can still type a new one).
- Scan with the camera: every capture shows in the list the moment it is taken (with its picture and "Reading…" or "Waiting in the queue"), so you can carry on scanning while the cards are read and fix them later. The sound now plays when the capture is taken.
- Scan with the camera: a *Scan the card now* button scans what the camera sees right away, for a card it did not pick up or a read that got stuck.

### Fixed
- Cardmarket prices: with *Use Cardmarket prices* on, printings Scryfall gives no Cardmarket product (many extended, showcase and foil-only versions, and Star Trek or Warhammer extras) now get their price when the match is certain: the only product of that name in the set's own Cardmarket expansions, or a foil-only "★" twin of a card whose product is known. When it is not certain the card stays without a price.
- Scan with the camera: a capture that could not be read now says so instead of silently never appearing, and the captures already taken are still read when you stop the camera.

## [0.8.13] — 2026-11-14

### Added
- Playtest: a *Full screen* button (or the F key) makes the game cover the whole screen; Esc leaves it.
- A *Back to top* button appears at the bottom right of any long page once you have scrolled down.

## [0.8.12] — 2026-10-29

### Added
- Playtest: *Scry / surveil* lets you drag the cards (or use arrows) to reorder the cards you keep on top of the library.

### Fixed
- Playtest: tapping a card at the bottom edge of the table no longer flashes a scroll bar, and dragging the cards in *Scry / surveil* works in the app window.

### Changed
- Playtest: the play area has the shape of a real playmat (24 × 14 in), so a mat fills it without being cropped. The hand sits over the bottom of it, partly hidden, and a card grows to the preview size when you hover it. The Mulligan button stops once a keep would put the whole hand on the bottom.

## [0.8.11] — 2026-10-29

### Added
- Decks: under the cards, a collapsed *Tokens* line lists the tokens the cards of the deck make, with the cards that make each one, and a *Considering* line holds the maybeboard (as on Moxfield; the board is now called Considering). Tokens need the card database to be updated once (Settings) or the cached bulk file, which is read at start-up.
- Pauper decks: a *Metagame* tab (off until you turn it on) with the archetypes of MTGGoldfish or MTGTop8, their share of the metagame, a sample list each and how much of it you own, *Create deck* from a list, and *Popular cards*: the cards those lists play, most played first, with what you own and *Add*. The popular cards can be ranked for the main deck or the sideboard and limited to the colours of your deck, archetypes show how much of each list your deck already has (and can be ordered by it), and *Create deck* opens the new deck. *Matchups* analyses your deck against each archetype (what they play, what they bring against you, what of your deck that hits, what to bring in and what could come out) and suggests a sideboard that covers the metagame.
- Decks: **Bulk edit** opens a board (main deck, sideboard, commander, maybeboard) as text, one card per line like Moxfield: change a quantity, delete a line, paste a list or change a printing, then Save makes the deck match. Copies assigned to a card stay with it, and nothing is saved while a line cannot be read, so a misspelt name never removes a card.

### Fixed
- Decks: *Switch printing* on a card with copies assigned now sticks: the assigned copies that are not the new printing and finish go back to the collection (the deck used to keep showing the assigned copy's edition and foil, so you had to unassign first).

### Changed
- Importing a Moxfield link that Moxfield refuses (it blocks apps) now says so and tells you to paste the deck's Export text instead, rather than blaming a private deck.

## [0.8.10] — 2026-10-28

### Fixed
- Updating the card database (Scryfall and Cardmarket) no longer freezes the app: anything you saved while it ran used to wait until the whole import finished (about half a minute or more); it now waits a second at most.

### Changed
- Shared trades: the link page now looks like the Trades page, with what goes out on one side, what comes in on the other (picture, edition, finish, condition, price each and per line), the total of each side and the balance. Cards that are not in near-mint condition say so. A link already made shows the new page too; its cards just have no condition.

## [0.8.9] — 2026-10-27

### Fixed
- Cardmarket prices: a The List card whose name is in two of its Cardmarket expansions is now priced when one of them already belongs to another printing of that card (about 20 more cards).
- Settings: after Cardmarket prices are turned on, the card database panel no longer says "Done — 0 cards", and the date of the last update appears when it finishes.
- Decks: basic lands (snow ones too) in an ordinary printing are never "missing", even when the printing is chosen, as an imported deck always does. A full art, borderless, promo or showcase printing still counts like any card.

## [0.8.8] — 2026-10-27

### Added
- Settings > **Prices (Cardmarket)**: price your cards from Cardmarket's own price guide instead of the one price Scryfall passes on (off by default; ~45 MB a day from `downloads.s3.cardmarket.com`, nothing from your collection is sent). Choose whether the collection and the decks use Cardmarket's trend, average or low price; the card details show all three. It also prices about 650 of The List's cards that Scryfall has no price for.
- Collection > edit a card > **Change printing…**: move a row to another printing of the same card (and finish) without deleting and adding it again. Copies assigned to decks stay assigned; a row that ends up identical to another is merged into it.
- Deck > **Find copies**: the free copies you own of the cards the deck still needs, by the location they are in (so you can fetch them from the binder in one go), each with an **Add** button, or **Add all from here** per location.

### Changed
- Decks: a basic land with no printing chosen is never "missing" and never offered for assigning, whether you own it or not. Choose a printing (a full art, say) and it counts like any other card.

### Fixed
- Changes made while the card data is being updated (it runs by itself after start-up, for a minute or two) now say that Scrybinder is busy and to try again, instead of "Internal Server Error".

## [0.8.7] — 2026-10-27

### Added
- Scan > **Only these sets**: limit the scan to the sets you choose (e.g. PLST, The List), so it never names a card as another printing of the same card. A card with no printing in those sets comes out as not recognised.
- Deck > **Select** > **Edit**: one window to change the board, proxy, quantity and tags of every selected card at once (it replaces the **Move to…** menu).

### Security
- Updated the bundled `certifi` to 2026.10.23, which drops the eMudhra root certificates that browsers and Python no longer trust.

## [0.8.6] — 2026-10-27

### Added
- Deck > **Visual** tab: the deck as a picture, with the cards of each type stacked so that only their title bars show (every copy is its own strip), the commander first and the sideboard apart. Hover a card to see it in the side panel, click it to open it. **Download image** saves the whole deck as a PNG.
- Scan photos are now told apart by themselves (**Auto**, the new default): a binder page when several whole card outlines show, overlapping cards when few show and at least two titles can be read (Windows), otherwise one card. The One card, Binder page and Overlapping choices stay for when it guesses wrong. A fan with only one whole outline is still read as one card: choose Overlapping then.
- Deck > **Export list** and **Share** let you choose which cards go out by where they are: in your collection, in another deck, proxies, or missing.

### Fixed
- Clicking **Decks** in the menu while a deck is open goes back to the list of decks.
- Importing a deck from a link says whether the site refused the request (private deck, or the site blocking the app) or did not find the deck.

## [0.8.5] — 2026-10-25

### Added
- Scan > **Overlapping cards** (Photos and Folder tabs): a photo of cards laid in a fan or a column, each partly covered by the next, adds one entry per card. Each card is found by its title (read with Windows' own text recognition, so Windows only; half a title is enough) and the printing is confirmed by comparing the photo with the card images the app has downloaded (Settings > visual index). Entries whose title was read but not confirmed come out with low confidence, and an extra entry can appear where text on a card looked like a title (delete it). Experimental: the title of each card has to show.

## [0.8.4] — 2026-10-22

### Added
- Share links open with a preview in chat apps: the link the app gives out is now a small page of the share service (/s/<id>) with the title of the deck or list, the number of cards, and the art of its first card (the commander of a deck) as the picture, so WhatsApp, Telegram or Discord show them instead of a generic card; opening it sends you on to the viewer. The viewer address itself also has a general preview. Links made before this keep working but only get the general preview. The share service has to be redeployed (`cd share/worker; npx wrangler deploy`).
- Import > "Import a shared link or file": paste a Scrybinder share link (yours or someone else's) and it is imported like the downloaded file would be (a deck becomes a new deck, a list a list, a collection is added to a location; a trade is only for looking at). Only the id of the link is used: the app always asks the share service it is set up with.
- Share links: the viewer page has View (Grid, Compact, List), Group (as shared, type, colour, mana value, rarity, set) and Sort (name, mana value, price, quantity, set) controls, remembered between visits. New links carry the type, mana value, colours and rarity of each card for that; older links still open but offer only what they have.

### Fixed
- Share viewer: big lists no longer stop showing pictures after a while; the page loads the card images from Scryfall's image server instead of its rate-limited API.

## [0.8.3] — 2026-10-21

### Added
- Share links can be updated: the Share dialog of a deck, trade or list you already shared offers **Update link**, which puts the cards as they are now under the same address (and gives it 30 more days), and Import / Export > Shared links has an Update button on each link. Links made before this version cannot be updated. The share service has to be redeployed once (`cd share/worker; npx wrangler deploy`).
- Sharing a trade: a new "Include the cash" option (off by default) puts what was paid or received in the link, shown in the viewer next to the card prices. The other person and the note are still never sent.
- Trades: a card you own in several locations (for example one copy in two boxes) can go out as one line with the quantity you want: the copies are taken from every location where they are free, starting with the one you picked, and the line says where.
- Decks: when a copy you need is held by another deck, the "Copies and tags" dialog has a "Take from <deck>" button that moves the copy from that deck to this one (the other deck shows the card as missing again and the copy moves to this deck's location).
- Playtest: zoom the battlefield. The - / + buttons next to its title (and Ctrl + wheel over the table) make the whole table bigger, cards and playmat together, from 100% up to 300%; scroll to move around it. The window keeps its size and the zoom is remembered.
- Playtest playmats: Settings > Playmat sets the background of the Playtest table. Put your own images (png, jpg, webp) in the `playmats` folder of the data folder (an Open folder button is there), or use the art of any card (dimmed and slightly blurred, because Scryfall's art is small). A Dim slider keeps the cards readable; None brings back the plain table.
- Lists tab: make named lists of cards you pick (a trade binder, cards for sale, a wants list) and share them. Right-click a card in Cards, a deck or the deck search and choose "Add to a list…", or select several cards and press "Add to list"; a list can also hold cards you do not own, can be started from a location (a binder, a box or a deck), shows how many copies of each you own, and can be shared as a link, copied as text or saved as CSV. A shared list can be imported as a new list. A list is not a location: nothing moves in your collection.
- Share links: a Share button on decks, trades and the Cards page (the cards shown, or the ones you select) makes a link anyone can open in a web page, with the cards, quantities and, if you tick it, Cardmarket prices (never locations, notes, purchase prices or a trade's person and cash unless stated). The link works for 30 days and you can delete it earlier (Import / Export > Shared links). The viewer can copy the list as text or download a file that Scrybinder imports (a deck becomes a new deck, a collection is added to a location you choose). Needs the share service from `share/` deployed; it is not on by default.
- Trades tab: keep a record of in-person trades and sales. A trade is a pending draft (cards going out, cards coming in, who, a note and cash received or paid, with the net value at market prices) that changes nothing until you confirm it; then the cards going out leave your collection (never copies held by a deck) and the ones coming in are added. Confirmed trades stay in a history. A card going out can be one you own but never added to the collection (it is valued in the trade and nothing is taken out), the trade has a date you can set, an "Even out with cash" button, "Copy as text" for sending the offer, and the history can be filtered by person, note or date. In the picker, cards held by decks are marked and cannot be added.

### Fixed
- Trades: a new trade starts with today's date, and the calendar button of date fields is visible on the dark theme.
- Card search (Trades, Lists, Add): a card whose newest printing has no picture (for example an art series card) now shows the picture of a printing that has one, and an image that fails to load no longer flashes the browser's broken-image icon.

## [0.8.2] — 2026-10-21

### Changed
- Deck suggestions: an "Only what I don't own" filter shows only cards you have no copy of (it excludes "Only what I own" and "Only free copies").
- Playtest: rule warnings (they warn, never block): two legendary permanents with the same name (704.5j), a creature with toughness 0 or less (704.5f), an Aura that is not attached (704.5m) and more than seven cards in hand at the end step (514.1), with the rule number, an amber ring on the cards and an Ignore button. Toughness is read from the card database, so it needs a card-database update to show up for the 704.5f warning.
- Playtest: attach auras and equipment to a card: drop a card on another one (from the table or the hand), or right-click → Attach to… / Detach. The attached card shows under its host, follows it when it moves, and the host shows a "+n" badge; when the host leaves the table the attached cards stay where they were.
- Playtest: the table is free: drag the cards on the battlefield wherever you like (artifacts in the middle, creatures in front, auras under them) with no snapping, and the card you moved last stays on top; cards you play with a click land in a spot by type (creatures at the top, other permanents in the middle, lands at the bottom). Undo reverts positions.
- Playtest: dragging a card now works in the installed app (it uses its own pointer drag instead of the browser's); the opening hand is a window with Keep / Mulligan and the cards for the bottom picked in it; the game starts at upkeep and you draw on leaving it (in Commander the first player draws on turn 1 too); a bar shows the phases of the turn (untap and draw are automatic); keyboard shortcuts (D, N, Shift+N, U, Ctrl+Z, and T, G, E, H, B over a card); the hand is a fan with a zoom on hover, the card preview opens beside the card, the actions sit above the hand, the zones are rearranged to fit the screen, the images are sharper, scry also has surveil (send to the graveyard), and the right-click menu opens the card's details and rulings.
- Decks (grid view): the set and number, the finish, the quantity, the selection mark and the status icon sit at the bottom of the card, so they no longer cover its name and mana cost; the − / + buttons appear in the middle of the card on hover.
- Deck suggestions: click the title of a group (Creatures, Lands…) to fold or unfold it, and a "Fold all" button does every group. Which groups are folded is remembered, as in the Cards tab.

## [0.8.1] — 2026-10-19

### Added
- Collection: "Move to…" in the right-click menu of a card moves some or all of its copies to another location.
- Deck snapshots: a Restore button puts the deck back as it was in a snapshot (the deck as it is now is saved as a snapshot first, so you can come back to it). Tags and assigned copies are not part of a snapshot.
- Playtest: press and drag a card onto the table, the hand, the graveyard, exile, the library or the command zone; counters with a name of your own (right-click a card on the table); an "End playtest" button.
- Inside a set (Collection filtered by a set): a "Show missing" checkbox shows the printings you do not own, faded, after your cards.

### Changed
- Add cards: the search shows the cards as images (the newest printing of each); clicking one opens a window with all its printings, finish, quantity, condition, language, location and price, and it stays open to add another copy or printing.
- Releases now also publish the Linux build (`Scrybinder-X.Y.Z-linux-x64.tar.gz`, extract and run; no in-app updates on Linux).

### Fixed
- A restore staged in Settings is no longer skipped when Scrybinder is reopened while the old window is still shutting down: it waits up to 30 s for it, and Settings says when a restore is still waiting.
- The Sets page cards no longer overlap (the Missing button added in 0.8.0 broke their layout); the button now shows when you hover a set.

## [0.8.0] — 2026-10-18

### Added
- Deck snapshots: save a named copy of a deck's card list and compare it with the deck now (cards added, removed and changed, and what the change costs at today's prices).
- Settings: back up the database to a single file and restore a backup (checked first; applied at the next start, the current database is kept as `scrybinder.db.before-restore`).
- Playtest: +1/+1 and generic counters, tokens, undo, scry / peek at the top of the library and a zoom when you hover a card.
- Sets: a "Missing" button on each set lists the printings you do not own with the price to complete it (honouring Group printings and the location), to copy as text or download as CSV.
- Spare cards on the Collection page: the copies that are in no deck (a trade binder), with a "keep N of each card" setting, copy as text and CSV download.
- Shopping list on the Decks page: every card still missing across all your decks, with the decks that need it and the total in EUR; copy it as text for a Cardmarket want list or download it as CSV.
- Playtest: simulate many opening hands to see the share of keepable hands, the average lands in the opening seven and by turn 4, and how often every colour has a land by turn 4.
- Collection value over time: the value of your collection is noted each time the card prices are updated, and shown (a small line and the last days) under the total on the Collection page.
- Playtest: a commander can be sent back to the command zone from its right-click menu.

## [0.7.1] — 2026-10-17

### Added
- Playtest: the table follows the tournament layout (nonlands on top, lands below, tapped cards sideways), with the library, graveyard, exile and command zone on one side and a right-click menu to move cards.
- Playtest: search the library (to fetch a land with a fetch land, a tutor...) and shuffle it.

## [0.7.0] — 2026-10-17

### Added
- Playtest tab on a deck: goldfish alone with a shuffled library, opening hand, London mulligan, turns, battlefield with tapping, graveyard, exile and the command zone.
- Card size: Ctrl + mouse wheel over any card grid makes the cards bigger or smaller (fewer or more columns when the columns are fixed).
- Suggestions: a card size / columns control, and the card zooms when you hover it.

## [0.6.8] — 2026-10-17

### Added
- Suggestions can be sorted (popularity, synergy, name, color, mana value, owned first) and grouped (category, color, none).

### Fixed
- Suggestions: a card you own shows the printing you own instead of the newest one.

## [0.6.7] — 2026-10-17

### Added
- Commander decks have a Suggestions tab: cards for your commander from EDHREC (opt-in; inclusion %, synergy, and how many you own and have free), or from your own collection by popularity when it is off. Each card can be added to the deck.

### Changed
- Collection: all your cards load at once; the "Show more" button stopped at 500 cards and is gone.
- Dropdowns and location suggestions use the app's own styled lists instead of the browser's.

## [0.6.6] — 2026-10-16

### Added
- Collection: clicking a card shows its details (rules text, legality, rulings) under the edit fields, and a right-click menu item deletes it.
- Collection: the location filter takes several locations (checkboxes), and cards can be grouped by location (default), name, color, rarity, set or type. Outside the location grouping, the same card in several locations is one card with the quantity per location in its editor.
- Collection: locations can be deleted (their cards move to "(no location)" or are deleted with them) or merged (tick several in the location filter; the name starts as the first one ticked and can be changed).
- Every deck is also a location, `Deck: <name>` (`(2)`, `(3)`... for decks with the same name). Assigning copies to a deck card moves them there; unassigning, removing the card or the deck moves them to "(no location)". Adding the missing copies of a deck puts them in that location.
- Decks: select several cards (Select button or right-click) to add the missing copies to your collection, assign free copies, move them between boards or remove them in one go; right-click a deck for Open, Duplicate, Export, Move to folder and Delete.
- The deck badge on a collection card and the "In a deck" box in its editor open that deck on that card.
- Decks can be imported from a public Moxfield, Archidekt or ManaBox link.

## [0.6.5] — 2026-10-15

### Added
- Camera scan: when a read is ignored because it is the card still on the stand, a note says so and reminds you to press N before showing a foil. Each entry now shows whether it was identified by OCR only or by OCR + the visual model (DINOv2).

### Fixed
- Camera scan: the printed number and set at the bottom of the card are read at the same time as the name instead of after it. Same results; reading a card takes about 0.3 s less (median 0.64 s to 0.36 s on test cards).
- Camera scan: a card is captured after being still for 0.3 s instead of 0.4 s, about a tenth of a second less per card.
- Camera scan: captures are now read one at a time, in the order they were taken. A slow read of one card could finish after the next card and show up as a stray entry of the previous card.

## [0.6.4] — 2026-10-15

### Fixed
- Camera scan: a card read again right after itself (it stays on the stand) no longer adds a copy or an entry, in the list and in the confirm queue; the quantity is adjusted with − / + or by swapping to another card. Photos and folders still add identical cards.

## [0.6.3] — 2026-10-15

### Added
- Logs: every line of `scrybinder.log` (what the app prints: the web server, libraries) and a line at the start and at the normal end of each run in `crash.log` now have the time, like `app.log`. The "Loading weights" progress bars of the visual model are gone from the log. `app.log` now also says when the visual model is loaded (and how long it took), when the visual index opens or why it could not (with the full error), and when an index build starts, ends or fails.
- A visual index that could not be opened (for example a module that could not be read right after an update) is tried again, up to three times 30 seconds apart, instead of leaving the scan on OCR until the app is restarted.

### Fixed
- The results of the deck's add-cards bar can be closed: Escape, a click outside the bar or the X hide them (they come back when you search again or focus the box). With the bar fixed at the top they stayed over the cards.
- The right-click menu ignores a stray event (a second context-menu event, a scroll or a focus change) in the first instants after it opens, instead of closing; what it ignored, and why it closed, is written to `app.log` with the time, to find out why it closed by itself on some cards. A compact-view row keeps its height when the − / + buttons appear.

## [0.6.2] — 2026-10-15

### Added
- Decks: every card gets an edition by default: the one you own (most copies), else the cheapest. It applies to cards added from the search bar and to imported list lines without a set, and "Set editions" in the deck header fills the lines that have none yet (the printing of the copies assigned to them first).

### Fixed
- Card details of a deck: Prev / Next and the arrow keys follow the list as it is shown (its groups, sort and filter), not the order the cards are stored in.
- The right-click menu no longer closes by itself when opened near the bottom of a short window: it is placed inside the window (scrolling inside itself when taller than it), takes focus without scrolling the page, and scrolling the menu does not close it.
- Decks: a card follows the copies of your collection assigned to it: it shows their printing and finish (for example a foil you own) and their art when the deck has no printing chosen, instead of only what was picked on the line.
- Settings: the visual index no longer counts, as printings still to index, the ones Scryfall only has a placeholder image for (they can never be indexed).

## [0.6.1] — 2026-10-15

### Added
- Decks: every group of cards can be folded with a click on its title ("Fold all" / "Unfold all" next to the view options; the choice is remembered), and the bar to add cards stays at the top while you scroll the deck.
- Card details: "View details" (in the card menus of the decks, the collection, the Add page and a deck's card search) opens the card with its image, prices, rules text, printing, all its printings, legality in every format and its rulings (fetched from Scryfall the first time, then kept), with Prev / Next and the arrow keys.
- Decks: several lines of the same card, each with its own printing (for example basic lands in different arts). "Separate line" in the add bar and "Add one as a new line" in the card menu create a line of its own instead of adding to the existing one.
- Decks: a card now has a finish. Switch printing has a button per finish each printing comes in (Select, Select foil, Select etched), says how many of each finish you own, shows the card large when you point at it, and the deck shows the edition (set and number) and the finish of each card. Deck lists exported and imported keep both: `(SET) number` and `*F*` / `*E*` for foil and etched.

### Fixed
- In the list view of a deck the lands (which have no mana cost) lined up one column to the left of the other cards.
- Reversible cards (the same card on both faces, for example Blood Crypt ECL #349) are printings of their card again: they were missing from the printing lists. Existing collections are fixed at the next start.
- Decks: "Add this printing to collection…" (in the copies dialog and the card menu) adds copies of the printing and finish a card asks for, also when you own the card in another printing.
- Switch printing no longer shows a "Foil" badge on printings that merely exist in foil.

## [0.6.0] — 2026-10-15

### Added
- Collection: "New location" makes an empty location to move cards into later (it stays in the list while empty, and can be removed while it has no cards).
- A right-click menu also in the collection (grid and table), on the printings of the Add page and on the results of a deck's card search: edit, add a copy, add to a deck or board, select, copy the name, Scryfall and Cardmarket.
- Decks: a right-click menu on every card in every view (switch printing, add or remove one, move to another board, set as commander, add to another deck or to the collection, tags, details, copy the name, set the deck image, Scryfall and Cardmarket), with Alt+1 to Alt+4 shortcuts on the card under the pointer.
- Collection: a mark on the cards that are in a deck, the decks listed in the edit panel, and "Release and continue" when an edit, move or delete would take copies away from decks (also for bulk edit and delete).
- Decks: add the missing copies of a deck to your collection (all of them, or chosen cards), in a location you pick; they are assigned to the deck.
- Decks: choose the printing of a card from a list of all its printings (image, set, price, finishes, how many you own), with "Use cheapest" and a hint when you own another printing.
- A Code of Conduct (Contributor Covenant 2.1) and an accessibility statement with the known limitations and how to report a barrier, linked from the README.

### Fixed
- The mana curve chart grows to fill its card instead of leaving empty space under it.
- The summary bar of a deck is always pinned to the bottom of the window, whatever the number of cards.

## [0.5.1] — 2026-10-15

### Added
- Log files in the data folder: `app.log` (what the app does and every exception, including those of background threads and the web server) and `crash.log` (the Python stack of every thread when the process dies from a native crash). The camera logs when it opens, its first frame and why it stops.
- *Save a debug frame* on Scan → Camera, and every capture of the camera, save the whole frame with the outline the app found in `debug/` (the last 30 are kept), for reports about cards that are not detected.

### Fixed
- The live camera picture is no longer a continuous stream: in the installed app it went black while cards were still being read, and the page crashed when the camera was stopped.
- A card standing in a card dock is no longer captured again and again when the detector flips between the whole card and a part of it, and a card swapped in the same place is now read (the capture compares what is inside the outline).
- In the scan list, only identical cards in a row add up; a card read again after others is a new line instead of changing an entry far up the list. Identical lines still meet when the list goes into the collection. The line that just changed is outlined for a moment.

## [0.5.0] — 2026-10-13

### Added
- **Decks** (#33). A new *Decks* page to build decks from your collection and from cards you do not own, in folders.
  - Commander, Standard, Pioneer, Modern, Legacy, Vintage and Pauper have deck rules (banned cards, copy limits and their exceptions, deck size, singleton, commander eligibility and pairs, colour identity, game changers); the legality panel lists what is wrong.
  - Reserve **copies of your collection** for a card and see what is assigned, free, in other decks or missing, with the cost to complete. Tag a card **proxy** and it never counts as missing and never enters your collection. Changing a collection row that is assigned to a deck is refused, naming the decks.
  - Five views (List, Compact, Grid, Stacks, Spoiler), grouping by type, colour, mana value, tag or collection status, sorting, and a big card preview that follows the pointer.
  - Statistics: mana curve, colour symbols against land sources, types, tags, average mana value, price, and the chance of having enough lands by a given turn; the charts filter the list.
  - A search for cards to add (name, rules text, type, colours, mana value, only owned, only legal), and import and export of Moxfield / Archidekt / MTGO text lists.
  - The card rules come from the Scryfall file you already download; existing installs fill them in from the cached file at the next start (no new download).

### Fixed
- A console window no longer flashes the first time a photo is read (the Tesseract version check opened one).
- Rare "API misuse" errors when the page asked for several things at once (the shared database connection no longer caches statements).

## [0.4.4] — 2026-10-13

### Fixed
- Restarting after an update no longer flashes console windows (the helper script was started without a console, so each `ping`/`move` opened its own).

## [0.4.3] — 2026-10-13

### Fixed
- Exporting a CSV opens a native *Save as* dialog instead of the generic Edge downloads popup (#26).
- A second Scrybinder window opened while an update is being applied no longer undoes it (the swap holds a lock; a crashed update is still undone at the next start).

## [0.4.2] — 2026-10-13

### Fixed
- The updater could not replace `base_library.zip` while the app was running ("the process cannot access the file") and gave up; files Windows keeps locked are now put in place right after you press *Restart now*.

## [0.4.1] — 2026-10-13

### Fixed
- The updater undoes an update that was cut short (crash, power loss, closing the app) the next time Scrybinder starts, instead of leaving a half-replaced app.

## [0.4.0] — 2026-10-13

### Added
- In-app updater: *Settings → Updates* checks the releases on GitHub, downloads only the files that changed (up to three releases behind), verifies their SHA-256 and swaps them in while the app runs, undoing everything if a step fails; then *Restart now*. Optional *Check on start-up* (off by default) puts a dot next to Settings (#19).

### Fixed
- Update packages now include the new `manifest.json`, so the app folder's manifest matches the installed version after an update.

## [0.3.0] — 2026-10-13

### Added
- Optional GPU acceleration for the installed Windows app: *Settings → GPU acceleration* downloads the CUDA build of PyTorch (pinned and checksum-verified), tests it on your GPU, and uses it after a restart; Remove, `SCRYBINDER_NO_GPU=1` and any failure leave the app on the CPU (#9).
- Settings shows which device the visual model runs on.
- Import a Moxfield collection CSV (Import page, `POST /api/import/moxfield`); cards are matched by edition and collector number (#10).

### Changed
- Building the visual index reports progress while it computes vectors (it looked stuck after the first block) and Stop answers between batches (#12).
- README rewritten: install and update steps, binder pages, the visual index with measured timings, GPU acceleration, troubleshooting, and a security and privacy section.

### Fixed
- The Moxfield export wrote language codes (`en`); it now writes the names Moxfield uses (`English`), so it imports back.

## [0.2.0] — 2026-10-13

### Added
- Hover a card image in the scan list (captured photo, chosen printing, printing candidates) to see it enlarged.
- Update packages: each release also publishes `manifest.json` and `Scrybinder-X-update-from-Y.zip` with only the files that changed, instead of a ~1 GB download.
- Scan a whole binder page (up to 3×3 cards) from one photo: *Binder page (3×3)* option on the Scan page, `POST /api/scan/page`, one review-list entry per card (#1).

## [0.1.0] — 2026-10-12

First public release.

### Added
- Collection manager: search, filters, grid/table views with adjustable card size, side-panel editor, bulk edit/delete, per-set progress, group-by-illustration counts.
- Import/export: ManaBox (lossless), Moxfield, Cardmarket; automatic daily refresh of Scryfall bulk data and EUR prices.
- Scanning from photos, a watched folder or a live camera; editable scan list with merging of identical cards, foil entries, prices and running total.
- Visual identification with DINOv2 over a local index of Scryfall images (`scrybinder-index`), OCR tie-breakers, The List spark detection, promo-stamp tie-breaker, support for non-English and foil cards.
- `scrybinder-eval` for measuring accuracy on synthetic photos, logged scans and your own photos.
- Windows installer and portable build (Linux and macOS: run from source).
