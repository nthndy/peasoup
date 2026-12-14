"""Show up to 4 full-res frames in a 2x2 montage with a 64 px coordinate grid, for choosing crops.
usage: gridview.py BASE OUT clip/frame [clip/frame ...]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

base, out, items = Path(sys.argv[1]), sys.argv[2], sys.argv[3:7]
font = ImageFont.truetype("/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf", 14)
W = Image.new("RGB", (1280, 720), "white")
for i, it in enumerate(items):
    im = Image.open(base / "frames" / f"{it}.jpg").convert("RGB")
    d = ImageDraw.Draw(im)
    for x in range(0, 640, 64):
        d.line([(x, 0), (x, 360)], fill=(0, 255, 255), width=1)
        d.text((x + 2, 340), str(x), fill="cyan", font=font)
    for y in range(0, 360, 64):
        d.line([(0, y), (640, y)], fill=(0, 255, 255), width=1)
        d.text((2, y + 2), str(y), fill="cyan", font=font)
    d.text((440, 4), it, fill="yellow", font=font)
    W.paste(im, ((i % 2) * 640, (i // 2) * 360))
W.save(out)
