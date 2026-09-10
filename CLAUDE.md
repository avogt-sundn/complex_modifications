# Karabiner Complex Modifications

Karabiner-Elements complex modification rules for using an **external ANSI (US) keyboard** on a Mac whose built-in keyboard is German and whose macOS input source is set to **German layout**.

## Setup

| Device | Physical layout | macOS sees |
|--------|----------------|------------|
| MacBook built-in keyboard | German | German layout — works as-is |
| External keyboard | ANSI (US) | German layout — keys are wrong without remapping |
| Windows.app (remote Windows session) | — | Windows German layout on the remote side |

Because macOS is configured for German layout, the external ANSI keyboard sends the wrong characters: the ANSI `[` key position is interpreted as `ü`, `/` as `-`, etc. These rules intercept the ANSI key codes and re-emit the correct key+modifier combos that produce the intended characters under the German macOS layout.

The Windows.app scenario adds a further layer: keystrokes sent into Windows.app reach a Windows system also running German layout, so some mappings differ from the native macOS case (e.g. the first commit "Fix ANSI to German Windows mappings for Windows.app").

## Structure

Rule source files live in `singles/` (macOS ANSI rules) and `windows_app_singles/` (Windows.app-only rules), one file per key group. Each file has this shape:

```json
{
    "title": "...",
    "rules": [{
        "description": "...",
        "manipulators": [ ... ]
    }]
}
```

The format is **JSONC** (JSON with `// line comments`), which Karabiner-Elements accepts.

## Universal condition

Every manipulator in `singles/` applies only to **external keyboards**:

```json
"conditions": [{
    "type": "device_if",
    "identifiers": [{ "is_built_in_keyboard": false }]
}]
```

This leaves the built-in German keyboard untouched.

`windows_app_singles/` files diverge from this on purpose: most of
`windows_app_cmd_as_ctrl.json` applies to **all** keyboards (CMD shortcuts should work
from either), and `windows_app_german_mac.json` targets the **built-in** keyboard
specifically (it exists to translate *that* keyboard's combos). See the table below.

## Files in `singles/`

| File | Maps |
|------|------|
| `ansi_yz_swap.json` | Y↔Z (ANSI Y position → German Z and vice versa) |
| `ansi_angles.json` | `<` `>` `/` `?` |
| `brackets_ansi.json` | `[` `]` `{` `}` (ANSI bracket keys → opt+5/6/8/9 in German layout) |
| `backslash_ansi.json` | `\` → opt+shift+7, `|` → opt+7 |
| `comma_ansi.json` | `;` `:` `'` `"` |
| `ansi_equal.json` | `=` → shift+0, `+` → close_bracket |
| `ansi_grave_tilde.json` | `` ` `` → shift+equal, `~` → opt+n |
| `numbers_shift.json` | shift+number symbols: `@` `#` `^` `&` `*` `(` `)` |
| `ansi_hyphen.json` | `-` → slash, `_` → shift+slash |
| `ansi_plus.json` | CMD+shift+= (zoom in), CMD+- (zoom out) |
| `ansi_commands.json` | CMD+/ (toggle comment) → CMD+shift+7 |
| `ansi_umlaut_cmd.json` | CMD/OPT shortcuts to type ä Ä ö Ö ü Ü ß |
| `ansi_function_keys.json` | Brightness keys → F1/F2; CMD+space → F4; dictation → F5 |
| `ansi_consumer_keys.json` | F1/F2 → brightness decrement/increment (Fn mode, inverse direction) |

## Files in `windows_app_singles/`

Windows.app-only rules (bundle ID `com.microsoft.rdc.macos`). Most manipulators carry a
`frontmost_application_if` condition scoping them to Windows.app; the CMD+Tab passthrough
in `windows_app_cmd_as_ctrl.json` is a deliberate exception that must fire globally so
macOS app-switching isn't hijacked.

| File | Maps |
|------|------|
| `windows_app_cmd_as_ctrl.json` | CMD → CTRL (left+right); assorted CTRL shortcuts and German-character remaps for Windows German layout |
| `windows_app_ansi_extern.json` | External ANSI keyboard → Windows German layout character combos |
| `windows_app_german_mac.json` | Built-in Mac German keyboard → Windows German layout equivalents |

## Import file

Only `karabiner_unified.json` (top-level, merged from `singles/` + `windows_app_singles/` via `python3 build_ansi.py`) is meant to be imported into Karabiner-Elements. See `IMPORT_PATHS.md`.

## Key code reference

Karabiner uses its own key code names. Common ones relevant here:

| Karabiner name | ANSI physical key |
|----------------|-------------------|
| `grave_accent_and_tilde` | `` ` `` / `~` |
| `open_bracket` | `[` |
| `close_bracket` | `]` |
| `backslash` | `\` |
| `semicolon` | `;` |
| `quote` | `'` |
| `equal_sign` | `=` |
| `hyphen` | `-` |
| `slash` | `/` |

## Adding a new mapping

1. Identify the key code the ANSI keyboard sends (`from`).
2. Find which key+modifier combo produces the desired character under German macOS layout (`to`).
3. If the mapping only applies inside Windows.app, add a `frontmost_application_if` condition alongside the `device_if` condition.
4. Add a manipulator to the appropriate file in `singles/` (macOS) or `windows_app_singles/` (Windows.app-only), or create a new file following the existing structure.
5. Always include the `device_if` / `is_built_in_keyboard: false` condition.
6. Add a `// comment` above each manipulator indicating the character it produces.
7. Regenerate `karabiner_unified.json` with `python3 build_ansi.py`.
