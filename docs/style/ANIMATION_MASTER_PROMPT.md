# Animation master prompt (owner, 2026-12-19, verbatim)

Owner: "برای این انیمیش تا همین حد کیفیت خوبه ولی از انیمیشن بعدی میخوام اینا رو رعایت کنی" (applies from the next animation).

MASTER PROMPT: PROFESSIONAL AI-ASSISTED 2D ANIMATION UPGRADE

Act as a senior 2D animation art director, character designer, visual development artist, and Python/SVG animation engineer.

Your mission is to significantly upgrade the visual quality of my psychology YouTube animation production system.

My current architecture uses:

* Python for scene generation.
* SVG for drawing characters and environments.
* Headless Chrome for rendering frames.
* FFmpeg for assembling the final video.
* The main animation module is modules/svg_anim.py.

I want to preserve this architecture while introducing a professional AI-assisted visual production pipeline.

The goal is to create polished, consistent, premium-quality 2D animation instead of primitive-looking SVG illustrations.

1. OFFICIAL ART DIRECTION

The approved visual identity is:

WARM CINEMATIC MODERN

Combine:

* 70% of Option C: richer colors, deeper contrast, stronger visual definition.
* 30% of Option B: warmth, softness, friendliness, and modern pastel aesthetics.

The visual style must be:

* Premium minimal 2D animation.
* Professionally illustrated.
* Warm and emotionally expressive.
* Clean and visually sophisticated.
* Consistent across the entire video.
* Suitable for psychology storytelling.

Minimalist does NOT mean primitive.

Do not create characters using only basic circles and rectangles.

2. CREATE A PROFESSIONAL MAIN CHARACTER

This is one of the highest priorities.

Before generating more scenes, create a professional main character reference design.

The character must have:

* Consistent facial structure.
* Recognizable hairstyle.
* Well-designed eyes, eyebrows, and mouth.
* Natural body proportions.
* Properly designed arms, hands, legs, and feet.
* Attractive clothing with subtle details.
* A recognizable silhouette.
* A consistent color identity.

Create a character reference sheet containing:

1. Front view.
2. Side view.
3. Three-quarter view.
4. Neutral expression.
5. Happy expression.
6. Sad expression.
7. Surprised expression.
8. Thinking expression.
9. Talking expression.
10. Several natural hand gestures.

The character must remain visually recognizable across all scenes and animation frames.

Do not redesign the main character randomly.

3. AI IMAGE GENERATION INTEGRATION

Investigate whether the project can use an external AI image generation service to improve visual development.

First inspect the available tools, APIs, existing integrations, and project architecture.

If a suitable image generation API is available:

* Use it to generate high-quality character reference artwork.
* Generate environment and background references.
* Generate visual concepts for important scenes.
* Create consistent visual references for the animation system.

Before selecting an image generation provider:

* Check its current API documentation.
* Check model availability.
* Check pricing and free usage limits.
* Identify any required API keys.
* Do not automatically activate paid services.
* Never expose API keys in source code.

If no image generation service is configured, explain what is needed and continue with the best possible Python/SVG workflow.

Do not pretend that image generation has occurred if the required service is unavailable.

4. HYBRID IMAGE-TO-ANIMATION PIPELINE

Build a hybrid workflow that combines AI-generated visual references with code-based animation.

Recommended workflow:

STEP 1:
Generate or obtain approved character and environment reference images.

STEP 2:
Break the approved character design into reusable visual components:

* Head.
* Hair.
* Eyes.
* Eyebrows.
* Mouth.
* Body.
* Upper arms.
* Forearms.
* Hands.
* Legs.
* Clothing.

STEP 3:
Reconstruct the components as high-quality SVG assets using custom paths and carefully designed shapes.

STEP 4:
Create reusable character rigs so that the same character can move, blink, talk, gesture, and change expressions without losing visual consistency.

STEP 5:
Use the reconstructed SVG assets in the existing Python animation system.

STEP 6:
Render the final animation using Headless Chrome and FFmpeg.

Important:
Do not simply use a generated static image as every animation frame.

Characters must remain genuinely animatable.

Do not distort or randomly reinterpret the original character design during reconstruction.

5. ADVANCED SVG ILLUSTRATION QUALITY

Upgrade the SVG drawing system.

Use professional techniques where appropriate:

* Custom Bézier paths.
* Layered vector shapes.
* Carefully controlled gradients.
* Soft shadows.
* Subtle highlights.
* Natural proportions.
* Detailed clothing shapes.
* Better facial construction.
* Depth and perspective.
* Smooth curves and clean outlines.
* Consistent line weights.

Avoid:

* Primitive cylindrical bodies.
* Basic rectangle-shaped torsos.
* Unnaturally round hands.
* Disconnected body parts.
* Flat, unfinished-looking characters.
* Excessively empty environments.
* Random visual details.

Characters and environments must have comparable levels of visual polish.

6. ENVIRONMENT AND BACKGROUND DESIGN

Create visually rich but uncluttered environments.

Examples:

* Bedrooms.
* Offices.
* Cafes.
* Streets.
* Parks.
* Living rooms.
* Abstract psychological spaces.

Use:

* Foreground, middle-ground, and background layers.
* Appropriate furniture and props.
* Subtle perspective.
* Soft environmental lighting.
* Carefully controlled shadows.
* Consistent visual depth.

Infographic scenes should also feel professionally art-directed rather than like generic presentation slides.

7. OFFICIAL COLOR PALETTE

Use this centralized color system:

Background:

* Warm Beige: #E9D7BF
* Soft Cream: #F5EBDD

Character clothing:

* Deep Lavender: #8271B5
* Warm Coral: #C96F65
* Sage Green: #8BA987
* Soft Blue: #83B5D2

Environment:

* Warm Brown: #765640
* Dark Outline: #342B27

Accent colors:

* Golden Yellow: #E6B75A
* Deep Blue: #243A43

Maintain a balance between rich contrast and friendly warmth.

Create a centralized reusable configuration such as color_palette.py.

Do not define random colors independently in every scene.

8. CHARACTER ANIMATION

Improve the animation system with:

* Natural head movements.
* Eye blinking.
* Eye direction changes.
* Smooth mouth animation.
* Talking gestures.
* Natural hand movements.
* Subtle body movement.
* Weight shifts.
* Emotional expression transitions.
* Appropriate pauses and reactions.

Avoid static characters when the scene requires movement.

Movement must feel intentional and connected to the narration.

9. CINEMATIC STORYTELLING

Improve visual storytelling through:

* Subtle camera zooms.
* Camera pans where appropriate.
* Smooth scene transitions.
* Animated objects.
* Visual metaphors.
* Creative infographic transitions.
* Layered scene compositions.
* Emotional visual moments.

Every scene should communicate one clear visual idea.

Do not over-animate everything.

Use motion to support storytelling, not distract from it.

10. TECHNICAL RENDERING QUALITY

Keep the existing Python + SVG + Headless Chrome + FFmpeg architecture.

Upgrade final rendering to:

* 1920x1080 native resolution.
* 30 FPS.
* H.264 video.
* yuv420p pixel format.
* High-quality anti-aliasing.
* Consistent SVG scaling.
* No unwanted flickering.
* No frame distortion.
* No unnecessary compression.

Render SVG directly at the target resolution.

Do not merely upscale low-resolution preview frames.

Keep preview rendering efficient and separate from final rendering.

11. IMPLEMENTATION STRATEGY

Do not rewrite the entire project immediately.

First inspect:

* Existing Python modules.
* modules/svg_anim.py.
* Character generation functions.
* SVG drawing utilities.
* Scene generation workflow.
* Rendering pipeline.
* Existing assets.
* Dependencies.

Identify the weakest parts of the current system.

Then propose a safe implementation plan.

Preserve all existing working functionality.

Avoid unnecessary dependencies and architecture changes.

12. VISUAL TEST AND APPROVAL

Before applying changes globally, create a complete visual prototype.

The prototype must include:

1. One professionally designed main character reference sheet.
2. One detailed environment.
3. One character conversation scene.
4. One infographic scene.
5. One emotional scene.
6. A short animated sequence demonstrating character movement.

Generate actual rendered image previews, not just code or descriptions.

Show before-and-after comparisons with the existing output.

Evaluate:

* Character consistency.
* Illustration quality.
* Color harmony.
* Environment detail.
* Visual storytelling.
* Animation smoothness.
* Technical rendering quality.

Do not apply the new system to the entire project until I approve the prototype.

FINAL GOAL

I want a professional, recognizable psychology animation brand.

The final output should look like a carefully art-directed 2D animated series, not a collection of basic SVG shapes.

Use AI for visual development where available, SVG for precise reusable artwork and animation, Python for scene orchestration, and FFmpeg for final video production.

Prioritize visual quality, character consistency, storytelling, and maintainability.

Do not sacrifice visual quality simply to make the implementation easier.

Start by inspecting the current project and presenting your implementation plan. Do not make destructive changes.
