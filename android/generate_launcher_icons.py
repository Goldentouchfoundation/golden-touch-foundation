#!/usr/bin/env python3
"""Generate Android legacy and adaptive launcher icons from the untouched official logo."""
from pathlib import Path
from urllib.request import urlopen
from io import BytesIO
from PIL import Image

ROOT = Path(__file__).resolve().parent / "app" / "src" / "main" / "res"
LOGO_URL = "https://raw.githubusercontent.com/Goldentouchfoundation/golden-touch-foundation/main/images/golden-touch-foundation-logo.webp"
with urlopen(LOGO_URL, timeout=30) as response:
    original = Image.open(BytesIO(response.read())).convert("RGBA")

def make_icon(size, safe_fraction=0.90):
    canvas = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    max_side = int(size * safe_fraction)
    scale = min(max_side / original.width, max_side / original.height)
    dimensions = (max(1, round(original.width * scale)), max(1, round(original.height * scale)))
    logo = original.resize(dimensions, Image.Resampling.LANCZOS)
    canvas.alpha_composite(logo, ((size - dimensions[0]) // 2, (size - dimensions[1]) // 2))
    return canvas.convert("RGB")

# Legacy launcher icons, explicitly generated at every Android density.
for density, size in {"mdpi":48, "hdpi":72, "xhdpi":96, "xxhdpi":144, "xxxhdpi":192}.items():
    folder = ROOT / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    make_icon(size, 0.94).save(folder / "ic_launcher.png", format="PNG", optimize=True)

# Android 8+ adaptive icon. Keep the complete original logo within the safe zone.
foreground = ROOT / "drawable-nodpi"
foreground.mkdir(parents=True, exist_ok=True)
make_icon(432, 0.64).save(foreground / "ic_launcher_foreground.png", format="PNG", optimize=True)

adaptive = ROOT / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
(adaptive / "ic_launcher.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <background android:drawable="@color/ic_launcher_background" />\n'
    '    <foreground android:drawable="@drawable/ic_launcher_foreground" />\n'
    '</adaptive-icon>\n', encoding="utf-8")
colors = ROOT / "values"
colors.mkdir(parents=True, exist_ok=True)
(colors / "ic_launcher_background.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<resources><color name="ic_launcher_background">#FFFFFF</color></resources>\n',
    encoding="utf-8")
print("Generated legacy and adaptive launcher icons from the official full logo.")
