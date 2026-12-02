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
- The Sheet has a bound Apps Script (`apps-script.gs`) adding a **Testers export** menu:
  - **Export NEW testers (not yet added)** / **Export ALL testers** — deduped
    `testers.csv` download + a comma‑separated list to paste into Play’s “Add email
    addresses” box. (One add covers all apps via the shared “Alpha Testers” list.)
  - **Mark all as added on Play** — ticks the `Added?` column so NEW stays accurate.
  - **Set up auto‑email + daily digest (run once)** — turns on: a confirmation email to
    each new sign‑up (`sendConfirmation`), and an 8am daily digest of new sign‑ups to you
    (`dailyDigest`). First run asks for a one‑time Google authorization.

## Add an iOS (TestFlight) section

The page also supports an **iOS via TestFlight** section — it appears automatically
once `data/ios.json` contains any app with a `testflight` link. Format (same idea as
`apps.json`, plus a public TestFlight URL):

```json
[
  {
    "slug": "surfdna",
    "name": "SurfDNA",
    "category": "Sports",
    "desc": "One-line description.",
    "testflight": "https://testflight.apple.com/join/XXXXXXXX",
    "icon": "icons/surfdna.png"
  }
]
```

- `testflight` is the app's **public TestFlight link** (App Store Connect → your app →
  TestFlight → enable "Public Link" → copy). Entries without one are skipped.
- `appstore` is a released app's **App Store page** (`https://apps.apple.com/app/id<appId>`).
  Use this instead of `testflight` once the app is live on the App Store; the button then
  reads "App Store". An entry needs either `appstore` or `testflight` to show.
- `icon` is optional; defaults to `icons/<slug>.png`. Add an iOS-specific icon file if
  the iOS art differs from Android.

`data/ios.json` currently ships as `[]` (no iOS section shown) until the public
TestFlight links are added.
