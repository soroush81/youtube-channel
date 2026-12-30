# Visual style experiment v2: Lena and Mom (prototype only)

Status: **waiting for the owner's review.** Nothing in the main project imports these files.

## Files
- `rig.js`: the two characters (faces, hair, clothes, arms, hands) and their controls
- `scenes.js`: backgrounds and the four animated shots
- `sheet.js`: character design sheets
- `render.js`, `still.js`, `stage.html`: rendering (Chromium + ffmpeg)
- `output/`: design sheets. The MP4s are git-ignored; rebuild with the command below.

    cd experiments/visual_style_v2
    node render.js output/prototype_1080x1920.mp4

## How the characters are built
- Every shape is a vector path written in code. No image from the reference is embedded. Proportions and
  poses were measured from the owner's reference sheet.
- A character is a set of point lists plus a pose: blink, gaze, brows, smile, mouth opening, head tilt, etc.
  The same drawing is used in every shot, so the face stays consistent.
- Hair is about 130 to 150 tapered locks per character, generated from hand-placed guide curves with a fixed seed (no flicker).
- An arm is a shoulder, elbow and wrist point. Hands are four drawn poses: hold phone, phone at ear, hand to chin, rest.

## Limits
- One head angle (three-quarter view, facing right). A front, side or left view needs new drawing.
- Mouth has open/close, width and smile only. Timing in the test is by hand and there is no sound.
- "Worried" reads mostly from the brows; the mouth does not turn down much.
- Hands switch between fixed poses; fingers do not bend. Mom's phone changes pose in one frame while moving.
- Visible to about hip level only. No legs, walking or full turns.
- Hair moves gently as one mass. Cloth folds do not react to movement.
- Hair is a little more graphic, and light a little flatter, than in the painted reference.

## Can it replace the current style?
Yes for phone, talking and reaction scenes, without rebuilding the pipeline. Research, script, narration,
subtitles, QC and packaging are not affected.
- As still images: works with the current renderer as it is (it takes one PNG per scene).
- As animation: `modules/video_editor.py` needs one new input type (a ready-made clip instead of a PNG),
  and mouth timing should come from the narration audio.
- Per story: each new character, head angle or hand pose has to be drawn once, then it is reusable.
- Render time measured here: 354 frames in about 90 s on 4 cores. A fully animated 8.5-minute video would be
  about 65 minutes (extrapolated, not tested).
