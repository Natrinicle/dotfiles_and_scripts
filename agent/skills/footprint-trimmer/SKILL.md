---
name: "footprint-trimmer"
description: "Shrink RAM, binary size, and dependency weight of a program after it works. Use when the user wants Lunduke-style lean desktop tools, low-MB targets, fewer libraries, faster startup, or a live ISO that still fits. Triggers include reduce memory, 15 MB RAM, footprint, slim the binary, drop dependencies, make it light, optimize after it works."
---

# Footprint Trimmer

Optimize only after the program already runs. Measure first.

## Loop

1. Record baseline — RSS after a realistic action, binary/on-disk size, dependency count, startup time.
2. Name a target if the user did not (example desktop toy — under 25 MB RSS idle; prefer static or distro packages over vendored electron/runtimes).
3. Cut in this order:
   - Unused features and dead assets
   - Heavy runtimes (Electron, JVM, browser shells) when a native toolkit already exists
   - Duplicate libraries and debug leftovers
   - Giant images / uncompressed resources
   - Always-on threads, polling, and eager caches
4. Re-measure. Keep a change only if RSS or size dropped without breaking the Dilbert suite.
5. Stop when the target is met or the next cut would remove a requested feature.

## Report

```
## Footprint
Before: RSS <x>  disk <y>  deps <n>
After:  RSS <x>  disk <y>  deps <n>
Kept cuts:
- ...
Rejected cuts:
- ... (why)
```

## Rules

- Do not rewrite in another language unless the user asked.
- Do not strip safety checks to save bytes.
- Do not vendor random crates/npm packages to "be smaller."
- Prefer the toolkit already in the project (GTK, Qt, Tk, SDL, raw X11, etc.).
- If tests exist, run them after the cut. If they do not, say so.
---
