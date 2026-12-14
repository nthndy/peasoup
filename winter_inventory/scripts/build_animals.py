"""Build the site's Animals page data from the pond-cam inventory.

Usage (from the repo root, needs the local frames/ in the inventory dir):
    python3 -I winter_inventory/scripts/build_animals.py <inventory_dir> <site_root>

Writes:
    <site_root>/assets/img/animals/*.jpg   small thumbnails (one per sighting, plus one card photo per animal)
    <site_root>/_data/animals.yml          one entry per animal, with every sighting
"""
import csv
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageOps

INV = Path(sys.argv[1])
SITE = Path(sys.argv[2])
FRAMES = INV / "frames"
BEST = INV / "best_shots" / "cropped"
OUT_IMG = SITE / "assets" / "img" / "animals"
OUT_IMG.mkdir(parents=True, exist_ok=True)
for old in OUT_IMG.glob("*.jpg"):  # start clean so dropped photos don't linger
    old.unlink()

THUMB_W, THUMB_Q = 640, 70   # camera frames are 640x360, so this is full resolution
CARD_W, CARD_Q = 720, 76

# clip-log label -> (animal key, sighting label)
LABELS = {
    "fox": ("red_fox", ""),
    "fox?": ("red_fox", "Probably a fox"),
    "fox x2": ("red_fox", "Two foxes together"),
    "grey_squirrel": ("grey_squirrel", ""),
    "blackbird": ("blackbird", ""),
    "blackbird_male": ("blackbird", "Male"),
    "blackbird_male_1stwinter": ("blackbird", "Young male"),
    "blackbird_female": ("blackbird", "Female"),
    "blackbird_juv": ("blackbird", "Juvenile"),
    "grey_wagtail": ("grey_wagtail", ""),
    "wood_pigeon": ("woodpigeon", ""),
    "sparrowhawk": ("sparrowhawk", ""),
    "magpie": ("magpie", ""),
    "robin": ("robin", ""),
    "heron": ("grey_heron", ""),
    "cat_tabby": ("cat", ""),
}

# Individual foxes, identified by coat in daylight clips (see winter_inventory/README.md).
FOXES = {
    "fox_ginger": ["20261003_073225", "20261020_130930", "20261020_131051", "20261020_131112m", "20261117_155312"],
    "fox_smoky": ["20261010_084846", "20261114_172359", "20261125_090008", "20261204_091446"],
    "fox_scruffy": ["20261029_100941", "20261029_101010", "20261126_082419"],
}
PROBABLE = {"20261125_090008"}

# Frames that beat the clip log's first pick.
FRAME_OVERRIDE = {
    "20260823_072727": INV / "frames_hi" / "heron" / "s_neck_25fps_010.jpg",
    "20261118_094603": INV / "frames_hi" / "20261118_094603" / "005.jpg",
}

ANIMALS = [
    # key, name, latin, group, card photo (best_shots key or site image), notes
    ("red_fox", "Red fox", "Vulpes vulpes", "fox-family", "foxes_two_at_night",
     "By far the most frequent visitor: foxes turn up in about two-thirds of the camera's winter clips, "
     "at every hour of the day and night, mostly to drink. At least three different foxes, below."),
    ("fox_ginger", "Ginger", "Vulpes vulpes", "fox-family", "fox_ginger",
     "Vivid deep-orange coat, full and healthy."),
    ("fox_smoky", "Smoky", "Vulpes vulpes", "fox-family", "fox_smoky",
     "Greyish-fawn body with a ginger head, dark legs and a white chest; a slimmer build. "
     "Once brought food to the pond's edge."),
    ("fox_scruffy", "Scruffy", "Vulpes vulpes", "fox-family", "fox_scruffy",
     "Pale, thin and patchy, with a thin tail: most likely sarcoptic mange."),
    ("grey_squirrel", "Grey squirrel", "Sciurus carolinensis", "mammals", "grey_squirrel",
     "Pops down to drink from the rim."),
    ("cat", "Domestic cat", "Felis catus", "mammals", "cat",
     "A tabby, caught prowling past once in August."),
    ("blackbird", "Blackbird", "Turdus merula", "birds", "blackbird_male",
     "Males, females and young birds. On 22 November a male bathed again and again for over ten minutes."),
    ("magpie", "Magpie", "Pica pica", "birds", "magpie",
     "A near-daily visitor in late summer, and caught red-handed tipping soil out of a plant pot."),
    ("woodpigeon", "Woodpigeon", "Columba palumbus", "birds", "woodpigeon",
     "Drinks from the rim; most visits were in August and September."),
    ("grey_wagtail", "Grey wagtail", "Motacilla cinerea", "birds", "grey_wagtail",
     "Two visits on the morning of 18 November, picking along the near rim."),
    ("sparrowhawk", "Sparrowhawk", "Accipiter nisus", "birds", "sparrowhawk",
     "Landed right in front of the camera on 15 November, peered into the water, then perched on the far rim. "
     "The brown back and coarsely barred breast suggest a young bird."),
    ("robin", "Robin", "Erithacus rubecula", "birds", "robin",
     "One visit, hopping along the rim in late September."),
    ("grey_heron", "Grey heron", "Ardea cinerea", "birds", "grey_heron",
     "So close to the camera that mostly just its legs were in shot, until it dipped its head to the water."),
]

# Pond life: photos already on the site, from blog posts. (key, name, latin, notes, [(date, image, caption, post)])
POND_LIFE = [
    ("dragonfly_nymph", "Dragonfly nymphs", "Anisoptera",
     "The pond's apex predators, overwintering in the plant baskets. Some UK species spend up to five years underwater before emerging.",
     [("2026-10-04", "mature_dragonfly_nymphs_4oct.jpg", "Several nymphs clinging to submerged roots", "/blog/2026/10/04/sustainability/"),
      ("2026-10-04", "dragonfly_nymp_4oct.jpg", "A nymph up close among the roots", "/blog/2026/10/04/sustainability/")]),
    ("dragonfly", "Dragonfly", "Anisoptera",
     "An adult zipping around above the pond in July.",
     [("2026-07-15", "dragonfly_zoom_15jul.jpg", "Zoomed in, over the garden", "/blog/2026/07/15/dragonfly/")]),
    ("pond_snails", "Pond snails", "Gastropoda",
     "Everywhere by autumn: on the walls, the central column and every plant pot, grazing algae.",
     [("2026-08-07", "snail_07aug.gif", "Zipping along", "/blog/2026/08/07/worms/"),
      ("2026-08-07", "snail_eggs_07aug.jpg", "Eggs, with the embryos just visible", "/blog/2026/08/07/worms/"),
      ("2026-10-04", "snails_4oct.gif", "Spread across the walls and pots", "/blog/2026/10/04/sustainability/"),
      ("2026-11-12", "hawthorn_snail_12nov.jpg", "Beside a water hawthorn flower", "/blog/2026/12/14/winter/")]),
    ("crustaceans", "Tiny crustaceans", "Ostracoda, Daphnia, Copepoda",
     "Swarms of seed shrimp, water fleas and copepods: the pond's clean-up crew, and food for the nymphs.",
     [("2026-10-04", "shrimp_city_4oct.gif", "Rush hour in the clearer autumn water", "/blog/2026/10/04/sustainability/")]),
    ("mayfly", "Mayfly", "Ephemeroptera",
     "A spent spinner on the water surface: adult mayflies live only briefly, after a long life underwater as nymphs.",
     [("2026-08-24", "mayfly_24aug.jpg", "A spent spinner on the surface", "/blog/2026/08/24/heron/")]),
    ("pond_worm", "Pond worm", "Oligochaeta",
     "Recycling the silt at the bottom of the pond.",
     [("2026-08-07", "worm_07aug.jpg", "Pond worm", "/blog/2026/08/07/worms/")]),
    ("lily_aphid", "Water lily aphid", "Rhopalosiphum nymphaeae",
     "Sap-suckers on the lily pads in high summer.",
     [("2026-08-07", "aphid_07aug.jpg", "On a lily pad", "/blog/2026/08/07/worms/")]),
    ("shield_bug", "Shield bug", "Pentatomoidea",
     "Sunning itself on the rushes.",
     [("2026-07-15", "bug_15jul.jpg", "On the rushes", "/blog/2026/07/15/dragonfly/")]),
    ("painted_lady", "Painted lady", "Vanessa cardui",
     "A summer migrant from North Africa and southern Europe, next to the fountain.",
     [("2026-07-28", "butterfly_28jul.jpg", "Beside the fountain", "/blog/2026/08/07/worms/")]),
]


# Which photo (index into the list above) to use on each pond-life card.
CARD_PICK = {"dragonfly_nymph": 1, "pond_snails": 3}

# Rule: no people in any published photo, not even hands. Photos showing a person are left out;
# these are cropped clear of them instead (left, top, right, bottom in source pixels).
CROPS = {"aphid_07aug.jpg": (240, 290, 760, 860)}


def save_small(src, dst, width, quality):
    im = Image.open(src)
    if getattr(im, "is_animated", False):
        im.seek(im.n_frames // 2)  # a still from the middle of the GIF
    im = ImageOps.exif_transpose(im.convert("RGB"))
    if Path(src).name in CROPS:
        im = im.crop(CROPS[Path(src).name])
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(dst, quality=quality, optimize=True, progressive=True)


def best_frame(clip, frames_col):
    if clip in FRAME_OVERRIDE:
        return FRAME_OVERRIDE[clip]
    first = (frames_col.replace(" ", ",").split(",")[0] or "01").strip()
    f = FRAMES / clip / f"{int(first):02d}.jpg" if first.isdigit() else None
    return f if f and f.exists() else FRAMES / clip / "01.jpg"


# --- camera sightings ---
sightings = {}
with open(INV / "clip_log.tsv") as fh:
    for row in csv.DictReader(fh, delimiter="\t"):
        lab = row["animals"].strip()
        if lab not in LABELS:
            continue
        key, label = LABELS[lab]
        clip = row["clip"]
        dt = datetime.strptime(clip[:15], "%Y%m%d_%H%M%S")
        photo = f"/assets/img/animals/{clip}.jpg"
        save_small(best_frame(clip, row["best_frames"]), SITE / photo.lstrip("/"), THUMB_W, THUMB_Q)
        s = {"date": dt.strftime("%Y-%m-%d"), "time": dt.strftime("%H:%M"), "photo": photo, "label": label, "clip": clip}
        sightings.setdefault(key, []).append(s)
        for fox, clips in FOXES.items():
            if clip in clips:
                sightings.setdefault(fox, []).append(dict(s, label="Probably Smoky" if clip in PROBABLE else ""))


def yq(v):
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'


lines = ["# Generated by winter_inventory/scripts/build_animals.py. Edit the script, not this file.",
         "# Sightings are chronological. `group` is fox-family, mammals, birds or pond-life.", ""]


def entry(key, name, latin, group, card, notes, sl):
    sl = sorted(sl, key=lambda s: (s["date"], s.get("time", "")))
    out = [f"- key: {key}", f"  name: {yq(name)}", f"  latin: {yq(latin)}", f"  group: {group}",
           f"  photo: {card}", f"  notes: {yq(notes)}",
           f"  first_seen: {sl[0]['date']}", f"  last_seen: {sl[-1]['date']}", f"  count: {len(sl)}", "  sightings:"]
    for s in sl:
        out.append(f"    - date: {s['date']}")
        if s.get("time"):
            out.append(f"      time: {yq(s['time'])}")
        out.append(f"      photo: {s['photo']}")
        if s.get("label"):
            out.append(f"      label: {yq(s['label'])}")
        if s.get("post"):
            out.append(f"      post: {s['post']}")
    return out + [""]


total = 0
for key, name, latin, group, best, notes in ANIMALS:
    card = f"/assets/img/animals/card_{key}.jpg"
    save_small(BEST / f"{best}.jpg", SITE / card.lstrip("/"), CARD_W, CARD_Q)
    lines += entry(key, name, latin, group, card, notes, sightings[key])
    total += len(sightings[key])

for key, name, latin, notes, pics in POND_LIFE:
    sl = []
    for date, img, cap, post in pics:
        photo = f"/assets/img/animals/{key}_{Path(img).stem}.jpg"
        save_small(SITE / "assets" / "img" / img, SITE / photo.lstrip("/"), THUMB_W, THUMB_Q)
        sl.append({"date": date, "photo": photo, "label": cap, "post": post})
    card = sl[CARD_PICK.get(key, 0)]["photo"]
    lines += entry(key, name, latin, "pond-life", card, notes, sl)

(SITE / "_data" / "animals.yml").write_text("\n".join(lines))
size = sum(f.stat().st_size for f in OUT_IMG.glob("*.jpg"))
print(f"{len(ANIMALS) + len(POND_LIFE)} animals, {total} camera sightings, "
      f"{len(list(OUT_IMG.glob('*.jpg')))} images, {size / 1e6:.1f} MB")
