---
name: "classic-ui-reskin"
description: "Restyle an existing app from a short brief to a classic or target-desktop look. Use for two-paragraph phone instructions, SimCity-era chrome, GTK/Qt theme matching, Lcos-style desktop consistency, or \"make it look like X on this desktop.\" Triggers include reskin, classic UI, match this desktop, Lunduke City style, two-paragraph UI brief, GTK restyle."
---

# Classic UI Reskin

Turn a short visual brief into a working UI change. Do not rebuild the engine unless the current toolkit cannot meet the brief.

## Input you need

- App path or repo
- Target look in one or two paragraphs (era, colors, widget style, window chrome)
- Desktop it must sit on (GTK theme, window manager, resolution)

If any of those are missing, ask once, then proceed with documented assumptions.

## Method

1. Inventory current windows, menus, dialogs, and custom widgets.
2. Change presentation first — theme, icons, spacing, fonts, window flags, menu layout.
3. Only replace the toolkit when the brief cannot be met in-place.
4. Keep gameplay / document / domain logic untouched.
5. Ship screenshots or a runnable binary plus a short before/after list.

## Brief pattern (when the user is vague)

Ask them to fill this, or draft it for confirmation:

```
Look: <era or named app>
Chrome: <titlebar, menus, status, tiles>
Colors: <palette>
Density: <comfortable | compact 800x600-class>
Must not change: <simulation, file format, shortcuts>
```

## Rules

- Two-paragraph briefs are enough. Do not wait for a design system.
- Match the host desktop instead of inventing a new visual language.
- Do not add animation frameworks or web views "for polish."
- After the reskin, offer a Dilbert visual/smoke pass.
---
