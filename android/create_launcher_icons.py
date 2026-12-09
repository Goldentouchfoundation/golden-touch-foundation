from pathlib import Path
from urllib.request import urlopen
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "app" / "src" / "main" / "res"
SOURCE_URL = "https://raw.githubusercontent.com/Goldentouchfoundation/golden-touch-foundation/main/images/golden-touch-foundation-logo.webp"
SOURCE = ROOT / "official-foundation-logo.webp"

with urlopen(SOURCE_URL, timeout=30) as response:
    data = response.read()
if len(data) < 1000:
    raise RuntimeError("Official foundation logo download is incomplete.")
SOURCE.write_bytes(data)

logo = Image.open(SOURCE).convert("RGBA")
# Keep the complete, unaltered logo proportions. Fit it inside a square canvas;
# do not crop, stretch, recolor, or redraw it.
canvas_size = 432
max_width, max_height = 300, 300
scale = min(max_width / logo.width, max_height / logo.height)
new_size = (round(logo.width * scale), round(logo.height * scale))
logo = logo.resize(new_size, Image.Resampling.LANCZOS)

foreground = Image.new("RGBA", (canvas_size, canvas_size), (255, 255, 255, 0))
x = (canvas_size - new_size[0]) // 2
y = (canvas_size - new_size[1]) // 2
foreground.alpha_composite(logo, (x, y))

legacy = Image.new("RGBA", (canvas_size, canvas_size), (255, 255, 255, 255))
legacy.alpha_composite(logo, (x, y))

mipmap = RES / "mipmap-nodpi"
mipmap.mkdir(parents=True, exist_ok=True)
legacy.save(mipmap / "ic_launcher.png", optimize=True)

drawable = RES / "drawable-nodpi"
drawable.mkdir(parents=True, exist_ok=True)
foreground.save(drawable / "ic_launcher_foreground.png", optimize=True)

adaptive = RES / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
(adaptive / "ic_launcher.xml").write_text(
    '''<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@android:color/white" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>\n''',
    encoding="utf-8",
)

# Remove any earlier same-name WebP resource to avoid resource-name conflicts.
old_webp = mipmap / "ic_launcher.webp"
if old_webp.exists():
    old_webp.unlink()

print(f"Generated legacy and adaptive launcher icons from official logo: {new_size}")
