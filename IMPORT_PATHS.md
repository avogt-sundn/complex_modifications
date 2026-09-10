# Karabiner Import Paths

This repository provides both a **unified import file** and **separated import files** for stable macOS ANSI keyboard use and Windows.app mappings.

## Recommended: single unified import

Import **`karabiner_unified.json`** to get every mapping (macOS ANSI rules + Windows.app rules) collapsed into a **single rule**, so it shows up as one toggle in Karabiner's Complex Modifications list — no need to enable a long list of separate rule groups. Each manipulator still carries its own `device_if` / `frontmost_application_if` / `frontmost_application_unless` conditions, so the macOS and Windows.app behavior never interferes even though everything shares one rule.

Regenerate it with:

```
python3 build_ansi.py --unified
```

---

## Alternative: macOS-only import

Import **`karabiner_all.json`** in Karabiner-Elements to enable the complete ANSI-to-German keyboard mappings for **macOS use only**.

**What this includes:**
- All 14 rule groups from `singles/` (ANSI angles, brackets, special keys, function keys, etc.)
- External keyboard condition: only applies to non-built-in keyboards
- Windows.app exclusion: automatically disabled inside Windows.app via `frontmost_application_unless`

**Safe to use:** The macOS mappings are stable and known-working. Built-in German keyboard is never affected.

---

## Windows.app imports (experimental)

If you want to test Windows.app-specific mappings, import **`windows_app_all.json`** alongside the macOS file.

**What this includes:**
- Windows App: ANSI external keyboard → Windows German layout
- Windows App: Built-in Mac German keyboard → Windows German layout
- Windows App: CMD/CTRL modifier remaps

**Per-file breakdown** (all Windows.app-only):
| File | Description |
|------|-------------|
| `windows_app_ansi_extern.json` | External ANSI keyboard in Windows.app; maps ANSI keys to Windows German character combos |
| `windows_app_german_mac.json` | Built-in Mac keyboard in Windows.app; translates Mac German key combos to Windows German equivalents |
| `windows_app_cmd_as_ctrl.json` | Remap CMD to CTRL (left+right) only inside Windows.app |

---

## Build output

- **`karabiner_unified.json`** — generated merge of `singles/` + `windows_app*.json` (everything, one file); updated by `python3 build_ansi.py --unified`
- **`karabiner_all.json`** — generated merge of `singles/` (macOS stable); updated by `python3 build_ansi.py --all-json`
- **`windows_app_all.json`** — generated merge of `windows_app*.json` (Windows.app experimental); updated by the same `--all-json` build command
- **`ansi.json`** — default build target; same as `karabiner_all.json` but in a single rule group (legacy format)

---

## Choosing what to import

| Use case | Import |
|----------|--------|
| External ANSI keyboard on macOS + Windows.app | `karabiner_unified.json` ✓ |
| External ANSI keyboard on macOS only | `karabiner_all.json` |
| External ANSI keyboard + Windows.app (separate files) | Both `karabiner_all.json` + `windows_app_all.json` |
| Built-in Mac keyboard + Windows.app | `windows_app_all.json` (or integrate just `windows_app_german_mac.json`) |
| Testing individual Windows.app rules | Import individual `windows_app_*.json` files |

---

## Karabiner setup

1. Open **Karabiner-Elements > Complex Modifications > Add rule**
2. Click **+ Import**
3. Select the appropriate JSON file from this directory
4. Enable the rule groups you want
5. For Windows.app, make sure the rule condition references `com.microsoft.rdc.macos` bundle ID

---

## About rule isolation

- **macOS rules** (in `karabiner_all.json`) explicitly exclude Windows.app via `frontmost_application_unless`
- **Windows.app rules** (in `windows_app_all.json`) only fire inside Windows.app via `frontmost_application_if`
- No cross-contamination: enabling both files will not cause conflicts
- Built-in keyboard is protected by device conditions in both import paths
