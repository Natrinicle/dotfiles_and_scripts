# Motion engineering (HUD / `render(t)`)

Use when the video is a page that draws every frame from time, not a
timeline editor. Keep the 4-bot split only when direction, scenes, 3D,
and encode would otherwise share one context.

## File contract

```text
shots.md     Director owns. Timing, order, on-screen each second.
/scenes      Animator owns. One HTML file per shot. window.render(t).
/assets      Modeler owns. .glb or PNG sequences. Optional.
/out         Renderer owns. Stills, contact sheet, mp4. Never edits scenes.
```

Nobody forwards a whole chat. The next bot reads the named file.

## Animator brief

Turn one shot from `shots.md` into one HTML file.

- Expose `window.render(t)`. Same `t` → same pixels.
- Motion comes from `t`. No `setInterval`, no `requestAnimationFrame`,
  no CSS transitions (those run on the browser clock and skip or half-play
  when Renderer jumps frame-to-frame).
- Seeded random. Never `Math.random()`.
- Local fonts. Viewport named in `shots.md` (default 1080×1920).
- Send stills at 3 values of `t`. Wait for ok before Renderer.

Helper values (keep in one small file so each scene does not rewrite them):
seeded `rand`, `clamp`, `easeOut`, `easeInOut`, `between(t, a, b)` → 0
before `a`, 1 after `b`, ramp inside.

## Renderer loop

Need Node, Playwright Chromium, and ffmpeg on PATH.

1. Open the scene. For each frame `i`, `page.evaluate("render(" + i/FPS + ")")`.
2. JPEG stills (quality ~92) piped into ffmpeg `image2pipe` / libx264.
   PNG is slower; after x264 you will not see the difference.
3. Wait for image decode before a screenshot when a PNG sequence is the
   background, or you get blank frames.
4. Music last, video stream copied (`-c:v copy`). Optional: find the
   loudness jump in the track and put the main cut on that second.

Contact sheet before a full render: stills at the shot boundaries in
`shots.md`, tiled. Fix overlap, off-edge labels, panels that never fade
in. Then render.

Re-render only the scene that changed.

## Optional 3D

Modeler runs Blender headless only when a shot needs it. PNG frames go
back into the same `render(t)` as an image sequence; HUD layers keep
using `t`.

Palace-index only (do not pack, do not invent `{HOME}/repos/{skill}-toolkit`):

- blender-mcp (scene Python / screenshots)
- commercial text-to-3D MCPs
- Instant Meshes / QuadriFlow (retopo libraries, no `SKILL.md`)
- Theatre.js (library, no `SKILL.md`)

Already packed: **motion-canvas**, **manim**. Remotion License: skip.

## Optional pin-to-footage

OpenCV optical flow → `tracks.json`. `render(t)` draws boxes at those
points. Own footage only.

## Common misses

- Ask for a scene with `render(t)`, not "an animation".
- One bot for direction + shaders + encode drops timing. Split jobs.
- Full render to find a typo. Three stills first.
- Time-based `Math.random()`: frame 212 must stay frame 212.

## Source

Methods adapted from a public 2026-12 X article on code-as-motion
(`window.render(t)`, file-handoff bots, Playwright stills). Starter text
is rewritten for this pack. Unique phrase:
`0x_rody motion engineering 2129165674765295713 render(t) 2026-12-05`
