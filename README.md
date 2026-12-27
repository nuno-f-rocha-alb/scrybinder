# Scrybinder

**Scan, identify and catalogue your Magic: The Gathering collection — locally, for free.**

Scrybinder is a desktop app that recognises the *exact printing* of each card you show to a camera (or drop in as a photo — even a whole binder page at once), lets you review the results in an editable list, and keeps your collection in a local database. On top of the collection it has decks tied to the cards you own, trades, lists, share links and a solo playtest. It imports and exports ManaBox, Moxfield and Cardmarket files, uses Scryfall for card data and shows Cardmarket prices in EUR. No account, no subscription, no telemetry: your collection never leaves your computer unless you create a share link.

[![CI](https://github.com/nuno-f-rocha-alb/scrybinder/actions/workflows/ci.yml/badge.svg)](https://github.com/nuno-f-rocha-alb/scrybinder/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/nuno-f-rocha-alb/scrybinder?include_prereleases)](https://github.com/nuno-f-rocha-alb/scrybinder/releases)

![Collection view](docs/images/collection.jpg)

<table>
  <tr>
    <td width="50%"><img src="docs/images/scan-list.jpg" alt="Scan list"><br><sub><b>Scan list</b> — scanned cards wait in an editable list; nothing touches your collection until you press Add.</sub></td>
    <td width="50%"><img src="docs/images/editor.jpg" alt="Card editor"><br><sub><b>Card editor</b> — quantity, finish, condition, language, location, purchase data, notes.</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/images/deck.jpg" alt="A Commander deck"><br><sub><b>Decks</b> — built from cards you own and cards you do not; legality, Commander Brackets and what is left to buy.</sub></td>
    <td width="50%"><img src="docs/images/sets.jpg" alt="Sets"><br><sub><b>Sets</b> — how much of each set you own, and what is missing.</sub></td>
  </tr>
</table>

[What it does](#what-it-does) · [Status and limits](#status-and-limits) · [How it compares](#how-it-compares) · [Download and install](#download-and-install) · [First steps](#first-steps) · [Security and privacy](#security-and-privacy) · [Build from source](#build-from-source) · [Contributing](#contributing) · **[User guide](docs/USER-GUIDE.md)**

## What it does

- **Exact-printing recognition.** The card name and set/number are read with OCR; the artwork and frame are matched against a local index of Scryfall images with a DINOv2 vision model. Promo stamps, The List cards, foils, borderless and showcase frames and non-English cards are handled, and uncertain reads are flagged — see [How it works](docs/HOW-IT-WORKS.md).
- **Photos, folders, a live camera — or a whole binder page.** Drop photos, watch a folder another program saves into, or point a webcam or capture card at your cards. One photo of a binder page adds up to nine cards at once.
- **Review before you commit.** Every scan lands in a list where you can change the printing, finish, quantity, condition and language. Hover a card image to see it enlarged; prices and a running total are shown.
- **A collection manager.** Search, filter, group and edit in bulk; locations; purchase price and date; per-set completion and what is missing; spare cards (the ones in no deck); the value of the collection over time; backup and restore.
- **Decks tied to your collection.** Commander and 60-card decks built from cards you own and cards you do not. The deck page checks legality, shows statistics, says which of your copies are in which deck and what is left to buy. Commander decks also get a *Commander Bracket*, card suggestions (EDHREC) and combo checks (Commander Spellbook), both off until you turn them on; Pauper decks get a metagame view; every deck has a solo playtest.
- **Trades, lists and share links.** Keep a record of in-person trades and sales (nothing changes in your collection until you confirm), make lists of cards to trade, sell or want, and share a deck, a trade, a list or part of your collection as a link anyone can open in a web page.
- **Import / export.** ManaBox (lossless round trip), Moxfield and Cardmarket files; deck lists as text, or from a public Moxfield, Archidekt or ManaBox deck link.
- **Private by design.** Everything is stored in a local SQLite database; there is no account and no tracking. Every network connection is listed [below](#security-and-privacy) and most are off until you turn them on.

The full manual is the [user guide](docs/USER-GUIDE.md).

## Status and limits

Scrybinder is a hobby project. Read this before you rely on it:

- **It is free and open source** (MIT), a fan project that is not affiliated with Wizards of the Coast or Scryfall, and there is no paid tier.
- **Windows 10/11 is the supported platform:** it is what is tested by hand, and it has the installer and in-app updates. A **Linux** build is published, built in CI and not tested by hand, with no in-app updates. **macOS has no installer or build**: it can be run from source, and it is not tested, by hand or in CI.
- **The Windows builds are not code-signed**, so SmartScreen warns on first run. Compare the file with `SHA256SUMS` ([how](#download-and-install)).
- **The download is big** (about 1.2 GB) because it ships Python, Tesseract, PyTorch for the CPU and the DINOv2 model. Updates are a few tens of MB.
- **It needs a one-off set-up:** download the card database (~80 MB) and build the visual index. On a CPU the recommended *pilot* index takes about an hour; an NVIDIA GPU makes it much faster. Without the index it only has OCR to go on, and the right printing is found far less often (32 % against 85 % in our test).
- **Recognition is good, not perfect.** About 95 % of printings were right on 44 real photos (tuned on them, so optimistic) and 86 % on 300 synthetic photos with the full index. Most errors are the *same card printed identically* (The List against the original, prerelease against promo pack); those are flagged for review. Always glance at the list before you press Add. Numbers and known limits: [Accuracy and limitations](docs/USER-GUIDE.md#accuracy-and-limitations).
- **Scanning overlapping cards is experimental** (Windows only, not yet tried by hand in the installed app). **Binder pages** were measured on black binders only.
- **Commander Brackets are new in 0.9.0.** A bracket is a conversation tool, not rules; the combo check (Commander Spellbook) is off until you turn it on.
- **Some features read websites that have no official API** (EDHREC, MTGGoldfish, MTGTop8, Moxfield, Archidekt, ManaBox deck links). They are off by default or only run when you ask, and if a site changes its pages the feature says so instead of guessing.
- **The share service has a daily quota.** Share links are kept on a small service running on Cloudflare's free plan, which allows about 1,000 new or updated links (and replies) a day for everybody together. On a very busy day *Create link* can fail until the next day (UTC). Only sharing is affected: the rest of the app does not use that service.
- **Prices are indicative.** They come from Scryfall's data (Cardmarket, EUR) or, if you turn it on, Cardmarket's own price guide.
- **Not covered:** deck rules for Brawl, Oathbreaker and companions; a phone app (the camera is a PC webcam or capture card); accounts or cloud sync; per-card price history (only the value of your whole collection over time); a rules engine (the Playtest is a free table for goldfishing alone, and its rule warnings only warn). The interface is in English and designed for a desktop window.

## How it compares

| | Scrybinder | [LoreFetch](https://github.com/jnapoli87/LoreFetch) |
|---|---|---|
| Runs on | Windows installer; Linux build; macOS from source | Windows |
| Account / subscription | none | none |
| Network | card database and images from Scryfall, then only what you turn on | none after install |
| Keeps | a collection database (SQLite) with decks, trades and lists; CSV export | CSV files, one per scanning batch |
| Licence | MIT | GPL-3.0 |

ManaBox, Delver Lens, Moxfield and Archidekt are phone and web services. Scrybinder is a PC program that keeps your data in a local file, reads and writes their files (ManaBox and Moxfield CSVs, deck lists and public deck links) and is meant to be used alongside them, not to replace them.

## Download and install

Get the latest build from the [Releases page](https://github.com/nuno-f-rocha-alb/scrybinder/releases). Windows 10/11 is what is tested and what has an installer and in-app updates. A **Linux** build is published too (a tar.gz, [see below](#linux-and-macos)); on macOS you [build from source](#build-from-source).

| File | What it is | Size |
|---|---|---|
| `Scrybinder-X.Y.Z-windows-setup.exe` | **Installer.** Installs for your user (no administrator needed) in `%LOCALAPPDATA%\Programs\Scrybinder`, adds a Start-menu shortcut (and an optional desktop one) and an uninstaller. Your data lives in `%LOCALAPPDATA%\Scrybinder`. | ~1.2 GB |
| `Scrybinder-X.Y.Z-windows-portable.zip` | **Portable.** Extract anywhere and run `Scrybinder.exe`. Your data stays in a `data` folder next to it, so it can live on a USB stick. | ~1.3 GB |
| `Scrybinder-X.Y.Z-linux-x64.tar.gz` | **Linux (x86-64).** Extract it and run `Scrybinder/Scrybinder`. Built in CI and not tested by hand; no in-app updates (see [Linux and macOS](#linux-and-macos)). | ~0.7 GB |
| `Scrybinder-X.Y.Z-update-from-A.B.C.zip` | **Update package** from the previous version (not an installer): see [Updating](#updating). | tens of MB |
| `manifest.json` | the SHA-256 of every app file (used to build update packages) | <1 MB |
| `SHA256SUMS` | checksums of all the files above | tiny |

Both Windows builds are self-contained: they include Python, Tesseract (OCR), PyTorch for the CPU and the DINOv2 model, so identification works offline once the card database and the visual index are built.

**First launch warning.** The binaries are not code-signed, so Windows SmartScreen may warn the first time (*More info → Run anyway*). To check that a download is intact, compare its hash with `SHA256SUMS`:

```powershell
Get-FileHash .\Scrybinder-X.Y.Z-windows-setup.exe -Algorithm SHA256
```

If your system has no native web view, Scrybinder opens in your browser instead.

### Updating

**In the app:** *Settings → Updates → Check for updates*, then *Update now* and *Restart now*. Scrybinder downloads only the files that changed (up to three releases behind; further back it points you to the installer), checks each one against the release's checksums, and swaps them in while it runs (the few files Windows keeps locked while the app is open are put in place by a small script after you press *Restart now*). If anything fails it puts everything back, and if Scrybinder is closed or crashes in the middle of an update, the next start undoes the unfinished update. *Check on start-up* is off by default. This needs the installed (or portable) Windows app in a folder you can write to. Uninstalling afterwards may leave a few files behind in the app folder.

**By hand:** you do not have to download the whole installer again either. Each release has an update package for the version before it:

1. Close Scrybinder completely (check the system tray).
2. Download `Scrybinder-X.Y.Z-update-from-A.B.C.zip` — `A.B.C` must be the version you have now (Settings shows it).
3. Extract it **into the app folder** — `%LOCALAPPDATA%\Programs\Scrybinder` for the installer, or the folder with `Scrybinder.exe` for the portable zip — and choose to replace the files.
4. Delete the files listed in the `UPDATE.txt` inside the zip (if it lists any), and start Scrybinder.

Your collection, images and index are never touched. The package only works on top of the version it names: to jump over several versions, use the full installer — it keeps your data too.

### Linux and macOS

**Linux** has a ready-made build, `Scrybinder-X.Y.Z-linux-x64.tar.gz` on the Releases page: extract it and run `Scrybinder/Scrybinder`. It is built in CI and nobody tests it by hand, and **it does not update itself**: to update, download the new tarball and extract it over the old folder (your data is kept in `~/.local/share/scrybinder`). **macOS** has no build and is not tested; you can run it from source. See [Build from source](#build-from-source). Install Tesseract yourself (`sudo apt install tesseract-ocr`, `brew install tesseract`).

## First steps

1. **Download the card database.** *Settings → Update bulk data now* fetches Scryfall's "Default Cards" file (~80 MB) once. Scrybinder refreshes it automatically at start-up when it is more than a day old, which is how prices stay current.
2. **Build the visual index (recommended).** Without it Scrybinder identifies cards from OCR only; with it, the artwork decides — including cards whose text OCR cannot read. *Settings → Visual index → Build pilot index* is enough to start ([details and timings](docs/USER-GUIDE.md#the-visual-index)).
3. **Import what you have (optional).** *Import / Export* takes a ManaBox or a Moxfield CSV.
4. **Scan.** *Scan* → drop photos, watch a folder or start a camera. Check the list, set the location, press **Add to collection**.
5. **Speed it up (optional).** If you have an NVIDIA GPU, *Settings → GPU acceleration → Enable* makes the index much faster to build ([how](docs/USER-GUIDE.md#gpu-acceleration)).

Everything else — the collection, decks, trades, lists and sharing, and what to do when something goes wrong — is in the [user guide](docs/USER-GUIDE.md).

## Security and privacy

- **Your data stays on your computer.** Everything is stored in one folder: `data/` when run from source, `%LOCALAPPDATA%\Scrybinder` (Windows), `~/Library/Application Support/Scrybinder` (macOS) or `~/.local/share/scrybinder` (Linux) for installed builds, `data` next to the executable for the portable zip, or wherever `SCRYBINDER_DATA` points. It holds the SQLite database, cached card images and the vector index. Back it up by copying the folder with the app closed, or use *Settings → Backup & restore* for the database alone. See [docs/DATA.md](docs/DATA.md).
- **The only network connections:**

  | Host | When | What |
  |---|---|---|
  | `api.scryfall.com`, `cards.scryfall.io`, `svgs.scryfall.io` | card database update, images | card data, prices, images, set icons |
  | `api.github.com`, `github.com` | only when you check for updates (or *Check on start-up* is on) | the list of releases and the update package, checksum verified |
  | `download.pytorch.org` | only if you press *Enable GPU acceleration* | the CUDA build of PyTorch (checksum verified) |
  | `huggingface.co` | only in source builds, once | the DINOv2 weights (the installed app ships them) |
  | `api2.moxfield.com`, `archidekt.com`, `manabox.app` | only when you import a deck from a link | the public deck at that link |
  | `downloads.s3.cardmarket.com` | only if you turn on *Use Cardmarket prices* in Settings, then once a day | Cardmarket's public price guide and product list (~45 MB), nothing from your collection is sent |
  | `mtgjson.com` | only if you also turn on *Also find Cardmarket products with MTGJSON* (under *Use Cardmarket prices*), then once a day | MTGJSON's card identifiers (~15 MB, MIT licence), to price printings Scryfall has no Cardmarket product for; nothing from your collection is sent |
  | `www.mtggoldfish.com`, `www.mtgtop8.com` | only if you turn on *the Pauper metagame* in a Pauper deck | the metagame page and one sample list per archetype (about 60 pages, kept on your computer for a day); nothing from your collection is sent |
  | `json.edhrec.com` | only if you turn on *EDHREC suggestions* in a Commander deck | the commander's page (one request per commander, kept on your computer for a day); only the commander's name is sent |
  | `backend.commanderspellbook.com` | only if you turn on *Check combos with Commander Spellbook* in Settings, and only when you press *Check for combos* in a Commander deck's Brackets section | the deck's card names (main deck and commander, nothing from your collection) to find its two-card combos; the answer is kept on your computer for a day |
  | the share service (`*.workers.dev`) and viewer (`*.github.io`) | only when you press *Create link*, *Update* or *Delete* in the Share dialog, or open a link; if you let people reply to a list, also when you open its *Replies* | the deck, trade or list you chose (cards, quantities, finishes, prices only if you tick it; never locations, notes, purchase prices or a trade's person and cash), kept 30 days; the viewer page loads card images from Scryfall. If you let people reply to a list, the name and contact they type are sent to the share service (not to you directly), kept up to 30 days, and only your computer can read them back |

- **No telemetry, no analytics, no accounts.** The code contains no tracking and no secrets.
- **The local server** listens on `127.0.0.1` only, protected by a per-session token, a `SameSite=Strict` cookie and a `Host` check. Links the app opens in your browser are limited to Scryfall, Cardmarket, EDHREC, Commander Spellbook, MTGGoldfish, MTGTop8 and the share viewer (their credit links and the links you create).
- **Playmats:** the images you put in the `playmats` folder of the data folder are only shown in the Playtest (nothing is uploaded). The *Open folder* button asks Windows to open that folder in Explorer; the art of a card is downloaded once from Scryfall, like the card images.
- **No arbitrary code execution:** the app does not use `eval`/`exec`, `os.system` or shell commands. The subprocesses are the app itself (started with `--gpu-selftest` to test a downloaded PyTorch when you enable the GPU, and again to restart after an update) and, only when an update has locked files to put in place, a `cmd.exe` running a short script the app writes to its data folder (`update/finish.cmd`) that moves those files and starts the app.
- **Deleting files:** the app deletes only the scan captures it created, its own `gpu/` folder if you press Remove GPU support, and the old copies of the files an update replaced.
- **Verifying a download:** release files are built by GitHub Actions from the public source, and `SHA256SUMS` lets you check them. The Windows binaries are not code-signed, and the in-app updater trusts the checksums published with the release (it catches a corrupt download, not a compromised release).
- Found a vulnerability? See [SECURITY.md](SECURITY.md).

## Build from source

### What you need

| | What for | How to get it |
|---|---|---|
| **Python 3.12** | the app | [uv](https://docs.astral.sh/uv/) installs it for you |
| **[uv](https://docs.astral.sh/uv/)** | installs Python and every Python dependency | `winget install astral-sh.uv` (Windows), `brew install uv` (macOS), or see its docs |
| **Tesseract OCR** (English data) | reads the card names | `winget install UB-Mannheim.TesseractOCR` (Windows), `sudo apt install tesseract-ocr` (Linux), `brew install tesseract` (macOS). It must be on your `PATH`, or set `SCRYBINDER_TESSERACT` to its executable |
| **Node.js 20+** | only to build the UI (`ui/dist`) | [nodejs.org](https://nodejs.org) |
| **PyTorch + DINOv2** (optional) | identifies the exact printing from the artwork | the `vision` extra below |

There is no `requirements.txt`: the Python dependencies are declared in [`pyproject.toml`](pyproject.toml) and pinned in `uv.lock`, and `uv sync` installs exactly those. The extras:

| Command | Installs | Size | Result |
|---|---|---|---|
| `uv sync` | the app only | small | OCR only: it recognises the card, you pick the printing |
| `uv sync --extra vision` | + PyTorch CPU, DINOv2 | ~1 GB | identifies the printing from the artwork (needs the visual index) |
| `uv sync --extra vision-cuda` | + PyTorch for NVIDIA (CUDA 12.8; Windows/Linux) | ~3 GB | the same, much faster to build the index |

`vision` and `vision-cuda` exclude each other, and a plain `uv sync` removes PyTorch again. The DINOv2 model (~330 MB) downloads from Hugging Face the first time it is used. The full visual index needs about 12 GB of disk for the card images.

```bash
git clone https://github.com/nuno-f-rocha-alb/scrybinder.git && cd scrybinder
uv sync --extra vision          # or no extra for OCR-only; --extra vision-cuda for an NVIDIA GPU
cd ui && npm ci && npm run build && cd ..
uv run scrybinder               # desktop window; add --browser or --serve for a browser tab
uv run pytest                   # tests
```

On first run open **Settings**, update the card database and build the visual index. Packaging (PyInstaller, Windows installer) and how a release is made are described in [docs/BUILDING.md](docs/BUILDING.md).

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports with a photo that was misidentified are especially useful (card, what you expected, what you got). Everyone taking part is expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md). If something in the app is hard to use, see the [accessibility statement](ACCESSIBILITY.md).

## Legal

Scrybinder is an unofficial fan project, free of charge, and is not produced, endorsed, supported or affiliated with Wizards of the Coast. *Magic: The Gathering* and its card names, images and symbols are property of Wizards of the Coast LLC. Card data, prices and images are provided by [Scryfall](https://scryfall.com); this project is not affiliated with Scryfall. Cardmarket prices come from Scryfall's data and are indicative. See [NOTICE.md](NOTICE.md) for third-party software and data credits.

Source code: [MIT License](LICENSE).
