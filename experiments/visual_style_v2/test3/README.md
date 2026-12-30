# Test 3: the illustrated world

Isolated experiment. Nothing in the main project uses these files, and `rig.js`, `scenes.js` and `test2/` are unchanged.

**Goal:** environments, props, light and composition at the same level as the characters, with varied camera distances.

| # | Set | Framing | What the place says |
|---|---|---|---|
| 1 | Rainy street at dusk | Wide, slow push-in | One lit window among many: Lena, alone |
| 2 | Living room | Wide | One person on a sofa made for three; the family photo on the shelf |
| 3 | Living room | Medium close | She looks away, then back to the message |
| 4 | Kitchen | Wide / medium, Mom stirs | Warmth, carrots, family photo and drawing on the fridge |
| 5 | Soup pot | Detail | Care you can see: one bowl filled, one waiting |
| 6 | Kitchen | Medium close, phone call | Mom calls |
| 7 | Bedroom at night | Medium, pulls out to wide | Same rain, now cosy: quilt, moon, small lamp |

## How it is built
- `world.js`: drawing kit (wood, wallpaper, curtains, cushions, sofa, plants, books, frames, lamps, windows with views, crockery, rain, steam) and a closed hand for holding handles.
- `sets.js`, `sets2.js`: five sets, each a stack of layers at different depths.
- `player.js`: camera with parallax per layer, coloured light per set, vignette, fine paper grain.
- `scenes3.js`: the seven shots and the performances (test 2 motion layer).
- Render: `node test3/render.js test3/output/test3_1080x1920.mp4`. Stills: `node test3/render.js stills out.png 1 5 13`.

## Known limits
- No sound; Mom's mouth movement is hand-timed, not driven by a voice.
- Characters have no legs: the blanket, counter and quilt hide them. The walker in the street is a small simple figure, not a rigged character.
- Sets are seen from one direction; the camera can push, pull and slide, not turn around the room.
- Characters are drawn with a three-quarter face only.
- Render time: 888 frames (29.6 s) in 6 min 43 s on 4 cores. The detailed sets are slower than test 2.

## Revision 2: street scale
Lena was more than twice life size in the window. The facade now follows one scale (116 px = 1 m): Lena is reduced from 0.115 to 0.042, stands in a small drawn room behind the curtains and the normal window bars, and is seen from the hips up. Also corrected: street lamp, umbrella, tree leaves, window lamps and plants, shop books, awning height. Other six shots unchanged. Output: `test3_v2_*`.
