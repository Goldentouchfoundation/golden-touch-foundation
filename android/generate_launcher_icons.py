#!/usr/bin/env python3
"""Generate matching Android launcher icons for both apps from the official logo."""
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from PIL import Image
BASE = Path(__file__).resolve().parent
ROOTS = [BASE / module / "src" / "main" / "res" for module in ("app", "publicApp")]
LOGO_URL = "https://raw.githubusercontent.com/Goldentouchfoundation/golden-touch-foundation/main/images/golden-touch-foundation-logo.webp"
with urlopen(LOGO_URL, timeout=30) as response:
    original = Image.open(BytesIO(response.read())).convert("RGBA")
if original.width < 300 or original.height < 200:
    raise RuntimeError("The official foundation logo did not download at full quality.")
def render(size, fill=(255,255,255,255), safe=0.94):
    canvas = Image.new("RGBA", (size,size), fill)
    ratio = min(size*safe/original.width, size*safe/original.height)
    logo = original.resize((round(original.width*ratio), round(original.height*ratio)), Image.Resampling.LANCZOS)
    canvas.alpha_composite(logo, ((size-logo.width)//2, (size-logo.height)//2))
    return canvas
for root in ROOTS:
    for density,size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
        folder=root/f"mipmap-{density}"
        folder.mkdir(parents=True,exist_ok=True)
        render(size,safe=0.96).convert("RGB").save(folder/"ic_launcher.png",optimize=True)
    foreground=root/"drawable-nodpi"
    foreground.mkdir(parents=True,exist_ok=True)
    render(432,fill=(0,0,0,0),safe=0.64).save(foreground/"ic_launcher_foreground.png",optimize=True)
    adaptive=root/"mipmap-anydpi-v26"
    adaptive.mkdir(parents=True,exist_ok=True)
    (adaptive/"ic_launcher.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        ' <background android:drawable="@color/ic_launcher_background"/>\n'
        ' <foreground android:drawable="@drawable/ic_launcher_foreground"/>\n'
        '</adaptive-icon>\n',encoding="utf-8")
    values=root/"values"
    values.mkdir(parents=True,exist_ok=True)
    (values/"ic_launcher_background.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<resources><color name="ic_launcher_background">#FFFFFF</color></resources>\n',encoding="utf-8")
print("Generated original-logo launcher icons for admin and public apps.")
