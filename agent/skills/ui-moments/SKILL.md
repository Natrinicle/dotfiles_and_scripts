---
name: ui-moments
description: >
  Use when creating UI Moments-style CSS/HTML micro-interactions (Orbit Pair,
  Ink Switch, Like Burst, 6×6 gallery). Triggers: ui-moments, guanmo gallery,
  CSS loader motif, UI Moments. Skip Motion Canvas, Manim, Remotion, unlabeled
  video.
---

# UI Moments

Standalone HTML/CSS/JS controls and loaders in the guanmo-ai gallery grain:
monochrome tokens, CSS `@keyframes`, one centered control per card. Original
pack prose. MIT clone is the reference; do not vendor the gallery.

## Pick the picture

| Ask | Skill / tool |
|-----|----------------|
| UI Moments-style micro-interaction / CSS loader | **this skill** |
| CSS/HTML platform APIs (view transitions, popover, switch) | **modern-web-guidance** |
| One-file three.js / JS-Python `f(t)` frames | **code-drawn-media** |
| TypeScript vector explainer / `makeScene2D` | **motion-canvas** |
| Python math / diagram animation | **manim** |
| Landing/icon gallery before a new UI identity | **design-inspiration** |
| Unlabeled generated clip | **imagine** `reference_to_video` |

Load **modern-web-guidance** in the same turn for the CSS/JS APIs the
control uses. Do not grow those skills to cover this gallery.

## Reach

Clone (MIT, HEAD `a82d4693aa965034e676f0abf3bd4fcbdac8243c`):

`${HOME}/repos/external/ui-moments`

Missing clone:

```bash
git clone https://github.com/guanmo-ai/ui-moments.git "${HOME}/repos/external/ui-moments"
```

Palace unique phrase: `ui-moments guanmo-ai MIT originals loaders orbit-pair 2026-12-19`

License: clone `LICENSE`. Third-party fonts and featured-component examples
keep their own notices in `CREDITS.md`. Originals and original loaders are
MIT project code.

## Exemplars

Open the clone. Copy one card, then write a **new** standalone HTML.

| Kind | Path |
|------|------|
| Core controls (Ink Switch, …) | `gallery/originals/index.html` |
| Visual | `gallery/originals/visual.html` |
| Gestures | `gallery/originals/gestures.html` |
| Actions (Like Burst, …) | `gallery/originals/actions.html` |
| Inputs | `gallery/originals/inputs.html` |
| Color | `gallery/originals/color.html` |
| Shared tokens / motion | `gallery/originals/interaction.css` |
| Shared script | `gallery/originals/interaction.mjs` |
| Original loaders (Orbit Pair, …) | `gallery/loaders/motifs.mjs` |

Cards are marked `<!-- standalone:<key> -->` plus matching `-style` and
`-script` blocks. Orbit Pair is `key: 'orbit-pair'` in `motifs.mjs`
(two dots, opposite orbits, shrink on meet).

## Make one

1. Name the control (one motion, one caption).
2. Open the closest exemplar. Steal grain (size, tokens, easing), draw
   original motion.
3. Load **modern-web-guidance** for the platform APIs in play.
4. Write one HTML file the user can open. Inline the CSS/JS the control
   needs. Keep the MIT copyright notice when a motif is copied.
5. Preview on loopback. Originals use ES modules, so serve the clone root:

```bash
python3 -m http.server 5173 --bind 127.0.0.1
```

Then open `http://127.0.0.1:5173/gallery/originals/index.html` or the new
file. A one-file control with no `import` may open as `file:`.

6. Verify in the browser: click/toggle, reduced-motion, light and dark if
   the exemplar has both.

Host demo of original grain (no `gallery/` copy): `examples/demo.html`.
Six cards: Cross Orbit, Tide Switch, Spark Mark, Arc Trail, Play Split,
Ripple Pad. Serve from `examples/` or open as `file:`.

`npm run setup` pulls Fluent UI and Astryx for the **full** 144-card site.
Skip it for a single new control.

## Verify

- Motion matches the brief (timing, loop, hit target).
- Control is keyboard-reachable when it is a switch, button, or slider.
- `prefers-reduced-motion: reduce` does not leave a broken mid-frame.
- Output is the HTML (and optional MP4 of that page). Gallery `_site/`
  stays out of git.

## Do not

- Vendor `gallery/` into a toolkit
- Invent `${HOME}/repos/ui-moments-toolkit`
- Pack Remotion skills for this job
- Call `image_gen` / `reference_to_video` for labeled UI controls
- Treat Motion Canvas `makeScene2D` or Manim `Scene` as this grain
