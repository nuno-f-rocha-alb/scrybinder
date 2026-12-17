# Notices and credits

Scrybinder's own source code is released under the [MIT License](LICENSE). It builds on the software and data below, each under its own terms.

## Magic: The Gathering and Scryfall

- *Magic: The Gathering* — card names, artwork, frames and symbols — is property of **Wizards of the Coast LLC**. Scrybinder is an unofficial fan project, free of charge, not produced, endorsed, supported or affiliated with Wizards of the Coast. It follows the spirit of the [Wizards of the Coast Fan Content Policy](https://company.wizards.com/en/legal/fancontentpolicy).
- Card data, prices (EUR/Cardmarket), set icons and card images come from **[Scryfall](https://scryfall.com)** through its public API and CDN, used according to the [Scryfall API guidelines](https://scryfall.com/docs/api) (identifying `User-Agent`, rate-limited requests, bulk data instead of per-card calls, no re-selling of data). Scrybinder is not affiliated with Scryfall.
- If you turn it on, Cardmarket product ids for some printings come from **[MTGJSON](https://mtgjson.com)** (MIT licence), downloaded to your computer; nothing from your collection is sent.
- The *Game Changer* marks (Commander Brackets) come from the `game_changer` flag in Scryfall's card data. The bracket guide itself is Wizards of the Coast's; Scrybinder only applies it as a conversation tool, not as rules, and the lists of fast mana and mass land denial in `scrybinder/brackets.py` are the project's own reading of that guide.
- Other sources are read only if you turn them on or press the matching button, and are credited in the app where they are shown: **[EDHREC](https://edhrec.com)** (commander pages for suggestions), **[Commander Spellbook](https://commanderspellbook.com)** (two-card combos, through its public API), **[MTGGoldfish](https://www.mtggoldfish.com)** and **[MTGTop8](https://www.mtgtop8.com)** (Pauper metagame pages) and **Cardmarket**'s public price guide. EDHREC, MTGGoldfish and MTGTop8 have no official API; Scrybinder asks for their pages politely (a pause between requests, a one-day cache, an identifying `User-Agent`) and sends nothing from your collection. Public decks on Moxfield, Archidekt and ManaBox are read only when you paste a link to one. All of these are unaffiliated with Scrybinder and their data belongs to them.
- Share links are stored on a small [Cloudflare Workers](https://workers.cloudflare.com) service and shown by a static page on [GitHub Pages](https://pages.github.com); both are run by the maintainer, and their code is in [`share/`](share/).
- The test suite includes a handful of Scryfall card images (`tests/fixtures/cards`) used only to check recognition code.

## Software

| Component | Licence |
|---|---|
| Python, FastAPI, Starlette, Uvicorn, HTTPX, ijson | PSF / MIT / BSD-3 |
| pywebview | BSD-3 |
| OpenCV (opencv-python-headless) | Apache-2.0 (OpenCV), MIT (wheel) |
| NumPy | BSD-3 |
| RapidFuzz | MIT |
| pytesseract, **Tesseract OCR** (bundled in Windows builds) | Apache-2.0 |
| PyTorch, torchvision | BSD-3 |
| Hugging Face Transformers | Apache-2.0 |
| **DINOv2** model weights (`facebook/dinov2-base`) by Meta AI | Apache-2.0 |
| React, Vite, Tailwind CSS, Tabler Icons | MIT |
| PyInstaller (packaging only) | GPL-2.0 with bootloader exception |
| Inno Setup (Windows installer, build time only) | Inno Setup licence |

The DINOv2 weights are downloaded from the Hugging Face Hub the first time the visual index is used (or bundled in release builds). Tesseract's English language data (`eng.traineddata`) is Apache-2.0.

If you spot a missing or incorrect attribution, please open an issue.
