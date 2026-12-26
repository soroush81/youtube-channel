# Visual style guide (DRAFT, waiting for owner approval, 2026-12-19)

Owner request (2026-12-19): one consistent character design and colour system for every scene; test first, no global
changes before approval. Code: `modules/character.py` (rig), `modules/style.py` (palette + environments).
Tests: `stories/consistency_test.py`, `stories/color_test.py` (images in `exports/previews/consistency_test/`, `color_test/`).

## Characters (one rig for everyone)
- Always `character()` from `modules/character.py`; never a local bust/slab body. Same proportions for all:
  head at y − 92s, shoulders at y, hips y + 300s, feet y + 760s. Size `s` 0.6–0.9 in 1920×1080.
- Every visible person has a full body when the floor is in frame (`full=True`, `sit=True` or `walk=True`); busts only
  behind a table/counter.
- Dot eyes with highlights, soft blush, mitten hands with a thumb, sleeve cuffs, light shading on the torso.
- Always alive: blinking (automatic), breathing, talking mouth from word timings, eased expression changes.
- Recurring cast keeps its look and colours (`CAST` in `modules/style.py`): Lena lavender + bun, Jess coral + curls,
  Nora teal + long hair, stranger sage + short. Extras: mustard, slate.

## Environments (no empty backgrounds)
- Every scene has a place: `interior()` (wall, wainscot, floor planks) + at least 2 props (window, picture, shelf, plant,
  rug, lamp), or an outdoor set (park with layered hills/trees, street with buildings, windows, lamps).
- One light source (window or sun) with a soft beam; contact shadows under every person and object.
- Text: pills (`label_pill`) and Anton titles never cover a face; bubbles above/next to the head, tail to the mouth.

## Colour roles (`P` in `modules/style.py`)
- Background: warm walls #efe1d1 / #e0ccb6, floor #b98f6a, sky #9fc4de.
- Clothing (primary/secondary): lavender #7a6fa8, coral #c9736b, teal #4f8a9a, sage #8aa37b, mustard #d9a441, slate #5b7bb0.
- Accent: #e0552b (one thing per scene), highlight yellow #f2b84b.
- Outline/shadow: ink #2a2233, shadow #3a2a1e at 12–18% opacity. No neon, no heavy gradients (max one soft wall/sky gradient).
- Colour identity: **WARM CINEMATIC MODERN** (owner 2026-12-19: 70% option C depth + 30% option B warmth).
  Official palette and moods live in `config/palette.yaml`; every frame goes through `modules/style.brand(svg, mood)`.
  Core: cream #F5EBDD / beige #E9D7BF backgrounds, lavender #8271B5, coral #C96F65, sage #8BA987, soft blue #83B5D2,
  warm brown #765640 furniture, outline #342B27. Other colours are allowed when harmonious (graded automatically).
- Moods (light soft-light wash, chosen per scene, never mechanical): loneliness, relationships, anxiety, happiness, reflection.
- Contrast rule (from the check, `exports/previews/art_direction/checks_v2.json`): soft blue (Nora) and sage (stranger)
  are close to sky/grass in lightness: never put them flat against sky or grass; keep a cream/brown/wall area behind,
  or a darker element (bench, wall, tree trunk) between. Lavender and coral read well everywhere.
- Character rig v3: head ×1.12, tapered limbs, shaped sweater (waist, ribbed hem, collar, folds), hips, knee creases,
  trouser hems, shoes with soles.

## Caption band (2026-12-19)
Burned-in word captions sit at the bottom centre (16:9) or the lower third (9:16). Keep the bottom ~15% of every scene
free of drawn text, labels and numbers, so captions never sit on top of in-picture writing.
