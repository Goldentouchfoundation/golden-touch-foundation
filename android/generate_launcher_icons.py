#!/usr/bin/env python3
"""Generate Android launcher icons from the foundation's official, unmodified logo."""
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from PIL import Image

ROOT = Path(__file__).resolve().parent / "app" / "src" / "main" / "res"
LOGO_URL = "https://raw.githubusercontent.com/Goldentouchfoundation/golden-touch-foundation/main/images/golden-touch-foundation-logo.webp"
with urlopen(LOGO_URL, timeout=30) as response:
    original = Image.open(BytesIO(response.read())).convert("RGBA")
if original.width < 300 or original.height < 200:
    raise RuntimeError("The official foundation logo did not download at full quality.")

def render(size, fill=(255, 255, 255, 255), safe=0.94):
    canvas = Image.new("RGBA", (size, size), fill)
    max_w = int(size * safe)
    max_h = int(size * safe)
    ratio = min(max_w / original.width, max_h / original.height)
    logo = original.resize((round(original.width * ratio), round(original.height * ratio)), Image.Resampling.LANCZOS)
    canvas.alpha_composite(logo, ((size - logo.width) // 2, (size - logo.height) // 2))
    return canvas

# Density-specific legacy icons use the entire original logo without cropping or distortion.
for density, size in {"mdpi":48, "hdpi":72, "xhdpi":96, "xxhdpi":144, "xxxhdpi":192}.items():
    folder = ROOT / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    render(size, safe=0.96).convert("RGB").save(folder / "ic_launcher.png", optimize=True)

# Adaptive icon foreground: complete logo remains inside the Android launcher safe zone.
foreground = ROOT / "drawable-nodpi"
foreground.mkdir(parents=True, exist_ok=True)
render(432, fill=(0,0,0,0), safe=0.64).save(foreground / "ic_launcher_foreground.png", optimize=True)

adaptive = ROOT / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
(adaptive / "ic_launcher.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '  <background android:drawable="@color/ic_launcher_background" />\n'
    '  <foreground android:drawable="@drawable/ic_launcher_foreground" />\n'
    '</adaptive-icon>\n', encoding="utf-8")
colors = ROOT / "values"
colors.mkdir(parents=True, exist_ok=True)
(colors / "ic_launcher_background.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<resources><color name="ic_launcher_background">#FFFFFF</color></resources>\n', encoding="utf-8")
print("Generated all launcher icon sizes using the official Golden Touch logo.")
