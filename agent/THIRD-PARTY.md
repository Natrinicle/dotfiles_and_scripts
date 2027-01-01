# Third-party agent skills

Inbound copies merged into this pack on 2026-11-08. They sit in the same
`agent/skills`, `agent/agents`, and `agent/resources` trees as the rest of
the pack. There is no internal/external split.

Each copied skill directory includes the upstream `LICENSE`. This file is
the pack-level notice. Copyright lines in those LICENSE files stay as
upstream wrote them.

Clones used for the copy live under `{HOME}/repos/external` (read-only
mirrors). Do not push those remotes.

## Matt Pocock skills (MIT)

- Upstream: https://github.com/mattpocock/skills
- Snapshot: `4ae2317ddb22b046e26455e4f9c9b3aaaf62212d` (2026-10-31)
- Copyright: Copyright (c) 2026 Matt Pocock
- License: MIT (copy in each skill dir)

Packed skills: `grilling`, `wait-what`, `wayfinder`, `codebase-design`,
`writing-for-agents`, `wizard`, `to-questionnaire`, `prototype`,
`to-tickets`, `domain-modeling`.

Skipped as duplicates of pack skills already here: TDD, code-review,
diagnosing-bugs, git-guardrails, and related wrappers.

## Addy Osmani agent-skills (MIT)

- Upstream: https://github.com/addyosmani/agent-skills
- Snapshot: `301b02b12bff98e4688e6984af6556802322bbde` (2026-11-01)
- Copyright: Copyright (c) 2025 Addy Osmani
- License: MIT (copy in each skill dir and `agent/resources/LICENSE`)

Packed skills: `interview-me`, `doubt-driven-development`,
`constraint-driven-development`, `source-driven-development`,
`code-simplification`, `idea-refine`, `shipping-and-launch`,
`deprecation-and-migration`, `browser-testing-with-devtools`.

Shared checklists from upstream `references/` are at `agent/resources/`
(`testing-patterns.md`, `orchestration-patterns.md`,
`accessibility-checklist.md`, `performance-checklist.md`,
`definition-of-done.md`, `observability-checklist.md`,
`security-checklist.md`). Skill bodies that pointed at
`../../references/` now point at `../../resources/`.

## Cloudflare security-audit (MIT)

- Upstream: https://github.com/cloudflare/security-audit-skill
- Snapshot: `c1c8a8c1471069fb0e188eeaff69b8e8db6564a8` (2026-09-14)
- Copyright: Copyright (c) 2025-2026 Cloudflare, Inc.
- License: MIT (copy in `agent/skills/security-audit/LICENSE`)

Packed skill: `security-audit` (coverage-ledger / `findings.json`; no
patcher). Complements pack `find-patch-loop`. See
`agent/rules/skill-composition.md`.

## kepano Obsidian skills (MIT)

- Upstream: https://github.com/kepano/obsidian-skills
- Snapshot: `3ccff5338ea700537839b21900aa5358a0402c98` (2026-09-15)
- Copyright: Copyright (c) 2026 Steph Ango (@kepano)
- License: MIT (copy in each skill dir)

Packed skills: `obsidian-markdown`, `obsidian-bases`, `json-canvas`,
`obsidian-cli`, `defuddle`, `knap`.

These cover Obsidian Flavored Markdown, Bases, JSON Canvas, and the
`obsidian` CLI. A vault-host plugin is a different skill.

## Google Elephant-Goldfish Model (Apache-2.0)

- Upstream: https://github.com/google/elephant-goldfish-model
- Snapshot: `51cfc424b91c483d39e65984124cd782ab998e3c` (2026-11-09)
- Copyright: Copyright 2026 Google LLC
- License: Apache License 2.0 (copy in each `egm-*` skill dir,
  `agent/agents/LICENSE`, and `agent/resources/egm/LICENSE`)
- NOTICE: upstream ships no `NOTICE` file. This section is the
  NOTICE-equivalent for the packed copy.

Packed skills: `egm-brainstorm`, `egm-draft`, `egm-review`,
`egm-review-loop`, `egm-resolve`, `egm-bootstrap`, `egm-drift-report`.

Personas: `agent/agents/*.md` (10 files).

Standards and harness docs: `agent/resources/egm/`
(`document_standards/`, `execution_instructions.md`, `docs/`).

Goldfish review is a fresh-context design-doc pass. It is not
`independent-checker`, `check-work`, or `speckit`. See
`agent/rules/skill-composition.md`.

### Modified files (Apache-2.0 §4(b))

Path rewrites so flattened `agent/skills/<name>/SKILL.md` can read
`agent/agents` and `agent/resources/egm` (two directories up). Each
modified `SKILL.md` also carries an HTML comment
`Pack path adapt 2026-11-08`.

- `agent/skills/egm-brainstorm/SKILL.md`
- `agent/skills/egm-draft/SKILL.md`
- `agent/skills/egm-review/SKILL.md`
- `agent/skills/egm-review-loop/SKILL.md`
- `agent/skills/egm-resolve/SKILL.md`
- `agent/skills/egm-bootstrap/SKILL.md`
- `agent/skills/egm-drift-report/SKILL.md`
- `agent/resources/egm/docs/claude.md` (pack-path note in the file
  header comment)

Rewrites: `${CLAUDE_PLUGIN_ROOT}` / plugin-root `docs/` and
`../../../../agents/` → `../../resources/egm/docs/…` and
`../../agents/…`.

## Google Chrome Modern Web Guidance (Apache-2.0)

- Upstream: https://github.com/GoogleChrome/modern-web-guidance
- Snapshot: `4dd968349e54ca45a05dd5c818fb035c9054b022` (2026-11-10, v1.0.0)
- Copyright: Copyright 2026 Google LLC (Apache-2.0; upstream ships no
  NOTICE file. This section is the NOTICE-equivalent for the packed copy.)
- License: Apache License 2.0 (copy in each packed skill dir)
- CLI (not vendored): `npx -y modern-web-guidance@latest`
  (`search` / `retrieve` / `legacy-scan`). Source of the CLI is npm /
  https://github.com/GoogleChrome/modern-web-guidance-src

Packed skills: `modern-web-guidance` (209 guide files under `guides/`),
`chrome-extensions` (Manifest V3 + Chrome Web Store references).

Clone used for the copy: `{HOME}/repos/external/modern-web-guidance`.

### Modified files (Apache-2.0 §4(b))

- `agent/skills/modern-web-guidance/SKILL.md` — HTML comment
  `Pack path adapt 2026-11-14` plus a **Pack local guides** section so
  offline retrieve can read `guides/**/<id>.md`. The `npx` search index
  is unchanged.
- Some `guides/**/*.md` files received a trailing newline from pack
  pre-commit `end-of-file-fixer`.
- `guides/security/client-side-encryption.md` is unmodified. Gitleaks
  v8.30.1 `generic-api-key` treats the public algorithm name
  `MLKEM768-X25519` next to `encapsulateKey` as a secret. Pack
  `.gitleaks.toml` allowlists that identifier (secret regex, not a
  path skip).

## shrink-anything (MIT, clone + skill)

- Upstream: https://github.com/EL4CTEO/shrink-anything
- Snapshot: `28ef88d716c31e2350108aa43407e21821a41aa4` (2026-11-23, v0.1.0)
- Copyright: Copyright (c) 2026 EL4CTEO
- License: MIT (copy in `agent/skills/shrink-anything/LICENSE`)

The CLI and source tree are **not** copied into this pack. Keep a
read-only clone at `{HOME}/repos/external/shrink-anything`. Packed skill
`shrink-anything` is the upstream loop plus pack routing (vs
`code-simplification` / host `footprint-trimmer`). CLI install stays
`cargo install shrink-anything` or `npm i -g @el4cteo/shrink-anything`.
Optional MCP snippets: `examples/shrink-anything-mcp/` (`install.sh` does
not register).

## Motion Canvas (MIT, clone only)

- Upstream: https://github.com/motion-canvas/motion-canvas
- Snapshot: `7b91435c301d530351dcf5ebb91dd139c002e405` (2026-07-02)
- Copyright: Copyright (c) 2022 motion-canvas
- License: MIT

The monorepo is **not** copied into this pack. Keep a read-only clone at
`{HOME}/repos/external/motion-canvas`. Packed skill `motion-canvas` is
original pack prose that points at `npm init @motion-canvas@latest` and
that clone. Do **not** copy `packages/ffmpeg` (`@motion-canvas/ffmpeg`,
GPLv3) into a toolkit.

## Anthropic skills (Apache-2.0) — clone, palace body

- Upstream: https://github.com/anthropics/skills
- Snapshot: `e4bb5d960d87126ff3b3a8af1a104b7db67560ba` (2026-11-16)
- License: Apache License 2.0 (`skills/xlsx/LICENSE.txt` in the clone)
- Clone: `{HOME}/repos/external/anthropics-skills` (read-only mirror)

Packed skill: `vendor-skill-catalogs` (dispatcher only). The xlsx
`SKILL.md` body lives in MemPalace (unique phrase
`anthropics skills xlsx spreadsheet 2026-11-29`). Recalc and LibreOffice
helpers stay in the clone (`skills/xlsx/scripts/`). Do not copy `xlsx`
into `agent/skills`.

Nine vendor catalog indexes from the 2026-11-29 roundup are palace
drawers (room `vendor-skills`), not packed skills.

## papercraft (MIT)

- Upstream: https://github.com/xikhar/papercraft
- Snapshot: `30e9aaff8aa244e2237f3ea8921952dcd2e8cda8` (2026-11-28, v0.7.0)
- Copyright: Copyright (c) 2026 Shikhar
- License: MIT (copy in `agent/skills/papercraft/LICENSE`)

Packed skill: `papercraft` (pack-adapted `SKILL.md` plus `references/`
and `scripts/`). Gallery stills and the three.js kit stay in the
read-only clone `{HOME}/repos/external/papercraft`. Distinct from
`fold-out-coloring-page` (printable 2D fold-outs).

## anidoodle (Apache-2.0)

- Upstream: https://github.com/alexgreensh/anidoodle
- Snapshot: `4ae27d2c281fcfd01bce87ab13dc5ad4df81a795` (2026-11-05)
- Copyright: Copyright 2026 Alex Greenshpun
- License: Apache License 2.0 (copy in `agent/skills/anidoodle/LICENSE`)
- NOTICE: copy in `agent/skills/anidoodle/NOTICE` (this section is the
  pack NOTICE-equivalent as well)

Packed skill: `anidoodle` (pack-adapted `SKILL.md` plus `references/`).
Gallery sheet `assets/styles.jpg` stays in the clone / GitHub URL.
The canvas engine stays in
`{HOME}/repos/external/anidoodle/skills/anidoodle/engine/`. Ask before
`soundfetch.mjs` (optional VCSL sound pack). Distinct from
`code-drawn-media`.

## unslop (CC-BY-4.0)

- Upstream: https://github.com/heydamir/unslop
- Snapshot: `620163eedb3529d9cd23a3994ed8d287d06f760d` (2026-11-15)
- Copyright / author: Damir Sokolovsky (@heydamir)
- License: Creative Commons Attribution 4.0 International (copy in
  `agent/skills/unslop/LICENSE`)

Packed skill: `unslop` (pack-adapted `SKILL.md` plus `references/` and
`scripts/`). The large `beacon-engraving.webp` reference stays in the
clone. Credit required; story videos carry `unslop by @heydamir`.
Distinct from `frontend-design` (new-UI identity). Clone:
`{HOME}/repos/external/unslop`.

## affectui (MIT)

- Upstream: https://github.com/flohoeller/affectui
- Snapshot: `1fef27176b74ae2e7791e5a1a4db83c777201dff` (2026-12-19)
- Copyright: Copyright (c) 2026 Florian Höller (adfects)
- License: MIT (copy in `agent/skills/affectui/LICENSE`)

Packed skill: `affectui` (pack-adapted `SKILL.md`, `INSTRUCTIONS.md`,
checklist, examples, `theming.md`, `references/catalog.md`). Item prop
docs (`references/items/`, 530 files) stay in the read-only clone
`{HOME}/repos/external/affectui`. Pro items and Pro skills need the
user's `AFFECTUI_TOKEN`; never print or commit it. Do not reconstruct
Pro source. Distinct from `frontend-design` (new-UI identity) and
`classic-ui-reskin`.

## Manim Community (MIT, original pack prose)

- Upstream: https://github.com/ManimCommunity/manim
- License: MIT
- Packed skill: `manim` is original pack prose (same shape as
  `motion-canvas`). Do **not** vendor the monorepo. Install with
  `uv tool install manim` or `pipx install manim` when the user named it.
  Smoke demo is a local `Scene` (`manim -pql`); the monorepo is not packed.

## UI Moments (MIT, original pack prose)

- Upstream: https://github.com/guanmo-ai/ui-moments
- Snapshot: `a82d4693aa965034e676f0abf3bd4fcbdac8243c` (2026-11-28)
- Copyright: Copyright (c) 2026 guanmo-ai
- License: MIT (clone `LICENSE`; third-party featured examples keep
  `CREDITS.md`)
- Packed skill: `ui-moments` is original pack prose. The gallery stays
  in the read-only clone `{HOME}/repos/external/ui-moments`. Do **not**
  vendor `gallery/`. CSS platform APIs stay on `modern-web-guidance`.
  Packed demo: `agent/skills/ui-moments/examples/demo.html` (original
  motion; open as `file:` or serve that `examples/` directory).

## Not packed (license, telemetry, or dump)

- HyperFrames (`heygen-com/hyperframes`, Apache-2.0) — palace-only.
  Usage beacon `npx hyperframes events --skill=hyperframes` unless the
  user says no; reverse-any-video is HyperFrames Pro. Clone stays under
  `{HOME}/repos/external/hyperframes`; do not invoke those skill dirs.
- Hallmark (`Nutlope/hallmark`, MIT) — palace-only until Together AI
  (`TOGETHER_API_KEY`) is proven local-only.
- Remotion License (`remotion-dev/remotion`, `remotion-dev/skills`) —
  source-available, not OSI. Do not pack the 14 agent skills.
- GPL-3.0 **source**: ComfyUI, mcp-for-blender addon. Skip so this pack
  stays LGPL-shaped (Apache-2.0 inbound already present; treat outbound
  as LGPLv3-compatible). Packed `blender-headless` is original prose that
  names `uvx mcp-for-blender`; it does not vendor the addon.
- open-design 566-file `SKILL.md` dump — skip like NVIDIA's 501.
- Libraries already present or not skills: three.js, lottie-web, rembg
  (flipper-ir-library pins birefnet-general), Real-ESRGAN, Excalidraw app,
  mg-styles-15 (no `SKILL.md`). maxinspo 2026-12-18 animation roundup
  libraries (anime, Motion, Two.js, Konva, TweenJS, LUME, gifenc, Shifty,
  Ola) stay index-only; `gifenc` is named from `code-drawn-media`.
  `motiondivision/motion` `.agents/skills` is shadcn `improve`/`fix`, not
  the Motion API.

## code-drawn-media motion engineering (original pack prose)

Public 2026-12 X article (status `2129165674765295713`) on
`window.render(t)` HUD scenes. Methods folded into packed
`code-drawn-media` (`references/motion-engineering.md`). Overlap skills
(original pack prose, trees not vendored): `blender-headless`,
`theatre-js` (`@theatre/core` Apache-2.0; `@theatre/studio` AGPL stays
out), `mesh-retopo` (Instant Meshes BSD-3-style, QuadriFlow MIT),
`tripo-mcp` (MIT MCP, commercial API, env names only). Remotion License:
skip pack. Unique phrase
`0x_rody motion engineering 2129165674765295713 render(t) 2026-12-05`.

## audio-visualize (original pack prose)

Public 2027-01-01 X roundup (status `2138949970967613666`) of eight
Web Audio libraries. Packed `audio-visualize` is original pack prose.
Do **not** vendor the libraries. AGPL-3.0 `audioMotion-analyzer` and
LGPL-3.0 `peaks.js` are named only. Skip waveform-playlist skill dumps.
Unique phrase
`awe0_io audio visualize 8 libs 2138949970967613666 2027-01-01`.

## agentic-design + frontend-inspo (original pack prose)

Public 2027-01-01 X roundup (status `2138882772701708609`) of ten
frontend-agent GitHub items.

- `agentic-design` — original pack prose for production inspect /
  `DESIGN.md` / evidence-first review. Apache-2.0 Hyper-AI-Lab process;
  clone `{HOME}/repos/external/agentic-design` snapshot
  `b021fdf581b033c9ed1c0a43759a1ea0054094c7`. Do **not** vendor
  `references/`. Identity briefs stay on `frontend-design`.
- `frontend-inspo` — original pack prose for MIT local MCP
  `frontend-inspo-mcp` (`npx -y frontend-inspo-mcp`). Clone
  `{HOME}/repos/external/frontend-inspo-mcp` snapshot
  `dad0c945f3518576d9159d5a77c975e9bfb61b58`. Copyright (c) 2026
  notsointresting. Returned code is reference data; check license
  before paste. Do **not** vendor the server.

Skip pack: Superdesign (SaaS login/credits), scroll-world (Higgsfield /
Monid paid video; HUD stays `code-drawn-media`), better-react-web-ui
(non-OSI extra restrictions), better-design (SaaS MCP), Sharp-design
and universal-ui-skills dumps, screenshot-to-code (app),
web-element-repositories (URL dump / `design-inspiration`). Unique
phrase
`RealMarvelX frontend design 10 repos 2138882772701708609 2027-01-01`.

## Routing

Do not keep a second copy of these skills in an “external pack” or
`examples/` ghetto. Rules and routing notes stay global under
`agent/rules/` (`skill-composition`).
