---
name: audio-visualize
description: >
  Use when drawing a live Web Audio spectrum, waveform, Milkdrop
  visualizer, or React voice-bar overlay. Triggers: audio visualize,
  spectrum analyser, waveform canvas, butterchurn, siriwave, peaks.js,
  audioMotion. Skip HUD window.render(t) (code-drawn-media), CSS motion
  (modern-web-guidance), unlabeled generated clips (imagine).
---

# Audio visualize

Web Audio graphs that paint a canvas or WebGL overlay from an
`AudioContext`. Original pack prose. Do not vendor the libraries.

## Pick the picture

| Ask | Skill / library |
|-----|-----------------|
| Live frequency bars / analyser | **this skill** (`AnalyserNode`) |
| Oscilloscope / overview waveform | **this skill** |
| Milkdrop / Winamp-style WebGL | **this skill** (butterchurn) |
| HUD / `window.render(t)` film | **code-drawn-media** |
| CSS/HTML page motion | **modern-web-guidance** |
| Unlabeled generated clip | **imagine** |

## Libraries (name, do not vendor)

Install only the one the task needs, when the user named a build.

| Library | License | Fit |
|---------|---------|-----|
| audioMotion-analyzer | AGPL-3.0 | Spectrum. **Name only.** Do not copy source into a pack. |
| siriwave | MIT | iOS-style sine canvas. No analyser; feed amplitude yourself. |
| wave.js | MIT | Bar / wave canvas from an audio element. |
| butterchurn | MIT | Milkdrop presets on WebGL. Pair with `butterchurn-presets`. |
| peaks.js | LGPL-3.0 | BBC overview + zoom waveform. **Name only.** Do not vendor. |
| waveform-playlist | MIT | Multitrack editor. Skip any 20-skill project dump. |
| react-voice-visualizer | MIT | React mic-recording bars. |
| react-audio-visualize | MIT | React `AudioBuffer` bars / waveform. |

AGPL and LGPL stay out of this pack. Point at npm/GitHub. Do not
flatten those trees under `{AGENT_HOME}/skills`.

## Web Audio shape

1. One `AudioContext`. Resume it from a user gesture.
2. `createMediaElementSource` / `createMediaStreamSource` /
   `createAnalyser` as needed. Do not build a second graph for the
   same element.
3. `AnalyserNode` → `getByteFrequencyData` (spectrum) or
   `getByteTimeDomainData` (waveform). Paint in `requestAnimationFrame`.
4. Disconnect and close the context when the overlay unmounts.

Prefer the project's existing audio element. Do not inject a second
`<audio>` that fights playback.

## Verify

1. Sound still plays. The overlay does not mute or double-decode.
2. Canvas size matches the CSS box (`devicePixelRatio`).
3. Pause / seek / ended stop the rAF loop.
4. Reduced-motion: freeze the last frame or drop to a static bar.

## Do not

- Vendor audioMotion-analyzer, peaks.js, or any of the other trees
- Invent `{HOME}/repos/audio-visualize-toolkit`
- Pack waveform-playlist skill dumps
- Treat a Higgsfield / Monid / scroll-world paid video kit as this skill
  (HUD stays **code-drawn-media**; those kits skip pack)
- Grow **session-tunes** into a visualizer
