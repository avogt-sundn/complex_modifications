---
applyTo: "singles/*.json,windows_app_singles/*.json"
description: "Use for Karabiner mapping edits: maintain JSONC structure, external-keyboard conditions, and app-specific constraints"
---

When editing Karabiner mapping files in this repository:

- Preserve JSONC format (line comments are allowed and expected).
- Keep manipulator entries explicit and readable; do not collapse unrelated mappings.
- Keep comments focused on the resulting character or shortcut.

For each new or changed manipulator, verify:

- `from` key code matches ANSI physical key position.
- `to` key code plus modifiers produce target output under German macOS layout.
- `conditions` include external keyboard guard:
  - `"type": "device_if"`
  - `"identifiers": [{ "is_built_in_keyboard": false }]`

If mapping is specific to Windows App behavior:

- Add `frontmost_application_if` condition for bundle id `com.microsoft.rdc.macos`.
- Do not apply that app filter to global mappings (e.g. the CMD+Tab passthrough rules in
  `windows_app_cmd_as_ctrl.json`, which must fire regardless of frontmost app).

Do not refactor file layout unless requested.
