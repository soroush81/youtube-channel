# Animation prototype: rig v5 (2026-12-19)

Built for the owner's master prompt (`docs/style/ANIMATION_MASTER_PROMPT.md`, "Build the prototype").
Nothing is applied to the project yet: this waits for the owner's approval.

## What was built
| Part | File | Output (`exports/previews/prototype/`) |
|---|---|---|
| AI visual development (free FLUX, 4 images, ~625 of 10,000 free Neurons) | `modules/cf_image.py` | `concepts/` (reference only, never used in frames) |
| Character rig v5 (hand-built SVG from the concepts) | `modules/rig5.py` | — |
| Character reference sheets: front / three-quarter / side, 6 expressions, 5 hand shapes | `stories/proto_reference.py` | `lena_reference_sheet_v4.png`, `jess_reference_sheet_v4.png` |
| Layered café environment (background / middle / blurred foreground, parallax) | `stories/proto_scenes.py` | `environment_cafe_v2.png` |
| Conversation scene (Lena + Jess, 3/4 view, lip-sync, bubbles) | same | `scene_conversation_v2.png` |
| Infographic inside the story world (routine days stack and blur, new days glow) | same | `scene_infographic_v2.png` |
| Emotional scene (night, rain, lamp warms up: sad → hopeful) | same | `scene_emotional_v2.png` |
| Short animated sequence, 21 s, native 1920×1080, 30 fps, H.264 yuv420p, 2× supersampled | same | `prototype_sequence_v1.mp4` |
| Before/after (stacked, full resolution) | — | `before_after_{conversation,infographic,emotional}_v1.png` |

## Rig v5 vs rig v4
- **Head turns for real:** one continuous `turn` (front → three-quarter → profile, both directions); the face outline
  morphs, features sit on a sphere, hair covers the back of the skull, the bun moves behind. v4 only slid features.
- **Real hands:** five shapes from outlined fingers (relaxed, open palm, point, fist/hold, chin), rotated with the forearm.
  v4 had round mitts.
- **Clothing with detail:** turtleneck roll collar, ribbed hem and cuffs, folds, light gradient, side shading.
- **Seamless limbs:** outline-then-fill tapered limbs (no seams at elbows/knees); legs, trousers and loafers turn with the body.
- **Same motion engine** as v4 (blinks, saccades, staggered expressions, viseme lip-sync, IK, breathing, idle noise).

## Self-evaluation (honest)
| Criterion | Score | Notes |
|---|---|---|
| Character consistency | 8/10 | One rig, fixed proportions, the same colours everywhere; turns hold up in both directions. Profile body is still a narrowed front torso (no chest curve yet). |
| Illustration quality | 7/10 | Clearly above v4 (faces, hands, clothes). Still simpler than a hand-animated studio; table-resting arms look a bit stiff. |
| Colour harmony | 8/10 | Only palette colours (+ shades), every frame through `brand()`; deep blue + golden yellow carry the night scene. |
| Environment detail | 8/10 | Three depth layers, parallax, depth-of-field blur, life in the background (passer-by, steam, swaying lamps). |
| Storytelling | 7/10 | Each scene has one clear beat; the infographic lives in the story world. Needs real narration to judge timing. |
| Animation smoothness | 7/10 | 30 fps, eased camera, staggered expressions; pose changes could use more anticipation. |
| Technical quality | 9/10 | Native 1080p (drawn at 3840×2160, Lanczos once), H.264 High yuv420p, no upscaling. |

## Known limits / next steps if approved
- Profile torso shape, sitting legs (now hidden by furniture), walking with the new legs: next iteration.
- Render cost: ~0.3–0.6 s per frame at 2× (about 3× v4); a 5-minute video ≈ 1–1.5 h of rendering.
- Migration would be per scene (`figure()` replaces `character()`), one video at a time, after approval.
