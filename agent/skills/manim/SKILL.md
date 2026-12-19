---
name: manim
description: >
  Use when creating mathematical or technical animations in Python with
  Manim Community (Scene, construct, Create, FadeIn, MathTex). Triggers:
  manim, 3blue1brown-style, math explainer video, NumberPlane, Axes,
  TransformMatchingTex. Skip Motion Canvas TypeScript scenes
  (motion-canvas), unlabeled generated clips (imagine), labeled system
  GIFs (system-flow-viz), one-file three.js films (code-drawn-media).
---

# Manim Community

Python scenes that draw math and diagrams, then render to video with
Cairo/FFmpeg. Own-project copy only. This is original pack prose, not a
vendored SKILL.md.

## Pick the picture

| Ask | Skill / tool |
|-----|----------------|
| Python math / diagram animation | **this skill** |
| TypeScript vector explainer / `makeScene2D` | **motion-canvas** |
| CSS/HTML motion, view transitions | **modern-web-guidance** |
| UI Moments-style CSS/HTML micro-interaction | **ui-moments** |
| One-file three.js / JS-Python `f(t)` frames | **code-drawn-media** |
| Labeled systems and data-flow GIFs | **system-flow-viz** |
| Unlabeled generated clip | **imagine** `reference_to_video` |

Do not grow those skills to cover Manim scenes.

## Install

Prefer an isolated tool, not apt `python3-manim`:

```bash
uv tool install manim
```

`pipx install manim` is the same shape. A project venv is fine when the
user already has one. System packages (cairo, ffmpeg, a LaTeX engine)
must already be present; do not `apt install` a pile of TeX live unless
the user named that.

Smoke:

```bash
manim --version
```

## Scene shape

One file, one `Scene` subclass, work happens in `construct`:

```python
from manim import *


class SquareToCircle(Scene):
    def construct(self):
        circle = Circle(color=BLUE)
        square = Square(color=RED)
        self.play(Create(square))
        self.play(Transform(square, circle))
        self.play(FadeOut(square))
```

Render a preview (low quality, preview player):

```bash
manim -pql square_to_circle.py SquareToCircle
```

| Flag | Meaning |
|------|---------|
| `-p` | Preview after render |
| `-ql` | Low quality (fast) |
| `-qm` / `-qh` | Medium / high |
| `-qk` | 4K, only when the user named it |

Output lands under `media/videos/<file>/<quality>/`. Do not commit
`media/`.

`MathTex` needs a LaTeX engine. If LaTeX is missing, use `Text` / `MarkupText`
and say so. Do not silently skip the formula.

## Verify

1. Render `-pql` and watch the preview.
2. Check timing, overlap, and unreadably small type.
3. Raise quality only after the motion is right.
4. Leave `media/` out of git.

## Do not

- Vendor the Manim Community monorepo into a toolkit
- Invent `${HOME}/repos/manim-toolkit`
- Call `image_gen` / `reference_to_video` for labeled math explainers
- Treat Motion Canvas `makeScene2D` as Manim (that is **motion-canvas**)
- Pack Remotion skills for this job (Remotion License, skip pack)
