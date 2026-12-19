# Agent Skills Toolkit

Sanitized package of agent skills and rules (Grok/Claude compatible).
Counts and layout match the root `README.md` and `toolkit.yaml`.

## Contents

- **Rules** (52) including `code-quality`, `security`, `subagents-first`,
  `prefer-subagents-before-compaction`,
  `public-api-auth`, `ask-before-remote-actions`,
  `prefer-helper-scripts`, `prefer-updates-before-workarounds`,
  `prefer-pipx`, `recap-touched-hardware`,
  `independent-path-cost-benefit`, `ui-option-names`,
  `toolkit-residual-identity`,
  `expected-value`, `agent-graphs`, `cups-custom-backend`, `mempalace-compact-filing`,
  `claim-source-check`, `keepassxc-credentials`, `skill-composition` (merged-skill routing).
- **Skills** (157) covering packaging, scanners, PII detection, MemPalace,
  Flipper IR, compiled-app unpack, forensic cores plus thin server companions,
  expected-value spend gate, agent graphs (`agent-graphs` / `loop-until-green`),
  clean-room reconstruct (`clean-room-reconstruct`),
  leftover account sessions (`leftover-account-sessions`),
  court-filing templates (`formbook`),
  Signal Android backup-v2 (`signal-backup-v2`),
  Kubernetes control-plane WAN gate (`k8s-control-plane-vpn`),
  CUPS custom-backend persist, claim-source-check,
  merged public skills (`grilling`, `security-audit`, `egm-*`,
  `obsidian-*`, `modern-web-guidance`, `chrome-extensions`, `motion-canvas`,
  `code-drawn-media`, `design-inspiration`, `shrink-anything`,
  `vendor-skill-catalogs`, `papercraft`, `anidoodle`, `unslop`,
  `affectui`, `manim`, `ui-moments`,
  `travel-aware-event-reminders`,
  and others — see `THIRD-PARTY.md`),
  and workflow helpers.
- **Agents** (10) — EGM Goldfish personas in `agent/agents/` →
  `{AGENT_HOME}/agents/`.
- **Resources** — shared checklists and EGM document standards in
  `agent/resources/` → `{AGENT_HOME}/resources/`.
- **Third-party notices** — `THIRD-PARTY.md` (MIT inbound including
  papercraft + affectui; Apache-2.0 EGM + Chrome Modern Web Guidance + anidoodle
  with NOTICE; CC-BY-4.0 unslop with author credit; Motion Canvas MIT
  clone only, ffmpeg exporter stays out; Manim original pack prose;
  UI Moments original pack prose, MIT clone not vendored, packed demo
  `skills/ui-moments/examples/demo.html`;
  shrink-anything MIT clone +
  skill, CLI not packed; Anthropic skills clone Apache-2.0, xlsx body
  in MemPalace, scripts stay in the clone). GPL-3.0 and Remotion License
  inbound (`remotion-dev/remotion`, `remotion-dev/skills`) are skipped.
- **Hooks** — `agent/hooks/` copies into `{AGENT_HOME}/hooks/`. Register in
  host `settings.json` (see `hooks/README.md`). Includes
  `control-plane-exposure.py` and `prefer-spawn-search.py`, plus two
  SessionStart helpers: `sync-from-claude.sh` (keeps `~/.grok` linked to
  `~/.claude`) and `inject-global-memory.sh` (Claude Code only: prints the
  global `MEMORY.md` index).
- **Writing style** — `nate-writing-style` ships `{user}` placeholder voice
  notes and a multi-party isolation rule. Replace the reference file with your
  own. Directory name is kept for install-path stability.
- **Screenshot style tracker** — careful attribution required.

`court-case-monitor`, product bootcamps, and host-only k8s/ops skills
(CNI, PVC, Helm, …) stay out of this pack. Generic
`k8s-control-plane-vpn` is packed. See `examples/EXCLUDED.md`.

## Demos

- **ui-moments** — `skills/ui-moments/examples/demo.html` (original grain; `file:` or loopback HTTP from that directory).
- **affectui** — `skills/affectui/example-ai-chat.md`, `example-agent-run.md`, `example-approvals.md`; live Free catalog at affectui.com.
- **manim** — local `Scene` smoke in the skill (`manim -pql`); monorepo not vendored.
- **system-flow-viz** — `skills/system-flow-viz/docs/compose-stack.gif`.

## Install

Use the repo-root installer:

```bash
./install.sh --agent
```

That copies rules, skills, hooks, agents, and resources into `~/.claude`,
then links Grok. Existing live files are skipped unless `--force`. Adapt
placeholders (`{user}`, `{company}`) in personal skills if reusing for
someone else.

## Placeholders

- `{user}` — replace with your name/handle
- `{company}` — replace with organization names
- `{MEMORY_ROOT}` / `{AGENT_HOME}` — agent config and memory roots
- `${HOME}` — home directory

## Vendor-specific bits

Skills that call `gh`, Slack, Jira, etc. keep CLI names. Org/channel IDs are
abstracted where possible. See root README **Vendor-specific bits**.

## Residual scan

`python3 agent/skills/package-toolkit/scripts/residual-identity-scan.py`
must PASS before commit. Style reference files in this pack are placeholders.
Re-scan if redistributing.
