#!/usr/bin/env python3
import json, os
from PIL import Image

SP = "/private/tmp/claude-501/-Users-chrisbaker--claude-spares-spare-axgpmK/7b4e6a76-693a-4d3f-a1e9-2a6c1521f2c1/scratchpad"
OUT = os.path.join(SP, "beta-swap")
SRC = "/Users/chrisbaker/Documents/Farkle/apps"

def short_desc(folder):
    p = os.path.join(SRC, folder, "android/play/listing.md")
    try:
        lines = open(p).read().split("\n")
    except Exception:
        return ""
    for i, l in enumerate(lines):
        if "short description" in l.lower():
            for j in range(i + 1, len(lines)):
                if lines[j].strip():
                    return lines[j].strip()
    return ""

apps = []
for row in open("/tmp/iosapps.txt").read().strip().split("\n"):
    slug, name, appid, cat, folder = row.split("|")
    src = os.path.join(SRC, folder, "android/play/icon-512.png")
    Image.open(src).convert("RGBA").resize((192, 192), Image.LANCZOS).save(os.path.join(OUT, "icons", slug + ".png"))
    apps.append({
        "slug": slug,
        "name": name,
        "category": cat,
        "desc": short_desc(folder),
        "appstore": "https://apps.apple.com/app/id" + appid,
    })

with open(os.path.join(OUT, "data", "ios.json"), "w") as f:
    json.dump(apps, f, indent=2, ensure_ascii=False)
    f.write("\n")
print("wrote ios.json with %d apps" % len(apps))
for a in apps:
    print(" -", a["slug"], "|", a["name"], "|", (a["desc"][:50] or "(no desc)"))
