#!/usr/bin/env python3
"""Build karabiner_unified.json by merging singles/*.json and windows_app_singles/*.json
into a single rule, so Karabiner shows and toggles it as one complex modification set.
Each manipulator's own conditions (device_if / frontmost_application_if/unless) keep the
macOS and Windows.app behavior from interfering with each other even though they share
one rule.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

# Generated output: never re-absorbed as a source file when building.
GENERATED_OUTPUT_NAMES = {"karabiner_unified.json"}


def strip_jsonc(text: str) -> str:
    """Remove // and /* */ comments while preserving string contents."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_string = False
    escaped = False

    while i < n:
        ch = text[i]

        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue

        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
            continue

        if ch == "/" and i + 1 < n:
            nxt = text[i + 1]
            if nxt == "/":
                i += 2
                while i < n and text[i] != "\n":
                    i += 1
                continue
            if nxt == "*":
                i += 2
                while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                    i += 1
                i += 2
                continue

        out.append(ch)
        i += 1

    return "".join(out)


def read_jsonc(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    return json.loads(strip_jsonc(raw))


def get_title(existing_output: Path, default_title: str) -> str:
    if existing_output.exists():
        try:
            data = read_jsonc(existing_output)
            title = data.get("title")
            if isinstance(title, str) and title:
                return title
        except Exception:
            pass
    return default_title


def merge_manipulators(files: list[Path]) -> list[dict]:
    """Collect manipulators from the given Karabiner source JSON files, in order."""
    merged_manipulators: list[dict] = []
    for path in files:
        data = read_jsonc(path)
        rules = data.get("rules")
        if not isinstance(rules, list):
            raise ValueError(f"Missing or invalid 'rules' in {path}")

        for rule in rules:
            manipulators = rule.get("manipulators") if isinstance(rule, dict) else None
            if not isinstance(manipulators, list):
                raise ValueError(f"Missing or invalid 'manipulators' in a rule from {path}")
            merged_manipulators.extend(manipulators)

    return merged_manipulators


def build_unified(output_file: Path, default_title: str) -> Path:
    """Build the single merged import file containing both macOS ANSI rules and
    Windows.app rules, collapsed into one rule."""
    root = Path(".")
    macos_files = sorted((root / "singles").glob("*.json"))
    windows_app_files = sorted((root / "windows_app_singles").glob("windows_app*.json"))

    if not macos_files:
        raise FileNotFoundError("No macOS ANSI source JSON files found to merge")
    if not windows_app_files:
        raise FileNotFoundError("No Windows.app source JSON files found to merge")

    files = [
        path
        for path in [*macos_files, *windows_app_files]
        if path.name not in GENERATED_OUTPUT_NAMES
    ]

    result = {
        "title": get_title(output_file, default_title),
        "rules": [
            {
                "description": "ANSI-US external keyboard: macOS + Windows.app (merged)",
                "manipulators": merge_manipulators(files),
            }
        ],
    }

    output_file.write_text(
        json.dumps(result, indent=4, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return output_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build karabiner_unified.json from singles/ + windows_app_singles/."
    )
    parser.add_argument(
        "--output",
        default="karabiner_unified.json",
        help="Output JSON file path (default: karabiner_unified.json)",
    )
    parser.add_argument(
        "--default-title",
        default="ANSI-US MacOS Deutsch (incl. Windows.app)",
        help="Fallback title when output file does not already define one",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    build_unified(Path(args.output), args.default_title)


if __name__ == "__main__":
    main()
