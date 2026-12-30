# Test 2: character consistency and animation (experiment only)

19.4 s, 1080x1920, 30 fps, silent. Status: **waiting for the owner's review.** Not used by the main project.
`../rig.js` (faces, hair, clothes, body) is byte-for-byte the file from test 1.

    cd experiments/visual_style_v2
    node test2/render.js test2/output/test2_1080x1920.mp4

- `motion.js`: springs, blink and speech tracks, jointed gesture hand, continuous phone grip
- `scenes2.js`: the four shots, written as short lists of (time, value) targets

## Components or frames with transitions?
Independently animated components. Every frame is redrawn from the rig; there are no generated images, no
crossfades between poses and no stretched stills. The only cuts are the three camera cuts (5.0, 10.0, 14.7 s).
Separate controls: eyelids, gaze (x, y), inner brow, brow height, smile, squint, lip press, mouth opening,
mouth width, head tilt, turn and nod, body lean, breathing, hair swing, and per arm: elbow, wrist, hand rotation.
The gesture hand also has five finger curls and a spread. Backgrounds are still drawings with camera drift,
plus moving rain.

## Limits
- Head turn is a small parallax shift, not a real rotation. One three-quarter view only.
- The phone hand is one drawn shape: it moves, rotates and taps, but its fingers do not bend individually.
- Mouth timing is hand-written; there is no audio or automatic lip sync yet.
- Movements are written by hand per shot. Reusable named actions do not exist yet.
- No legs, walking or full turns. Cloth folds do not react to movement.
