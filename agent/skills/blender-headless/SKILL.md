---
name: blender-headless
description: >
  Use when modeling or rendering in Blender from a script (blender -b -P),
  exporting GLB for a HUD, or wiring blender-mcp / mcp-for-blender. Triggers:
  blender headless, bpy, blender-mcp, mcp-for-blender, execute_blender_code.
  Skip one-file three.js HUD (code-drawn-media), Theatre.js timelines
  (theatre-js), Instant Meshes / QuadriFlow (mesh-retopo), Tripo text-to-3D
  (tripo-mcp), Remotion.
---

# Blender headless

Own-project `bpy` scripts, then optional live MCP. Original pack prose.
Do not vendor `mcp-for-blender` (GPL-3.0 addon).

## Pick the picture

| Ask | Skill |
|-----|--------|
| Headless mesh / GLB / PNG sequence | **this skill** |
| Live Blender GUI + LLM tools | **this skill** (MCP branch) |
| HUD `window.render(t)` that *consumes* those frames | **code-drawn-media** |
| Quad / field-aligned retopo | **mesh-retopo** |
| Commercial text-to-3D | **tripo-mcp** |
| Motion-design editor in the page | **theatre-js** |

## Headless first

Need `blender` on PATH. Do not `apt install` unless the user named it.

```bash
blender --version
blender -b -P script.py -- /tmp/out.glb
```

Args after `--` are the script's. Factory scene, write GLB:

```python
import sys
from pathlib import Path
import bpy

argv = sys.argv
argv = argv[argv.index("--") + 1 :] if "--" in argv else []
out = Path(argv[0] if argv else "out.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)
# ... create mesh ...
bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB")
```

PNG sequence for a HUD: write frames, then **code-drawn-media** `render(t)`
draws them as an image sequence. Do not bake HUD labels in Blender.

## Optional MCP

PyPI `mcp-for-blender` (legacy alias `blender-mcp`). GPL-3.0. Reach is
the user's Blender + `uvx`, not this pack.

```bash
uvx mcp-for-blender
```

Client:

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["mcp-for-blender"]
    }
  }
}
```

One MCP server. Blender must be open with the addon enabled (Preferences →
Add-ons → Interface: MCP for Blender). Viewport N-panel → Start MCP Server
if it is not running.

Named tools: `get_scene_info`, `execute_blender_code`. The latter runs
arbitrary `bpy` in the live file. Save first. Do not pipe
`install.sh` from the project site unless the user named that installer.

## Verify

1. `blender -b -P script.py -- out.glb` exits 0.
2. Open the GLB or PNG. Check scale, missing materials, inverted normals.
3. HUD stills still come from `window.render(t)`, not a Blender Play
   animation.

## Do not

- Vendor the addon or PyPI tree into a toolkit
- Invent `{HOME}/repos/blender-mcp-toolkit`
- Use Remotion for this job
- Treat Theatre.js sheets as `bpy`
