"""Build best-shot set (1 animal : 1 picture), cropped versions, index CSV and blog collages.

usage: python3 -I build_outputs.py BASE
Crop boxes (x0, y0, x1, y1) are in 640x360 frame coordinates, chosen by eye from grid views.
"""
import csv
import shutil
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = Path(sys.argv[1])
FRAMES = BASE / "frames"
OUT_FULL = BASE / "best_shots" / "full_frame"
OUT_CROP = BASE / "best_shots" / "cropped"
OUT_COL = BASE / "collages"
for d in (OUT_FULL, OUT_CROP, OUT_COL):
    d.mkdir(parents=True, exist_ok=True)

# Soft Keynote-like palette (user preference)
BG = (247, 247, 246)       # #F7F7F6
TEXT = (58, 58, 60)        # dark grey
SUBTEXT = (142, 142, 147)  # light grey
FONT_B = "/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf"
FONT_R = "/usr/share/fonts/opentype/urw-base35/NimbusSans-Regular.otf"

# key, label, frame (clip/frame under frames/), clip id, crop box, season
SHOTS = [
    ("fox_ginger", "Red fox · “Ginger”", "20261117_155312/13", "20261117_155312", (0, 30, 200, 240), "winter"),
    ("fox_smoky", "Red fox · “Smoky”", "20261010_084846/19", "20261010_084846", (0, 30, 185, 150), "winter"),
    ("fox_scruffy", "Red fox · “Scruffy”", "20261029_101010/01", "20261029_101010", (0, 0, 235, 205), "winter"),
    ("foxes_two_at_night", "Two foxes drinking together", "20261015_024126/05", "20261015_024126", (0, 32, 250, 152), "winter"),
    ("fox_night_closeup", "Red fox, night visit", "20261028_015237/03", "20261028_015237", (0, 30, 320, 360), "winter"),
    ("grey_squirrel", "Grey squirrel", "20261007_074246/07", "20261007_074246", (0, 160, 235, 345), "winter"),
    ("blackbird_male", "Blackbird (male)", "20261106_160740/05", "20261106_160740", (0, 80, 390, 360), "winter"),
    ("blackbird_female", "Blackbird (female)", "20261212_104218/05", "20261212_104218", (0, 80, 165, 322), "winter"),
    ("grey_wagtail", "Grey wagtail", "hi_wagtail/005", "20261118_094603", (0, 220, 125, 345), "winter"),
    ("woodpigeon", "Woodpigeon", "20261113_105042m/07", "20261113_105042m", (0, 40, 200, 290), "winter"),
    ("sparrowhawk", "Sparrowhawk", "20261115_103546m/01", "20261115_103546m", (0, 50, 250, 300), "winter"),
    # Seen only in Aug-Sep (for the all-year version)
    ("magpie", "Magpie", "20260925_154001/03", "20260925_154001", (245, 145, 595, 340), "summer"),
    ("robin", "Robin", "20260924_171248/09", "20260924_171248", (175, 175, 405, 360), "summer"),
    ("cat", "Tabby cat", "20260824_074933/05", "20260824_074933", (430, 15, 630, 255), "summer"),
    ("grey_heron", "Grey heron", "hi_heron/s_neck_25fps_010", "20260823_072727", (20, 30, 460, 360), "summer"),
]

# Camera date stamp: a semi-transparent dark box (rows 12-27, cols 12-148) with yellow text.
BY0, BY1, BX0, BX1 = 12, 28, 12, 149


def remove_stamp(img):
    """Undo the stamp box's darkening, then fill only the yellow text strokes from their neighbours."""
    a = np.asarray(img).astype(np.float32)
    box = a[BY0:BY1, BX0:BX1]
    above, below = a[BY0 - 3:BY0 - 1, BX0:BX1], a[BY1 + 1:BY1 + 3, BX0:BX1]
    edge_in = np.concatenate([box[:2], box[-2:]])
    edge_out = np.concatenate([above, below])
    k = np.median(edge_in, axis=(0, 1)) / np.maximum(np.median(edge_out, axis=(0, 1)), 1)
    if k.mean() > 0.85:  # no darkened box -> first frame of a clip, nothing to remove
        return img
    out = a.copy()
    out[BY0:BY1, BX0:BX1] = np.clip(box / np.maximum(k, 0.2), 0, 255)
    # text strokes, judged on the original (darkened) box: much brighter than the box, or yellowish
    r, g, b = (box[..., i] for i in range(3))
    lum = box.mean(axis=2)
    bright = lum > np.median(lum) + 35
    yellow = ((r + g) / 2 - b > 50) & (np.abs(r - g) < 50) & (g > 90)
    m = np.zeros(a.shape[:2], bool)
    m[BY0 + 1:BY1 - 1, BX0:BX1] = (bright | yellow)[1:-1]
    # dilate by 2 px to catch anti-aliased edges
    for _ in range(2):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    ys, xs = slice(BY0 - 4, BY1 + 4), slice(BX0 - 4, BX1 + 4)
    sub, msub = out[ys, xs].copy(), m[ys, xs]
    known = ~msub
    sub[msub] = 0
    for _ in range(60):
        acc = np.zeros_like(sub)
        cnt = np.zeros(msub.shape, np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            acc += np.roll(sub, (dy, dx), (0, 1)) * np.roll(known, (dy, dx), (0, 1))[..., None]
            cnt += np.roll(known, (dy, dx), (0, 1))
        upd = msub & ~known & (cnt > 0)
        sub[upd] = acc[upd] / cnt[upd][:, None]
        known = known | upd
    out[ys, xs] = sub
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def fit_box(box, W=640, H=360, aspect=4 / 3, pad=0.06, min_y=0):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = w * (1 + pad), h * (1 + pad)
    if w / h < aspect:
        w = h * aspect
    else:
        h = w / aspect
    if w > W:
        w, h = W, W / aspect
    if h > H - min_y:
        h, w = H - min_y, (H - min_y) * aspect
    x0 = min(max(cx - w / 2, 0), W - w)
    y0 = min(max(cy - h / 2, min_y), H - h)
    return tuple(int(round(v)) for v in (x0, y0, x0 + w, y0 + h))


# Extended recordings (second download, `UBox_YYYY-MM-DD_HHMMSS_3_149_.mp4`). Their file names
# drift from the camera clock, so they are keyed by the on-screen time plus an "m" suffix.
EXTENDED = {
    "20261113_105042m": "UBox_2026-11-13_095045_3_149_.mp4",
    "20261115_103546m": "UBox_2026-11-15_093546_3_149_.mp4",
}


def clip_video(clip):
    if clip in EXTENDED:
        return EXTENDED[clip]
    tag = clip.replace("hi_", "")
    hits = sorted((BASE / "raw").glob(f"*_{tag}_000_20_P.mp4"))
    return hits[0].name if hits else ""


def nice_date(clip):
    dt = datetime.strptime(clip[:15], "%Y%m%d_%H%M%S")
    return dt, dt.strftime("%-d %b %Y, %H:%M")


# Extra wide crops (not 4:3) for shots whose subject doesn't fit a tile, e.g. heron head + both legs.
WIDE = {"grey_heron": (0, 30, 640, 360)}

crops = {}
rows = []
for key, label, frame, clip, box, season in SHOTS:
    src = FRAMES / f"{frame}.jpg"
    full = Image.open(src).convert("RGB")
    shutil.copyfile(src, OUT_FULL / f"{key}.jpg")
    # keep crops clear of the camera date stamp (top-left, rows < 30) unless the frame has none
    stamped = not frame.endswith("/01") or clip.endswith("m")  # extended clips are stamped throughout
    fb = fit_box(box, min_y=30 if stamped else 0)
    c = full.crop(fb)
    scale = 1200 / c.width
    c = c.resize((1200, int(round(c.height * scale))), Image.LANCZOS)
    c = c.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    c.save(OUT_CROP / f"{key}.jpg", quality=92)
    crops[key] = c
    if key in WIDE:
        w = full.crop(WIDE[key])
        w = w.resize((1200, int(round(w.height * 1200 / w.width))), Image.LANCZOS)
        w.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)).save(OUT_CROP / f"{key}_wide.jpg", quality=92)
    dt, nd = nice_date(clip)
    rows.append({"animal": key, "label": label, "season": season, "when": nd,
                 "full_frame": f"best_shots/full_frame/{key}.jpg",
                 "cropped": f"best_shots/cropped/{key}.jpg",
                 "source_video": clip_video(clip), "frame": frame, "crop_box_640x360": fb})

with open(BASE / "best_shots" / "index.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

meta = {r["animal"]: r for r in rows}


def rounded(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
    return m


def collage(keys, name, cols, title=None, subtitle=None, labels=True, tw=480):
    th = int(tw * 3 / 4)
    gut = 18
    lab_h = 58 if labels else 0
    head = 120 if (labels and title) else 0
    n = len(keys)
    nrows = (n + cols - 1) // cols
    Wd = cols * tw + (cols + 1) * gut
    Hd = head + nrows * (th + lab_h) + (nrows + 1) * gut
    can = Image.new("RGB", (Wd, Hd), BG)
    d = ImageDraw.Draw(can)
    fb, fr = ImageFont.truetype(FONT_B, 22), ImageFont.truetype(FONT_R, 17)
    if head:
        d.text((gut + 4, 28), title, fill=TEXT, font=ImageFont.truetype(FONT_B, 40))
        if subtitle:
            d.text((gut + 6, 78), subtitle, fill=SUBTEXT, font=ImageFont.truetype(FONT_R, 22))
    for i, k in enumerate(keys):
        r, cidx = divmod(i, cols)
        in_row = min(cols, n - r * cols)
        off = (cols - in_row) * (tw + gut) // 2  # centre a short last row
        x = gut + off + cidx * (tw + gut)
        y = head + gut + r * (th + lab_h + gut)
        t = crops[k].resize((tw, th), Image.LANCZOS)
        can.paste(t, (x, y), rounded(t, 14))
        if labels:
            d.text((x + 4, y + th + 8), meta[k]["label"], fill=TEXT, font=fb)
            d.text((x + 4, y + th + 34), meta[k]["when"].split(",")[0], fill=SUBTEXT, font=fr)
    can.save(OUT_COL / f"{name}.jpg", quality=92)
    return can.size


winter = [s[0] for s in SHOTS if s[5] == "winter"]
allyear = [s[0] for s in SHOTS]
foxes = ["fox_ginger", "fox_smoky", "fox_scruffy", "foxes_two_at_night"]
sizes = {}
sizes["winter_labelled"] = collage(winter, "winter_labelled", 4, "Winter visitors to our pond",
                                   "Trail camera · October – December 2026")
sizes["winter_unlabelled"] = collage(winter, "winter_unlabelled", 4, labels=False)
sizes["all_year_labelled"] = collage(allyear, "all_year_labelled", 5, "Who visits our pond",
                                     "Trail camera · August – December 2026")
sizes["all_year_unlabelled"] = collage(allyear, "all_year_unlabelled", 5, labels=False)
sizes["fox_family_labelled"] = collage(foxes, "fox_family_labelled", 2, "Our fox family",
                                       "Three regular visitors, told apart by their coats", tw=600)
sizes["fox_family_unlabelled"] = collage(foxes, "fox_family_unlabelled", 2, labels=False, tw=600)
for k, v in sizes.items():
    print(k, v)
