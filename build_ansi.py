#!/usr/bin/env python3
"""Build Karabiner output files by concatenating rule files.

Default behavior keeps backwards compatibility and builds ansi.json from singles/*.json
as one merged rule. The optional --all-json mode writes separate merged import files
for the stable macOS ANSI rules and the Windows.app-specific rules, each keeping its
per-file rule groups. The optional --unified mode writes a single merged import file
containing both macOS and Windows.app manipulators collapsed into one rule, so Karabiner
shows and toggles it as a single complex modification set; each manipulator's own
conditions (device_if / frontmost_application_if/unless) keep the macOS and Windows.app
behavior from interfering with each other even though they share one rule.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

# Generated merge artifacts: never re-absorbed as a source file when building any output.
GENERATED_OUTPUT_NAMES = {
    "ansi.json",
    "karabiner_all.json",
    "windows_app_all.json",
    "karabiner_unified.json",
}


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


def build_from_rule_files(files: list[Path], output_file: Path, default_title: str) -> None:
    """Merge rules from the provided Karabiner source JSON files into one file."""
    output_resolved = output_file.resolve()
    files = [
        path
        for path in files
        if path.resolve() != output_resolved and path.name not in GENERATED_OUTPUT_NAMES
    ]

    if not files:
        raise FileNotFoundError(f"No Karabiner source JSON files found to merge for {output_file}")

    merged_rules = []
    for path in files:
        data = read_jsonc(path)
        rules = data.get("rules")
        if not isinstance(rules, list):
            raise ValueError(f"Missing or invalid 'rules' in {path}")

        for rule in rules:
            if not isinstance(rule, dict):
                raise ValueError(f"Invalid rule entry in {path}")
            manipulators = rule.get("manipulators")
            if not isinstance(manipulators, list):
                raise ValueError(f"Missing or invalid 'manipulators' in a rule from {path}")
            merged_rules.append(rule)

    result = {
        "title": get_title(output_file, default_title),
        "rules": merged_rules,
    }

    output_file.write_text(
        json.dumps(result, indent=4, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def get_windows_app_output(output_file: Path) -> Path:
    if output_file.name == "karabiner_all.json":
        return output_file.with_name("windows_app_all.json")

    return output_file.with_name(
        f"{output_file.stem}_windows_app{output_file.suffix or '.json'}"
    )


def build_all_sources(output_file: Path, default_title: str) -> tuple[Path, Path]:
    """Build separate merged import files for macOS ANSI rules and Windows.app rules."""
    root = Path(".")
    macos_files = sorted((root / "singles").glob("*.json"))
    windows_app_files = sorted(root.glob("windows_app*.json"))

    if not macos_files:
        raise FileNotFoundError("No macOS ANSI source JSON files found to merge")
    if not windows_app_files:
        raise FileNotFoundError("No Windows.app source JSON files found to merge")

    windows_output = get_windows_app_output(output_file)

    build_from_rule_files(macos_files, output_file, default_title)
    build_from_rule_files(
        windows_app_files,
        windows_output,
        "Windows App Mappings",
    )

    return output_file, windows_output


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


def build_single_rule(
    files: list[Path], output_file: Path, default_title: str, description: str
) -> None:
    """Merge manipulators from the given files into a single rule.

    A single rule shows up as one toggle in Karabiner's Complex Modifications list,
    instead of one toggle per source file.
    """
    result = {
        "title": get_title(output_file, default_title),
        "rules": [
            {
                "description": description,
                "manipulators": merge_manipulators(files),
            }
        ],
    }

    output_file.write_text(
        json.dumps(result, indent=4, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def build_unified(output_file: Path, default_title: str) -> Path:
    """Build one merged import file containing both macOS ANSI rules and Windows.app rules,
    collapsed into a single rule so Karabiner shows it as one complex modification set."""
    root = Path(".")
    macos_files = sorted((root / "singles").glob("*.json"))
    windows_app_files = sorted(root.glob("windows_app*.json"))

    if not macos_files:
        raise FileNotFoundError("No macOS ANSI source JSON files found to merge")
    if not windows_app_files:
        raise FileNotFoundError("No Windows.app source JSON files found to merge")

    files = [
        path
        for path in [*macos_files, *windows_app_files]
        if path.name not in GENERATED_OUTPUT_NAMES
    ]
    build_single_rule(
        files,
        output_file,
        default_title,
        "ANSI-US external keyboard: macOS + Windows.app (merged)",
    )
    return output_file


def build(input_dir: Path, output_file: Path, default_title: str) -> None:
    files = sorted(input_dir.glob("*.json"))
    if not files:
        raise FileNotFoundError(f"No JSON files found in {input_dir}")

    build_single_rule(files, output_file, default_title, "ANSI merged")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create Karabiner JSON by concatenating repository rule files."
    )
    parser.add_argument(
        "--input-dir",
        default="singles",
        help="Directory containing per-rule JSON files (default: singles)",
    )
    parser.add_argument(
        "--output",
        default="ansi.json",
        help="Output JSON file path (default: ansi.json)",
    )
    parser.add_argument(
        "--default-title",
        default="ANSI-US MacOS Deutsch",
        help="Fallback title when output file does not already define one",
    )
    parser.add_argument(
        "--all-json",
        action="store_true",
        help=(
            "Build separate merged import files for macOS ANSI rules and "
            "Windows.app-specific rules."
        ),
    )
    parser.add_argument(
        "--unified",
        action="store_true",
        help=(
            "Build a single merged import file containing both macOS ANSI rules and "
            "Windows.app-specific rules (default output: karabiner_unified.json)."
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_dir = Path(args.input_dir)
    output_file = Path(args.output)
    default_title = args.default_title

    if args.unified:
        if args.output == "ansi.json":
            output_file = Path("karabiner_unified.json")
        if args.default_title == "ANSI-US MacOS Deutsch":
            default_title = "ANSI-US MacOS Deutsch (incl. Windows.app)"
        build_unified(output_file, default_title)
    elif args.all_json:
        if args.output == "ansi.json":
            output_file = Path("karabiner_all.json")
        build_all_sources(output_file, default_title)
    else:
        build(input_dir, output_file, default_title)


if __name__ == "__main__":
    main()
