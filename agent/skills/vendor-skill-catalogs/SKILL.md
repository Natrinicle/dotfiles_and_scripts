---
name: vendor-skill-catalogs
description: Use when looking up vendor GitHub agent-skill catalogs (Anthropic, Vercel, Hugging Face, OpenAI, NVIDIA, Cloudflare, Microsoft, AWS CAO), loading a palace-backed catalog skill, or creating/editing .xlsx/.xlsm/.csv via Anthropic xlsx and recalc.py.
---

# Vendor skill catalogs

Dispatcher only. Catalog indexes and runnable skill bodies live in MemPalace. Scripts stay on disk at the clone.

**REQUIRED:** `mempalace_kg_query` the entity, then `mempalace_search` the unique phrase (wing `personal`, room `vendor-skills`). Follow the drawer verbatim.

## Load

1. Map the task to a catalog row.
2. `mempalace_kg_query` the entity (no `as_of`).
3. `mempalace_search` the unique phrase. Use the drawer. Stop.
4. Run scripts from KG `reach` (cwd that directory; `python scripts/…` is relative to it).
5. Empty search: widen once (drop room). xlsx disk fallback only: `${HOME}/repos/external/anthropics-skills/skills/xlsx/SKILL.md`.

## Catalogs

| Task | Entity | Unique phrase |
|------|--------|---------------|
| Any vendor catalog / roundup | vendor-agent-skill-catalogs | `vendor skill catalogs anthropics vercel huggingface openai NVIDIA cloudflare microsoft awslabs 2026-11-29` |
| Spreadsheet `.xlsx` `.xlsm` `.csv` `.tsv` | anthropics/xlsx | `anthropics skills xlsx spreadsheet 2026-11-29` |
| Anthropic document skills list | anthropics/skills | `anthropics skills catalog index 19 skills xlsx 2026-11-29` |
| Anthropic Cowork plugins | anthropics/knowledge-work-plugins | `anthropics knowledge-work-plugins Cowork catalog index 2026-11-29` |
| Vercel React / deploy skills | vercel-labs/agent-skills | `vercel-labs agent-skills catalog index react-best-practices 2026-11-29` |
| Hugging Face / SageMaker / Gradio | huggingface/skills | `huggingface skills catalog index SageMaker Gradio TRL 2026-11-29` |
| OpenAI Codex plugins | openai/plugins | `openai plugins catalog index 62 Codex 2026-11-29` |
| NVIDIA CUDA product skills | NVIDIA/skills | `NVIDIA skills catalog index 501 product cuda-python 2026-11-29` |
| Cloudflare Workers / Wrangler | cloudflare/skills | `cloudflare skills catalog index 24 Workers Wrangler 2026-11-29` |
| Microsoft Azure / Foundry / AKS | microsoft/skills | `microsoft skills catalog index Azure Foundry AKS 2026-11-29` |
| AWS tmux multi-CLI orchestrator | awslabs/cli-agent-orchestrator | `awslabs cli-agent-orchestrator cao catalog index 2026-11-29` |

Grok already bundles docx, pdf, pptx. xlsx is the host gap: full palace drawer plus clone scripts.

## Inbound animation / craft skills (woodxbt roundup, packed 2026-11-29)

Packed unique skills are invoked host skills. Palace drawers are provenance. Do not dual-load.

| Task | Invoke | Palace unique phrase | Clone / scripts |
|------|--------|----------------------|-----------------|
| Papercraft 3D paper reconstruction (not printable 2D fold-out) | `papercraft` | `papercraft three.js paper reconstruction skill 2026-11-29` | `${HOME}/repos/external/papercraft` MIT |
| 32-style canvas doodle video | `anidoodle` | `anidoodle 32-style canvas doodle engine skill 2026-11-29` | `${HOME}/repos/external/anidoodle` Apache-2.0 |
| Nine-pass anti-slop on an existing UI | `unslop` | `unslop anti-AI UI craft nine-pass skill 2026-11-29` | `${HOME}/repos/external/unslop` CC-BY-4.0 |

Palace-only (do not invoke as host skills):

| Task | Palace unique phrase |
|------|----------------------|
| HyperFrames HTML-to-video (telemetry + Pro reverse) | `hyperframes telemetry Pro reverse skip pack 2026-11-30` |
| Hallmark anti-slop until Together AI is local-only | `hallmark Together AI skip pack 2026-11-30` |
| Packed-skill LGPL policy | `woodxbt packed papercraft anidoodle unslop LGPL 2026-11-30` |

The 15-repo dump index stays `woodxbt-fable-roundup`.

Daily overlap hosts stay on disk: `fold-out-coloring-page`, `code-drawn-media`, `motion-canvas`, `manim`, `ui-moments`, `frontend-design`, `affectui`. There is no `artifacts/` directory on this host; inbound dumps stay behind this dispatcher. HyperFrames clone `.agents` / `.claude` trees are in grok `[skills] ignore`.

## Inbound animation repos (maxinspo roundup, packed 2026-12-19)

Index unique phrase: `maxinspo animation 14 repos affectui remotion skills 2026-12-18`

| Task | Invoke | Palace unique phrase | Clone / notes |
|------|--------|----------------------|---------------|
| Agent/chat/SaaS React components (shadcn registry) | `affectui` | `affectui React agent UI skill 2026-12-19` | `${HOME}/repos/external/affectui` MIT; item docs stay in clone |
| Python math / diagram video | `manim` | `Manim Community MIT uv tool Scene construct 2026-12-19` | original pack prose; do not vendor the monorepo |
| UI Moments CSS/HTML micro-interactions | `ui-moments` | `ui-moments guanmo-ai MIT originals loaders orbit-pair 2026-12-19` | `${HOME}/repos/external/ui-moments` MIT; gallery stays in clone |

Palace-only / skip pack:

| Task | Why | Palace unique phrase |
|------|-----|----------------------|
| remotion-dev/skills (14 skills) | Remotion License, non-OSI | `remotion-dev skills skip pack Remotion License 2026-12-19` |
| motiondivision/motion `.agents/skills` | shadcn `improve`/`fix`, not Motion API | keep skip |
| lottie-web, anime, two.js, konva, TweenJS, lume, gifenc, shifty, ola | libraries, no SKILL.md | index in maxinspo roundup drawer |

gifenc is named from **code-drawn-media** when the deliverable is a JS-encoded GIF. Web page motion (anime, Motion, Lottie, Konva, Two.js, LUME, Ola, Shifty, TweenJS) stays on **modern-web-guidance**. Motion Canvas stays on **motion-canvas**.

## Inbound motion engineering (0x_rody article, folded 2026-12-28)

Index unique phrase: `0x_rody motion engineering 2129165674765295713 render(t) 2026-12-05`

Post https://x.com/0x_rody/status/2129165674765295713 (article "Motion Engineering with Grok Bot: The Full Setup", 2026-12-05). Not a GitHub dump. Methods fold into packed **code-drawn-media**; palace is provenance.

| Task | Invoke | Notes |
|------|--------|-------|
| HUD / `window.render(t)` HTML scenes | `code-drawn-media` | Seeded random, no CSS transitions, contact sheet before ffmpeg |
| Four-bot file handoff | `code-drawn-media` + `agent-graphs` | `shots.md`, `/scenes`, `/assets`, `/out` |
| TypeScript vector explainer | `motion-canvas` | already packed |
| Python math / diagram video | `manim` | Manim Community; article also lists `3b1b/manim` |

Packed original prose (do not vendor those trees):

| Item | Invoke | Notes |
|------|--------|-------|
| blender -b -P / mcp-for-blender | `blender-headless` | GPL-3.0 addon stays out of the pack |
| theatre-js/theatre | `theatre-js` | `@theatre/core` Apache-2.0; studio AGPL, not vendored |
| wjakob/instant-meshes, hjwdzh/QuadriFlow | `mesh-retopo` | C++ CLIs, not vendored |
| Tripo-Developer/tripo-mcp | `tripo-mcp` | MIT MCP, commercial API; env names only |

Skip pack:

| Item | Why |
|------|-----|
| remotion-dev/remotion | Remotion License (already skipped) |

## Inbound audio visualize (awe0_io roundup, packed 2027-01-01)

Index unique phrase: `awe0_io audio visualize 8 libs 2138949970967613666 2027-01-01`

Post https://x.com/awe0_io/status/2138949970967613666 (2027-01-01). Eight Web Audio libraries. Packed original prose **audio-visualize**; do not vendor the trees. AGPL audioMotion-analyzer and LGPL peaks.js are named only. Skip waveform-playlist skill dumps.

| Task | Invoke | Palace unique phrase | Notes |
|------|--------|----------------------|-------|
| Spectrum / waveform / Milkdrop overlay | `audio-visualize` | `audio-visualize Web Audio spectrum waveform 2027-01-01` | original pack prose |

## Inbound frontend-agent repos (RealMarvelX roundup, packed 2027-01-01)

Index unique phrase: `RealMarvelX frontend design 10 repos 2138882772701708609 2027-01-01`

Post https://x.com/RealMarvelX/status/2138882772701708609 (2027-01-01). Ten GitHub items. Pack unique OSI original prose; palace-index the rest.

| Task | Invoke | Palace unique phrase | Clone / notes |
|------|--------|----------------------|---------------|
| Production inspect / DESIGN.md / rendered review | `agentic-design` | `agentic-design Apache production inspect DESIGN.md 2027-01-01` | `${HOME}/repos/external/agentic-design` Apache-2.0; fold review into one skill; identity stays **frontend-design** |
| Local MCP component/code pull | `frontend-inspo` | `frontend-inspo-mcp MIT npx local 2027-01-01` | `${HOME}/repos/external/frontend-inspo-mcp` MIT; `npx -y frontend-inspo-mcp`; copyright check before paste |

Palace-only / skip pack:

| Task | Why | Palace unique phrase |
|------|-----|----------------------|
| Superdesign | SaaS login / credits at superdesign.dev | `superdesign SaaS login credits skip pack 2027-01-01` |
| scroll-world | Higgsfield / Monid paid video; HUD stays **code-drawn-media** | `scroll-world Higgsfield Monid skip pack 2027-01-01` |
| better-react-web-ui | non-OSI extra restrictions; 264-skill dump | `better-react-web-ui non-OSI extra restrictions skip pack 2027-01-01` |
| better-design | SaaS MCP / free-key cloud | index in roundup |
| Sharp-design | 11-aesthetic dump | index in roundup |
| universal-ui-skills | 52-skill dump / **unslop** overlap | index in roundup |
| screenshot-to-code | app, not a skill | index in roundup |
| web-element-repositories | URL dump / **design-inspiration** overlap | index in roundup |

## xlsx run

```bash
cd "${HOME}/repos/external/anthropics-skills/skills/xlsx"
python scripts/recalc.py output.xlsx
```

Import `openpyxl`, `pandas`, and `markitdown` first. Install only if an import fails.

## File a new catalog skill

Index drawer (name + one-line) per repo. Full `SKILL.md` drawer only for a skill this host will run. Clone scripts under `${HOME}/repos/external/<repo>`. Cherry-pick into `general_pack` like THIRD-PARTY inbound. Palace `add_drawer` is the commit.

## Do not

- Copy catalog dumps into `{AGENT_HOME}/skills` or invent `{HOME}/repos/{skill}-toolkit`
- Mine NVIDIA's 501 `SKILL.md` files or open-design's 566-file dump
- Dual-load a palace body as the live skill when a packed `SKILL.md` exists
- Pack Remotion (non-OSI), `remotion-dev/skills`, GPL-3.0 **source** (ComfyUI, mcp-for-blender addon), HyperFrames Pro reverse, or Hallmark until Together AI is proven local-only. `blender-headless` is original prose that *names* `uvx mcp-for-blender`; it does not vendor the addon.
- Put the nine vendor *catalog dumps*, the woodxbt 15-repo dump, the maxinspo 14-repo dump, the 0x_rody motion-engineering article dump, the awe0_io 8-lib dump, or the RealMarvelX 10-repo dump in the packed-skill table above; those indexes stay `vendor-skill-catalogs` / `woodxbt-fable-roundup` / `maxinspo-animation-roundup` / `0x-rody-motion-engineering` / `awe0-io-audio-visualize` / `RealMarvelX-frontend-design`
- Vendor affectUI `references/items/` (530 files) or reconstruct Pro source
