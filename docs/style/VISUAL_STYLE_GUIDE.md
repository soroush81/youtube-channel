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
- Colour treatment (A warm-soft / B vibrant-modern / C rich-contrast): owner to choose; applied by role via
  `stories/color_test.py:grade()`.
