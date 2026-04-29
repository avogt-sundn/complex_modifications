# Copilot Instructions for This Repository

This repository contains Karabiner-Elements complex modification rules for using an external ANSI keyboard on macOS configured with German layout.

## What to optimize for

- Keep built-in keyboard behavior unchanged.
- Apply remaps only to external keyboards.
- Preserve existing per-key-group file organization in `singles/`.
- Keep output compatible with Karabiner JSONC style used in this repo.

## Required rule patterns

- Every manipulator for general ANSI remaps must include:
  - `"type": "device_if"`
  - `"identifiers": [{ "is_built_in_keyboard": false }]`
- Windows App-only mappings must also add a `frontmost_application_if` condition targeting bundle id `com.microsoft.rdc.macos`.

## File conventions

- One key family per file under `singles/`.
- Keep this object shape:
  - top-level `title`
  - `rules` array
  - each rule has `description` and `manipulators`
- Keep short `//` comments above manipulators describing produced character or shortcut.

## Editing expectations

- Prefer minimal diffs and preserve existing naming and formatting.
- When adding a mapping, update the most relevant existing file in `singles/` instead of creating broad new files.
- If introducing a new file, follow existing title/description style and external-keyboard condition pattern.

## Validation checklist before finalizing changes

- Manipulator key codes use Karabiner names (for example: `open_bracket`, `close_bracket`, `grave_accent_and_tilde`).
- Modifier combos produce intended character for German macOS layout.
- Existing unrelated mappings remain unchanged.
