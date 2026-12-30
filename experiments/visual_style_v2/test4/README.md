# Test 4: refinement (scale, bodies, continuous animation)

Isolated. `rig.js`, `scenes.js`, `test2/`, `test3/` and the main project are unchanged by this test.

## What was wrong and what changed
| Issue | Cause found | Change |
|---|---|---|
| Lena oversized on the sofa | Drawn about 2.2x life size against the sofa, head large for the shoulders | New seven-heads-tall body with hips, knees, feet; every set has a pixels-per-metre scale |
| Mom oversized in the kitchen | About 2.7x life size against the counter | Same body system; back wall and counter lowered; pot, bowls, fridge resized |
| Second Lena in a frame | Not a compositing bug: the family photos reused the character drawings (test 3 shots 2, 3, 4 and 6 contained them) | New photo artwork: mother and child under an umbrella, from behind |
| Stiff or crossed arms and hands | Automatic elbow bent the wrong way; one splayed hand used everywhere | Elbow keyed per pose; new relaxed hand |
| 512x910 delivery | Every exported file is 720x1280 or 1080x1920; no 512 px step exists in the pipeline | Cause is outside the render (possibly the viewing app); not confirmed |

## Architecture
1. `rig.js`: heads, hair, faces (identity). Never edited.
2. `test4/body.js`: skeleton bodies, legs, garments, hands, arm poses.
3. `test2/motion.js`: springs, blinks, eye movement, mouth shapes.
4. `test4/sets*.js`: sets as depth layers. `test4/scenes4.js`: performances and camera.
5. `render.js`: each frame is drawn as vectors in a 1080x1920 browser page, captured, encoded at 30 fps. No upscaling.

## Known limits
- No sound; mouth timing is by hand.
- One three-quarter head drawing (plus Lena from behind). No profile or true front view.
- No walking, and no standing up or sitting down on screen. Mom has no legs yet; the counter hides them.
- Hands: phone grip, relaxed, closed around a handle. Other actions need new hand drawings.
- Cloth folds do not react to movement.

## Checks on the finished render
- 1080x1920, 30 fps, 1485 frames, 49.5 s, 9 shots; rendered in 12 min 58 s with 4 parallel pages. By proportion, 60 to 90 s would take about 16 to 24 min.
- Largest frame differences fall exactly on the 8 cuts; no jump inside a shot.
- Sampled frames of all shots: one Lena or one Mom per frame.
- Seen and not yet fixed: a few loose leaves on the kitchen tiles; Lena's left hand briefly passes over the phone in the hallway.
- `output/compare_window.png` and `output/compare_sofa.png`: first test 3 on the left, test 4 on the right.
