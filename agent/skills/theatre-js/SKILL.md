---
name: theatre-js
description: >
  Use when animating JS / THREE.js objects with Theatre.js (@theatre/core
  sequences, studio, motion design editor). Triggers: theatre.js, theatre-js,
  @theatre/core, @theatre/studio, getProject sheet.object. Skip HUD
  window.render(t) (code-drawn-media), Motion Canvas scenes (motion-canvas),
  Remotion.
---

# Theatre.js

Motion-design library for the web. Original pack prose. Own-project copy
only. Do not vendor the monorepo.

## Pick the picture

| Ask | Skill |
|-----|--------|
| Timeline / sequence on THREE.js or DOM objects | **this skill** |
| Frame-perfect HUD, `window.render(t)` | **code-drawn-media** |
| TypeScript vector explainer | **motion-canvas** |
| Python math / diagram | **manim** |

HUD videos that must match `t` across Playwright stills stay on
**code-drawn-media**. Theatre.js is for a live page the user scrubs.

## License split

| Package | License | When |
|---------|---------|------|
| `@theatre/core` | Apache-2.0 | Runtime. This is what ships. |
| `@theatre/studio` | AGPL-3.0 | Design-time editor only. Do not vendor into a toolkit. |

```bash
npm i @theatre/core
# studio only in the user project, and only while editing:
npm i -D @theatre/studio
```

## Object + sequence

```js
import {getProject, types} from '@theatre/core'

const project = getProject('Demo')
const sheet = project.sheet('Scene')
const box = sheet.object('Box', {
  position: types.compound({x: 0, y: 0, z: 0}),
})

sheet.sequence.position = t
const {position} = box.value
```

`getProject` may take a saved state object as the second argument. Drive
THREE.js from `onValuesChange` or by reading `.value` after setting
`sequence.position`.

Studio (local, AGPL):

```js
import studio from '@theatre/studio'
studio.initialize()
```

Keep studio out of the production bundle. The published page loads core
only.

## Verify

1. Play the sequence in the page. Check overlap and unreadably small type.
2. Confirm the production bundle has no `@theatre/studio`.
3. If the deliverable is an MP4 of a HUD, stop and use **code-drawn-media**.

## Do not

- Vendor `@theatre/studio` into this pack
- Invent `{HOME}/repos/theatre-js-toolkit`
- Pack Remotion skills for this job
- Replace `window.render(t)` with studio keyframes when the Renderer
  samples frames by `t`
