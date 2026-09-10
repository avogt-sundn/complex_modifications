# Karabiner Import Paths

## Import exactly one file: `karabiner_unified.json`

This is the only file meant to be imported into Karabiner-Elements. It merges every mapping (macOS ANSI rules + Windows.app rules) into a **single rule**, so it shows up as one toggle in Complex Modifications. Each manipulator still carries its own `device_if` / `frontmost_application_if` / `frontmost_application_unless` conditions, so macOS and Windows.app behavior never interfere even though everything shares one rule.

Regenerate it after any source edit with:

```
python3 build_ansi.py
```

## Setup

1. Open **Karabiner-Elements > Complex Modifications > Add rule**
2. Click **+ Import**
3. Select `karabiner_unified.json`
4. Enable it

## Folder layout

Only `karabiner_unified.json` sits at the top level, since Karabiner's "Add rule" picker scans the top-level directory only (not subfolders). Everything else lives in a subfolder so nothing else can be accidentally imported:

- `singles/` — macOS ANSI rule sources (build input for `karabiner_unified.json`)
- `windows_app_singles/` — Windows.app rule sources (build input for `karabiner_unified.json`)
