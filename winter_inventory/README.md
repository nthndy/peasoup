# Winter inventory: pond cam review, 2026-12-14

Sources: `~/Downloads/Photos-1-001 (6).zip` (150 clips of 20 s each, 7 Aug – 12 Dec 2026) and `Photos-1-001 (7).zip` (12 extra extended recordings, `UBox_YYYY-MM-DD_*.mp4`, 4–95 s, plus 36 snapshot JPGs in `raw/snapshots/`). All in `raw/`.
Extended recordings are logged by the camera's on-screen clock with an `m` suffix (e.g. `20261115_103546m`), because their file names drift by 1–2 h. Map: `work/extended_clip_map.tsv`. The snapshots are stills from the same visits or of an empty pond, so they aren't counted.
`raw/`, `frames/`, `frames_hi/` and `work/` are local only (see `.gitignore`).
Every clip was checked by eye at 1 frame every 2 s (contact sheets in `work/sheets/`). One line per clip is in `clip_log.tsv`.

## What lives where
- `collages/`: blog images. `winter_*` (Oct–Dec only, 11 tiles), `all_year_*` (15 tiles), `fox_family_*` (4 tiles). Each comes `_labelled` and `_unlabelled`.
- `best_shots/full_frame/<animal>.jpg`: one picture per animal, the original frame (camera date stamp kept).
- `best_shots/cropped/<animal>.jpg`: the same picture, cropped to the animal (4:3, 1200 px wide).
- `best_shots/cropped/grey_heron_wide.jpg`: a wide crop of the heron with the S-neck, head and both feet. A 4:3 tile can't hold all of it.
- `best_shots/index.csv`: animal → label, date/time, source video, frame, crop box.
- `scripts/`: `contact_sheets.py`, `gridview.py`, `build_outputs.py` (re-run: `python3 -I winter_inventory/scripts/build_outputs.py winter_inventory`, from the repo root; needs the local `frames/`).

## Species (clips containing each)
| Animal | Winter, Oct–Dec (113 clips) | Aug–Sep (47 clips) |
|---|---|---|
| Red fox | 72 | 8 |
| Blackbird (male, female, young) | 13 | 3 |
| Grey squirrel | 7 | 3 |
| Grey wagtail | 2 | 0 |
| Woodpigeon | 2 | 6 |
| Sparrowhawk | 2 | 0 |
| Magpie | 0 | 17 |
| Robin | 0 | 1 |
| Tabby cat | 0 | 1 |
| Grey heron | 0 | 1 |
Other clips: people (gardening or walking past) 10, empty or unreadable 12. Two clips appear twice in the zip (`~2`/`~3` suffix) and are counted once.

## The foxes
Most night clips are infrared (black and white), so individuals can only be told apart in daylight colour clips. Three distinct coats:
- **Ginger**: vivid deep-orange, full healthy coat. 3 Oct, 20 Oct (three clips, one extended), 17 Nov.
- **Smoky**: greyish-fawn body with ginger head, dark legs, white chest, slimmer build. 10 Oct (brought food to the pond edge), 14 Nov, 4 Dec. 25 Nov is probably Smoky.
- **Scruffy**: pale grey, thin, patchy fur and a thin tail, consistent with sarcoptic mange. 29 Oct (two clips), 26 Nov.
- 15 Oct, 02:41: two foxes drinking side by side (infrared).
Confidence: high that Scruffy is distinct; moderate on Ginger vs Smoky (light and camera position vary). Night visits are not assigned to an individual.

## Notes for the post
- Foxes appear in about two-thirds of winter clips (72 of 113), at all hours, often several times a night (e.g. 28 Oct: 00:56, 01:37, 01:52, 03:56, 07:02, 18:03).
- 22 Nov: a male blackbird bathing repeatedly between 09:02 and 09:13.
- The female blackbird (12 Dec) is heavily speckled; a song thrush is a less likely alternative.
- 15 Nov, 10:35: a sparrowhawk landed on the near rim, peered into the water, then perched on the far rim for a while. Brown back and coarse barring on the breast suggest a young bird (possibly a female), but that's from video, so hedge it.
- The wagtail shot is heavily enlarged from a small part of the frame, so it is softer than the others.
