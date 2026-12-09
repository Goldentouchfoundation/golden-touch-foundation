#!/usr/bin/env python3
"""Generate distinct Android launcher icons from the official foundation logo."""
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from PIL import Image, ImageDraw
BASE = Path(__file__).resolve().parent
ROOTS = [(BASE / "app" / "src" / "main" / "res", "admin"),
         (BASE / "publicApp" / "src" / "main" / "res", "public")]
LOGO_URL = "https://raw.githubusercontent.com/Goldentouchfoundation/golden-touch-foundation/main/images/golden-touch-foundation-logo.webp"
with urlopen(LOGO_URL, timeout=30) as response:
    original = Image.open(BytesIO(response.read())).convert("RGBA")
if original.width < 300 or original.height < 200:
    raise RuntimeError("The official foundation logo did not download at full quality.")

def fit_logo(box):
    ratio = min(box[0] / original.width, box[1] / original.height)
    return original.resize((round(original.width * ratio), round(original.height * ratio)), Image.Resampling.LANCZOS)

def public_icon(size, adaptive=False):
    # Distinct emerald public-app identity; original logo artwork remains unchanged.
    canvas = Image.new("RGBA", (size, size), (0, 94, 75, 255))
    margin = round(size * (0.12 if not adaptive else 0.16))
    card_box = (margin, margin, size - margin, size - margin)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(card_box, radius=round(size * 0.12), fill=(255,255,255,255))
    pad = round(size * 0.055)
    inner = (size - 2 * margin - 2 * pad, size - 2 * margin - 2 * pad)
    logo = fit_logo(inner)
    x = (size - logo.width) // 2
    y = (size - logo.height) // 2
    canvas.alpha_composite(logo, (x, y))
    return canvas

for root, kind in ROOTS:
    is_public = kind == "public"
    for density, size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
        folder = root / f"mipmap-{density}"
        folder.mkdir(parents=True, exist_ok=True)
        icon = public_icon(size) if is_public else Image.new("RGBA", (size,size), (255,255,255,255))
        if not is_public:
            logo = fit_logo((round(size*0.96), round(size*0.96)))
            icon.alpha_composite(logo, ((size-logo.width)//2, (size-logo.height)//2))
        icon.convert("RGB").save(folder / "ic_launcher.png", optimize=True)

    foreground = root / "drawable-nodpi"
    foreground.mkdir(parents=True, exist_ok=True)
    if is_public:
        fg = public_icon(432, adaptive=True)
        # The outer emerald field is transparent for adaptive launcher masks.
        fg.putpixel((0,0), (0,0,0,0))
        # Rebuild transparent canvas and white inset card to expose emerald adaptive background.
        fg = Image.new("RGBA", (432,432), (0,0,0,0))
        d = ImageDraw.Draw(fg)
        d.rounded_rectangle((70,70,362,362), radius=54, fill=(255,255,255,255))
        logo = fit_logo((244,164))
        fg.alpha_composite(logo, ((432-logo.width)//2,(432-logo.height)//2))
    else:
        fg = Image.new("RGBA", (432,432), (0,0,0,0))
        logo = fit_logo((round(432*0.64),round(432*0.64)))
        fg.alpha_composite(logo, ((432-logo.width)//2,(432-logo.height)//2))
    fg.save(foreground / "ic_launcher_foreground.png", optimize=True)

    adaptive = root / "mipmap-anydpi-v26"
    adaptive.mkdir(parents=True, exist_ok=True)
    (adaptive / "ic_launcher.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\\n'
        ' <background android:drawable="@color/ic_launcher_background"/>\\n'
        ' <foreground android:drawable="@drawable/ic_launcher_foreground"/>\\n'
        '</adaptive-icon>\\n', encoding="utf-8")
    values = root / "values"
    values.mkdir(parents=True, exist_ok=True)
    bg = "#005E4B" if is_public else "#FFFFFF"
    (values / "ic_launcher_background.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\\n'
        f'<resources><color name="ic_launcher_background">{bg}</color></resources>\\n',
        encoding="utf-8")
print("Generated emerald public app icon and unchanged white admin app icon from the official logo.")
