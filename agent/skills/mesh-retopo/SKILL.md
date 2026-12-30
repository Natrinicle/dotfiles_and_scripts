---
name: mesh-retopo
description: >
  Use when retopologizing a triangle mesh with Instant Meshes or QuadriFlow
  (field-aligned quads, batch OBJ/PLY). Triggers: instant meshes, InstantMeshes,
  QuadriFlow, quadriflow, remesh quads, retopo. Skip Blender bpy
  (blender-headless), HUD consume (code-drawn-media), Tripo generate (tripo-mcp).
---

# Mesh retopo

Field-aligned remesh CLIs. Original pack prose. Do not vendor the C++ trees.

## Pick the picture

| Ask | Skill / binary |
|-----|----------------|
| Fast field-aligned quads / tri-quads | Instant Meshes (this skill) |
| Robust quadrangulation, target face count | QuadriFlow (this skill) |
| Author or export the mesh in Blender | **blender-headless** |
| PNG/GLB into a HUD | **code-drawn-media** |

## Instant Meshes

BSD-3-style (`wjakob/instant-meshes`). Batch needs `-o`. Without `-o` it
opens the GUI (Linux GUI wants `zenity`).

```bash
InstantMeshes input.obj -o out.obj -f 4000 --rosy 4 --posy 4 --deterministic
```

| Flag | Meaning |
|------|---------|
| `-o` | Batch write PLY/OBJ |
| `-f` / `-v` / `-s` | Target faces **or** vertices **or** edge length (one only) |
| `--rosy` | 2, 4, or 6 |
| `--posy` | 4 or 6 |
| `-d` | Deterministic (slower) |
| `-D` | Dominant tri/quad, not pure |
| `-b` | Align to open boundaries |
| `-c` | Crease angle (degrees) |

Default with no count: about 1/16 of input vertices.

## QuadriFlow

MIT (`hjwdzh/QuadriFlow`, `LICENSE.txt`). Manifold triangle `input.obj`.

```bash
quadriflow -i input.obj -o out.obj -f 4000
quadriflow -sharp -i input.obj -o out.obj -f 4000
```

`-f` is the desired quad face count. Optional `-mcf` (min-cost flow),
`-sat` (needs `minisat` + GNU `timeout` on PATH).

Eigen Sparse Cholesky in the default build is LGPL. For a more permissive
MPL2 LU path:

```bash
cmake .. -DCMAKE_BUILD_TYPE=release -DBUILD_FREE_LICENSE=ON
```

Clone under `${HOME}/repos/external/` only when the user named a build.
Do not copy those trees into this pack.

## Verify

1. Input is a mesh (QuadriFlow: manifold triangles).
2. Output face count is in the ballpark of `-f`.
3. Open the OBJ. Check holes, non-manifold edges, flipped normals.
4. Hand the mesh to **blender-headless** or **code-drawn-media**; do not
   grow this skill into a renderer.

## Do not

- Vendor Instant Meshes or QuadriFlow into a toolkit
- Invent `{HOME}/repos/instant-meshes-toolkit`
- Enable QuadriFlow Gurobi (`BUILD_GUROBI`) except as a named benchmark
