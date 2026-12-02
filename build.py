#!/usr/bin/env python3
"""Build the Beta Swap static site (data-driven). Run with the bsvenv python."""
import json, os
from PIL import Image, ImageDraw, ImageFont
import qrcode

SRC_APPS = "/Users/chrisbaker/Documents/Farkle/apps"
OUT = "/private/tmp/claude-501/-Users-chrisbaker--claude-spares-spare-axgpmK/7b4e6a76-693a-4d3f-a1e9-2a6c1521f2c1/scratchpad/beta-swap"
SITE_URL = "https://chrisbakerapps.com/beta-swap/"

os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)
os.makedirs(os.path.join(OUT, "data"), exist_ok=True)

# slug, display name, source folder, package, category, adult, one-liner
APPS = [
    ("surfdna",     "SurfDNA",                      "Surfing",        "com.chrisbaker.surfing",        "Sports",          False, "Private surf logbook: sessions, quiver, spots, stats and board matching."),
    ("tankkeep",    "TankKeep",                     "Aquarium",       "com.chrisbaker.aquarium",       "Lifestyle",       False, "Aquarium logbook: water parameters, livestock, dosing and maintenance."),
    ("beekeeper",   "BeeKeeper Log",                "Beekeeping",     "com.chrisbaker.beekeeping",     "Lifestyle",       False, "Beekeeping logbook: hives, inspections, varroa mites, treatments and honey."),
    ("meeplenight", "MeepleNight",                  "BoardGameNight", "com.chrisbaker.boardgamenight", "Board Games",     False, "Board game collection tracker: library, play logs, scorepads, game nights."),
    ("trickledger", "TrickLedger",                  "CardScorer",     "com.chrisbaker.cardscorer",     "Card Games",      False, "Score keeper for Oh Hell, Judgement, Wizard & Pirate trick-taking games."),
    ("rotorbook",   "RotorBook",                    "DroneLog",       "com.chrisbaker.dronelog",       "Tools",           False, "FPV flight log, LiPo battery health, maintenance and build specs for pilots."),
    ("castkeep",    "CastKeep",                     "FishingLog",     "com.chrisbaker.fishinglog",     "Sports",          False, "Fishing catch log, tackle box, solunar bite forecast and tournament cull."),
    ("stowkeep",    "StowKeep",                     "HomeInventory",  "com.chrisbaker.homeinventory",  "Lifestyle",       False, "Home inventory: track belongings, values, warranties, loans and moving boxes."),
    ("mashnotes",   "MashNotes",                    "Homebrew",       "com.chrisbaker.homebrew",       "Food & Drink",    True,  "Homebrew recipe designer, brew-day timers, fermentation log and calculators."),
    ("huntledger",  "HuntLedger",                   "HuntingLog",     "com.chrisbaker.huntinglog",     "Sports",          True,  "Hunt log, scouting, firearm safe, range, ballistics and solunar — offline."),
    ("furkeep",     "FurKeep",                      "PetCare",        "com.chrisbaker.petcare",        "Lifestyle",       False, "Pet care tracker: feeding, meds, vet visits, weight and health — offline."),
    ("dialedrc",    "DialedRC",                     "RCRacing",       "com.chrisbaker.rcracing",       "Auto & Vehicles", False, "RC racing garage: setups, gearing, lap times, batteries and run log."),
    ("divekeep",    "DiveKeep",                     "ScubaLog",       "com.chrisbaker.scubalog",       "Sports",          False, "Private scuba dive logbook: dives, gear, air use and dive timers."),
    ("upkeep",      "Personal Maintenance Tracker", "Upkeep",         "com.chrisbaker.upkeep",         "House & Home",    False, "Track home maintenance: recurring tasks, due dates, service history and cost."),
    ("ammoledger",  "AmmoLedger",                   "AmmoLedger",     "com.chrisbaker.ammoledger",     "Tools",           True,  "Count ammo by the case, box and round. Track lots, range days and restocks."),
]

# ---- icons (192px) + apps.json ----
records = []
icon_imgs = {}
for slug, name, folder, pkg, cat, adult, desc in APPS:
    src = os.path.join(SRC_APPS, folder, "android/play/icon-512.png")
    im = Image.open(src).convert("RGBA").resize((192, 192), Image.LANCZOS)
    im.save(os.path.join(OUT, "icons", slug + ".png"))
    icon_imgs[slug] = im
    records.append({
        "slug": slug, "name": name, "package": pkg,
        "category": cat, "adult": adult, "desc": desc,
    })

with open(os.path.join(OUT, "data", "apps.json"), "w") as f:
    json.dump(records, f, indent=2, ensure_ascii=False)
    f.write("\n")

# ---- Open Graph social-preview image (1200x630) ----
W, H = 1200, 630
og = Image.new("RGB", (W, H), (14, 19, 22))
# vertical gradient dark -> deep green
for y in range(H):
    t = y / H
    r = int(14 + (12 - 14) * t)
    g = int(19 + (70 - 19) * t)
    b = int(22 + (54 - 22) * t)
    og.paste((r, g, b), (0, y, W, y + 1))
d = ImageDraw.Draw(og)

def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

ARIAL_B = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
ARIAL = "/System/Library/Fonts/Supplemental/Arial.ttf"
f_eyebrow = font(ARIAL_B, 26)
f_title = font(ARIAL_B, 74)
f_sub = font(ARIAL, 30)
f_url = font(ARIAL_B, 28)

MARGIN = 64
GREEN = (47, 196, 141)
WHITE = (238, 243, 246)
MUTED = (157, 176, 189)

d.text((MARGIN, 60), "ANDROID CLOSED BETA  ·  TEST FOR TEST", font=f_eyebrow, fill=GREEN)
d.text((MARGIN, 120), "Test my apps —", font=f_title, fill=WHITE)
d.text((MARGIN, 205), "I’ll test yours back", font=f_title, fill=GREEN)
d.text((MARGIN, 320), "15 free, offline-first Android apps · Google Play closed beta", font=f_sub, fill=MUTED)
d.text((MARGIN, 362), "Sign up with your Play email — I’ll add you and test yours too.", font=f_sub, fill=MUTED)

# rounded-icon row along the bottom
def rounded(img, radius):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, img.size[0], img.size[1]], radius=radius, fill=255)
    out = img.copy()
    out.putalpha(mask)
    return out

ic = 66
gap = 12
n = len(APPS)
total = n * ic + (n - 1) * gap
x = (W - total) // 2
y = 452
for slug, *_ in APPS:
    thumb = icon_imgs[slug].resize((ic, ic), Image.LANCZOS)
    og.paste(rounded(thumb, 14), (x, y), rounded(thumb, 14))
    x += ic + gap

d.text((MARGIN, 560), "chrisbakerapps.com/beta-swap", font=f_url, fill=GREEN)
og.save(os.path.join(OUT, "og-image.png"))

# ---- QR code to the signup site ----
qr = qrcode.QRCode(version=None, box_size=12, border=2,
                   error_correction=qrcode.constants.ERROR_CORRECT_M)
qr.add_data(SITE_URL)
qr.make(fit=True)
qr.make_image(fill_color=(12, 107, 78), back_color="white").save(os.path.join(OUT, "qr.png"))

print("built: icons=%d, apps.json, og-image.png, qr.png" % len(APPS))
