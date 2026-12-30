---
name: tripo-mcp
description: >
  Use when generating a 3D asset from text via Tripo MCP (uvx tripo-mcp)
  and importing it in Blender. Triggers: tripo-mcp, Tripo 3D, tripo3d,
  text-to-3D MCP. Skip authored bpy (blender-headless), HUD consume
  (code-drawn-media), Instant Meshes / QuadriFlow (mesh-retopo). Commercial API.
---

# Tripo MCP

MIT wrapper around a **commercial** text-to-3D API. Original pack prose.
Do not vendor the MCP. Do not reverse the HTTP API.

## Pick the picture

| Ask | Skill |
|-----|--------|
| Text → mesh via Tripo, then Blender | **this skill** |
| Scripted / headless authored mesh | **blender-headless** |
| Retopo an existing mesh | **mesh-retopo** |
| HUD that plays the mesh as frames | **code-drawn-media** |

Prefer **blender-headless** when the mesh can be authored. Use this skill
when the user named Tripo or text-to-3D.

## Reach

```bash
uvx tripo-mcp
```

Client (same shape as other stdio MCP):

```json
{
  "mcpServers": {
    "tripo-mcp": {
      "command": "uvx",
      "args": ["tripo-mcp"]
    }
  }
}
```

Needs Blender, the Tripo Blender addon, and a billed Tripo account. The
MCP talks to that addon. Env var **names** only (`TRIPO_API_KEY` or
whatever the addon already uses). Never print, log, or commit the value.
KeePassXC fill if a login is required (`keepassxc-credentials`).

Alpha: generation + import into Blender. Confirm the addon server is
running before a generate prompt.

## Verify

1. The MCP process is up. Blender addon connected.
2. The imported mesh exists in the scene. Check scale and materials.
3. If the shot is a HUD, export a PNG sequence or GLB and continue on
   **code-drawn-media**. Do not treat Tripo as `window.render(t)`.

## Do not

- Reconstruct Tripo Pro endpoints or scrape the billed API
- Put a key in argv, chat, or a committed file
- Vendor `tripo-mcp` into a toolkit
- Invent `{HOME}/repos/tripo-mcp-toolkit`
- Pack Remotion for the video step
