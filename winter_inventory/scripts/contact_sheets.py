"""Build contact sheets: 2 clips per sheet, 10 frames (every 2 s) per clip at 320x180."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

base = Path(sys.argv[1])
frames = base / "frames"
out = base / "work" / "sheets"
out.mkdir(parents=True, exist_ok=True)
font = ImageFont.truetype("/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf", 22)
small = ImageFont.truetype("/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf", 16)

clips = sorted(p for p in frames.iterdir() if p.is_dir())
TW, TH, LH = 320, 180, 30
for i in range(0, len(clips), 2):
    pair = clips[i:i + 2]
    sheet = Image.new("RGB", (5 * TW, len(pair) * (LH + 2 * TH)), "white")
    d = ImageDraw.Draw(sheet)
    for j, c in enumerate(pair):
        y0 = j * (LH + 2 * TH)
        d.text((6, y0 + 3), c.name, fill="black", font=font)
        imgs = sorted(c.glob("*.jpg"))[::2][:10]
        for k, f in enumerate(imgs):
            im = Image.open(f).convert("RGB").resize((TW, TH))
            x, y = (k % 5) * TW, y0 + LH + (k // 5) * TH
            sheet.paste(im, (x, y))
            d.text((x + 4, y + 2), f.stem, fill="yellow", font=small)
    sheet.save(out / f"sheet_{i // 2:03d}.jpg", quality=85)
print(len(clips), "clips ->", (len(clips) + 1) // 2, "sheets")
