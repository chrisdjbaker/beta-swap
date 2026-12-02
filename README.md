# Beta Swap — tester recruitment site

Public page: **https://chrisbakerapps.com/beta-swap/**

A test‑for‑test landing page for my Google Play closed‑test apps. Visitors sign up
with their Play email; the form feeds a Google Form → Google Sheet; I add them to
the closed tests and send the opt‑in links.

## How it works

- `index.html` — the whole page. It's **static** and renders the app cards at load
  time by fetching `data/apps.json`.
- `data/apps.json` — the list of apps (the only file you edit to add/remove one).
- `icons/<slug>.png` — one 192×192 icon per app, named by its `slug`.
- `og-image.png` — social‑preview image (shown when the link is shared on
  Facebook, iMessage, Discord, etc.).
- `qr.png` — QR code pointing at the page, shown in the “Share” box.
- `build.py` — regenerates icons, `apps.json`, `og-image.png` and `qr.png` from the
  app sources (only needed when you want the preview image refreshed).

## Add a new app (no build step needed)

1. Put a **192×192 PNG** icon at `icons/<slug>.png` (pick a short lowercase slug,
   e.g. `pennylog`).
2. Add one object to `data/apps.json`:
   ```json
   {
     "slug": "pennylog",
     "name": "PennyLog",
     "package": "com.chrisbaker.pennylog",
     "category": "Finance",
     "adult": false,
     "desc": "One-line description shown on the card."
   }
   ```
   - `package` builds the opt‑in link automatically:
     `https://play.google.com/apps/testing/<package>`.
   - `adult: true` adds an **18+** chip (use for firearms/alcohol apps).
3. Commit & push. The live page shows the new card within a minute — the “N apps”
   counter updates itself.

To also put the new icon into the shared social‑preview image, run
`python3 build.py` (needs Pillow + qrcode) and commit the regenerated `og-image.png`.

## The form backend

- Google Form: **Chris Baker Android Beta — Signup Form** (Anyone with the link).
- Responses: Google Sheet **Chris Baker Android Beta — Testers**.
- That Sheet has a custom menu **Testers export → Export emails (CSV + copy list)**
  that gives a deduped `testers.csv` and a comma‑separated list to paste into Play’s
  “Add email addresses” box. (Adding emails there once covers all apps via the shared
  “Alpha Testers” list.)
