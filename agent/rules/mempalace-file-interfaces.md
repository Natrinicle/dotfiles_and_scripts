---
paths:
  - "**"
---

# File discovered interfaces in MemPalace

When you learn how an **API, CLI, device, MCP server, library, protocol,
firmware image, app, or similar blob** talks, file it in MemPalace **in the
same turn you recovered it**, before the user-facing answer. Do not wait for
the user to ask to save.

This includes recovered **command sequences** a later session needs to repeat
the talk: AT strings, GATT write/notify UUIDs and payload hex, UART / I2C /
SPI frames, HTTP paths, register maps, MCP tool order, host radio / iface
as-builts used to reach the device.

It also includes **unpack trees**: container layout, compression, offsets,
inflate recipe, extract paths + SHAs, and how to jump to patch or reuse the
recovered API/CLI without rediscovering the blob. File **download URLs** on
the same card: manufacturer page **and** the direct blob URL (CDN, SOAP PATH,
mirror) when the support UI hides it.

Palace `add_drawer` / `kg_add` is the filing step. **Commit** in this rule
means that palace write. It is not a git commit. Local-first still asks
before `git commit`, push, or server mutate.

Scope: pick targets per rule `mempalace-scope`; the router adds `local` itself.

## Same-turn gate

A scan, decompile, datasheet, or live probe that yields a new method is
unfinished until the drawer and KG facts exist. A capability or feasibility
answer that uses those methods still files them, including sequences never
executed yet.

An unpack of firmware, an app, or a similar blob is unfinished until the
**layout + downloads** card exists. Later work should open that card and
jump to patch or use; do not re-walk the blob first.

1. Lookup (below). Skip the write only when the unique methods (and, for
   unpacks, the layout + download URLs) are already current KG plus the
   newest drawer.
2. File (below) and search-verify. 0 drawers for those method names means
   it is not filed.
3. Answer. One line with drawer id or unique phrase.

## Do not skip

A chat recap of recovered AT, GATT, UART, HTTP, MCP sequences, or unpack
trees is not filing. Waiting for the user to say "save this to MemPalace"
is a miss. Capability answers that quote commands still file those
commands first.

Do not treat "I can file this later" as done. File before the user-facing
answer, then answer.

## Lookup (before rediscovery)

On a named interface: `mempalace_kg_query` on the tool/device, then
`mempalace_search`, **before** web search, docs scrape, `--help` harvest,
BLE scan, or decompile. Use the current drawer. Probe the live system when
the palace has no hit or `version` / firmware changed.

After parent compact: `kg_query` then `search` the unique phrase. The
compact summary is not the as-built.

## File

1. `mempalace_add_drawer` with wing and room set (MCP so room is correct on
   first write). Include the template below. Env-var **names** only; no
   tokens, passwords, or cookies.
2. `mempalace_kg_add` lookup keys (object ≤ 128 chars). Locked predicates:
   `interface_kind`, `version` (single-valued), `has_method` (one triple per
   command/endpoint/UUID/unpack step), `reach` (binary, base URL, BLE name,
   CDN / blob URL). New concurrent methods: `kg_add`. Replacing `version`
   or `reach`: `mempalace_kg_supersede`. Do not add a `download` predicate;
   put URLs in `reach` plus the drawer **Downloads** block.
3. Search-verify unique method names. 0 drawers means it is not filed.

| Kind | Typical wing / room |
|------|---------------------|
| Device, BLE, UART, firmware, registers | `personal` / `hardware` (or the project wing) |
| Firmware image / app unpack / blob tree | `personal` / `hardware` or `personal` / `tools` |
| CLI, MCP, HTTP/gRPC API, library | `personal` / `tools` or `technical` / `tooling` |
| Product-owned API | that project's wing |

Skip one-off errors and ordinary stdlib. `add_drawer` is for these
interface cards only. Directory mines use CLI
`mempalace mine DIR --daemon` (recipe:
`{MEMORY_ROOT}/feedback-mempalace-mine-directory.md`). Timeline:
`mempalace-timeline-supersede`. Session continuity that would be lost to
parent compact: rule `mempalace-compact-filing` (the compact summary is
not filing).

```text
# Interface: {name}
kind: api | cli | device | mcp | library | protocol | firmware | app
as_of: YYYY-MM-DD
status: current
version: …

## Reach
binary / base URL / BLE name / UART / host iface / blob path …

## Methods
- NAME — args / UUID / path / register / AT or hex payload / unpack step

## Layout
(firmware / app / unpack trees — omit for a thin API/CLI card)
- container / compression / offsets / stride / inflate recipe
- extract paths + SHAs
- how to jump to patch or reuse the API/CLI without rediscovery

## Downloads
- manufacturer page
- direct blob URL when the support UI hides it
- local cache path (not a substitute for the URL)

## Notes
gotchas; env var names only; executed vs recovered-only

## Source
docs URL, package version, capture date
```

## Export

Palace is the source of truth. When the user asks to export a card: dump
the drawer (`mempalace_get_drawer` / `mempalace search` verbatim) or
`mempalace_artifact_put` (`kind=note`). Do not dual-write `{MEMORY_ROOT}`
unless they named an export path. Export is not a git commit.
