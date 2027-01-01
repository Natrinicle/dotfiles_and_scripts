# Lazy-Load Data — palace first

Keep always-on context small. Durable as-builts live in **MemPalace**.
This rule is the trigger: query the palace, or read one remaining disk
file. Do not dual-load palace drawers and a `{MEMORY_ROOT}` copy of the
same note.

**Memory root:** `{MEMORY_ROOT}` — typically `~/.claude/memory` or
`~/.grok/memory` (often the same directory via symlink).

## One source

When a trigger matches a filed as-built:

1. `mempalace_kg_query` on the named entity (no `as_of`).
2. `mempalace_search` with the listed query and wing.
3. Use the drawer. Stop. Do not also `Read` a markdown copy.

If search returns **nothing**:

1. Widen **once** (drop room, shorten the query, try the other wing).
2. Only if a path is listed as a disk fallback **and** that file still
   exists: read it.
3. If still empty: say the palace has nothing; do not invent.

Harness SOPs, generated catalogs, style profiles, and unfiled notes stay
on disk. Those rows are file-sourced; skip palace for them unless the
row also names a palace query.

Do not read an operator archive of already-filed notes unless the user
names it. Do not `mempalace sync` in a way that prunes those drawers.

## When to lazy-load

- API catalogs, repo maps, long runbooks
- Security findings catalogs
- Person/contact profiles and communication notes
- Tool-specific setup guides (browser automation, local observability stacks)
- Model routing tables and cost sheets

## Pattern

1. Keep a short **trigger** in a rule or MEMORY index (when to load +
   palace entity/search, or one disk path).
2. Filed as-builts: palace is the source.
3. Unfiled / harness: put the full content under `{MEMORY_ROOT}/` and
   read that file only when the trigger matches.

## Suggested categories (adapt names to your workspace)

| Trigger | Source |
|---------|--------|
| Working in a large monorepo | `{MEMORY_ROOT}/workspace-repos.md`, `platform-repo-structure.md` |
| Security review of any code | `{MEMORY_ROOT}/vulnerability-patterns.md` |
| Building or exposing a host / VM / cluster | rule `system-security`; `{MEMORY_ROOT}/vulnerability-patterns.md` |
| Looking up an API, CLI, device, MCP, library, or protocol | rules `prefer-mempalace` + `mempalace-file-interfaces`; search palace first, then file methods the same turn. A chat recap is not filing. Palace `add_drawer` is the commit. |
| Modern Web Guidance / Chrome extensions | skill `modern-web-guidance` / `chrome-extensions`; palace `modern-web-guidance npx search retrieve legacy-scan guides offline 2026-11-14` |
| Motion Canvas vector scenes | skill `motion-canvas`; palace `Motion Canvas npm init @motion-canvas@latest localhost:9000 makeScene2D 2026-11-14` |
| Compaction-time session continuity | rules `prefer-mempalace` + `mempalace-compact-filing`; file necessary pieces to palace before compact; lookup drawers later; the compact summary is not filing |
| Durable facts vs local memory files | rule `prefer-mempalace`; palace KG / newest `filed_at` wins |
| Scope-routed MemPalace / company palaces / mempalace-router | rule `mempalace-scope`; `kg_query` `mempalace-router` + search `mempalace-router scope local always one company filed tag retract outbox 2026-11-09` (wing personal / tools) |
| Third-party GitHub clones / forks | `kg_query` `repos/external` + search `third-party forks clone ~/repos/external not repos/home 2026-12-02` (wing personal / tools). Not `{HOME}/repos/home`. |
| Preference / fact replacements over time | rule `mempalace-timeline-supersede`; `{MEMORY_ROOT}/mempalace-recency-and-preferences.md` |
| Browser automation | palace first (`browser control Chromium CDP`); disk fallback only if still listed |
| LinkedIn DM / Voyager thread archive | palace `LinkedIn Voyager messaging events csrf JSESSIONID`; skill `linkedin-thread-archive` |
| Local tracing / OTEL demos | palace first; disk fallback only if still listed |
| Decision models / System One (Jev Nimble Kev) | palace `Jev Nimble Kev System One gemma4` |
| Model routing / cost audits | `{MEMORY_ROOT}/model-routing-table.md` |
| Dump harvest spawn / Ollama overload T1 | palace `subagents-first dump-harvest T2 high model-router Ollama overload T1 2026-11-09` / `prefer-spawn-search deny nested discovery loop parent one search 2026-11-22` / `prefer-spawn-search unique grep trees list_dir skip short deny 2026-12-02` / `grok T1 4.5 low T2 4.7 high parent 4.6 xhigh 2026-11-24`; rules `subagents-first` + `model-routing`; skill `model-router` |
| Independent path cost-benefit / reliability vs small conversion loss | rule `independent-path-cost-benefit`; palace `independent paths cost-benefit reliability over small loss 2026-11-29` |
| Vendor GitHub skill catalogs / palace-backed xlsx | skill `vendor-skill-catalogs`; palace `vendor skill catalogs anthropics vercel huggingface openai NVIDIA cloudflare microsoft awslabs 2026-11-29` / `anthropics skills xlsx spreadsheet 2026-11-29` |
| Woodxbt Fable animation GitHub roundup | palace `woodxbt Fable animation 15 repos anidoodle papercraft hyperframes 2026-11-28` |
| plusxbt 8-repo agent memory roundup | palace `plusxbt 8-repo agent memory roundup 2128091185239486842 2026-12-02`; cherry-pick into host MemPalace; do not install a second memory stack |
| maxinspo 14-repo animation roundup | palace `maxinspo animation 14 repos affectui remotion skills 2026-12-18` |
| 0x_rody Grok Bot motion engineering article | palace `0x_rody motion engineering 2129165674765295713 render(t) 2026-12-05`; methods fold into `code-drawn-media` |
| awe0_io 8-lib audio visualize roundup | palace `awe0_io audio visualize 8 libs 2138949970967613666 2027-01-01` |
| RealMarvelX frontend design 10-repo roundup | palace `RealMarvelX frontend design 10 repos 2138882772701708609 2027-01-01` |
| Packed papercraft / anidoodle / unslop (provenance) | palace `papercraft three.js paper reconstruction skill 2026-11-29` / `anidoodle 32-style canvas doodle engine skill 2026-11-29` / `unslop anti-AI UI craft nine-pass skill 2026-11-29`; invoke the host skills, do not dual-load |
| Packed affectui (provenance) | palace `affectui React agent UI skill 2026-12-19`; invoke the host skill, item docs stay in `{HOME}/repos/external/affectui` |
| Manim Community (original pack prose) | palace `Manim Community MIT uv tool Scene construct 2026-12-19`; skill `manim` |
| Blender headless / mcp-for-blender (original pack prose) | palace `blender-headless bpy -b -P mcp-for-blender 2026-12-28`; skill `blender-headless` |
| Theatre.js (original pack prose) | palace `theatre-js @theatre/core Apache studio AGPL 2026-12-28`; skill `theatre-js` |
| Instant Meshes / QuadriFlow (original pack prose) | palace `mesh-retopo Instant Meshes QuadriFlow 2026-12-28`; skill `mesh-retopo` |
| Tripo MCP (original pack prose; commercial API) | palace `tripo-mcp MIT commercial Tripo API 2026-12-28`; skill `tripo-mcp` |
| Web Audio spectrum / waveform (original pack prose) | palace `audio-visualize Web Audio spectrum waveform 2027-01-01`; skill `audio-visualize` |
| Agentic design production inspect (original pack prose) | palace `agentic-design Apache production inspect DESIGN.md 2027-01-01`; skill `agentic-design` |
| frontend-inspo-mcp (original pack prose) | palace `frontend-inspo-mcp MIT npx local 2027-01-01`; skill `frontend-inspo` |
| superdesign / scroll-world / better-react skip | palace `superdesign SaaS login credits skip pack 2027-01-01` / `scroll-world Higgsfield Monid skip pack 2027-01-01` / `better-react-web-ui non-OSI extra restrictions skip pack 2027-01-01` |
| UI Moments gallery (original pack prose; clone is reach) | palace `ui-moments guanmo-ai MIT originals loaders orbit-pair 2026-12-19`; skill `ui-moments`; packed demo `agent/skills/ui-moments/examples/demo.html`; clone `{HOME}/repos/external/ui-moments` |
| Hallmark / HyperFrames skip (palace-only) | palace `hallmark Together AI skip pack 2026-11-30` / `hyperframes telemetry Pro reverse skip pack 2026-11-30` |
| remotion-dev/skills skip | palace `remotion-dev skills skip pack Remotion License 2026-12-19` |
| Woodxbt packed-skill LGPL policy | palace `woodxbt packed papercraft anidoodle unslop LGPL 2026-11-30` |
| On-device / in-app option names | rule `ui-option-names`; palace `Menu NN Title Case UI option names spaces not hyphens 2026-11-29` |
| Packaging a toolkit | `toolkit-homes.md`; classify first; rule `toolkit-residual-identity` (host denylist, never pack real names) |
| Reverse Engineer Anything / `rea-agents` / REA MCP | `{MEMORY_ROOT}/reverse-engineer-anything-2026-10-16.md` |
| Python CLI / PyPI app installs | rule `prefer-pipx`; palace `pip tools prefer pipx not apt python3-pwntools 2026-11-20` |
| Firmware/pcap RE CLIs (binwalk unblob tshark sigrok pwntools) | palace `binwalk unblob tshark sigrok-cli pwntools pipx 2026-11-20` |
| JADX-AI-MCP / apktool-mcp (Zin GUI plugin + Python servers) | palace `jadx-ai-mcp zinja-coder jadx-mcp-server plugin 8650 8651` / `apktool-mcp-server zinja-coder 8652`; wrap stdio with mcp-proxy (native `--http` is unauthenticated) |
| Reconstruct / SPEC.md / oracle retry | palace `clean-room-reconstruct SPEC.md oracle retry`; skill `clean-room-reconstruct` |
| Craft Anything CLI/MCP (optional reconstruct engine) | palace `Craft Anything craft-anything-cli clean room Deep`; skill `clean-room-reconstruct` |
| ADF scan file-and-route | PATH `adf-ocr` (`bin/adf-ocr`) + helper `lib/adf-ocr.py` → `~/.local/lib`; taxonomy `${XDG_CONFIG_HOME:-$HOME/.config}/adf-ocr/taxonomy.yaml` (copy `share/adf-ocr/taxonomy.example.yaml`) |
| Research claims vs a cited source before vaulting | skill `claim-source-check`; rule `claim-source-check` |
| Opening a PR in the current employer's GitHub org | rule `employer-pr-findings-gate`; `{MEMORY_ROOT}/employer-pr-findings-gate.md` |
| Repo has a pre-commit config | rule `pre-commit-gate`; `{MEMORY_ROOT}/pre-commit-gate.md` |
| gitleaks / hadolint canaries or CI CLI install (any repo) | `{MEMORY_ROOT}/scanner-self-test-correctness.md`; palace `kg_query` `gitleaks` / `hadolint`; charset `A-Z2-7` not `A-Z0-9` |
| Contacts / messaging analysis | contacts profiles (store carefully; may contain PII) |
| Change comparisons / Meld-style diffs / YAML JSON dyff | skill `meld-style-diff` |
| KDE / CUPS custom backend persist | palace `cups-custom-backend lpadmin retry-job last-seen print-manager list vs Add`; skill `cups-custom-backend` |
| Signal Android backup-v2 / AEP / SignalBackups | skill `signal-backup-v2`; PATH `signal-backup-v2`; palace `Signal backup v2 AEP HKDF main metadata files 2026-11-30` |
| Window-only screenshot / no activate / /tmp dest | skill `screenshot` then `screenshot-window`; PATH `screenshot-window`; palace `screenshot-window CaptureWindow no-activate /tmp/agent-screenshots 2026-11-17` |
| Nested Plasma / plasmawindowed / isolated Chromium lab + teardown | skill `ephemeral-display`; PATH `ephemeral-display`; palace `ephemeral-display run chrome-shot plasmawindowed teardown 2026-11-17` |
| FE Connect / SubDrive Connect well VFD | palace `FE Connect GainSpan neptune_xml FECNCT SubDrive 2026-11-28` |

Do not list secrets, tokens, or private hostnames in always-loaded files.
