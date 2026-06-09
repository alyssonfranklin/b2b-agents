#!/usr/bin/env python3
"""
adapter_claude.py — compile neutral .agent.yaml files into Claude Code .md agents
(see docs/neutral-agent-schema.md, bucket `claude`).

This is the inverse of extract_neutral.py. The pair is designed to round-trip at
the neutral layer:  neutral -> claude -> neutral'  should be identical.

Usage:
    python3 scripts/adapter_claude.py [--src neutral] [--out dist/claude] [--dry-run]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required: pip install pyyaml --break-system-packages")

# --- mapping tables (inverse of extract_neutral.py) --------------------------

REASONING_TO_MODEL = {
    "fast": "claude-haiku-4-5-20251001",
    "balanced": "claude-sonnet-4-6",
    "deep": "claude-opus-4-6",
}

# neutral capability -> source tool(s). `files.search` expands to both Grep and
# Glob; this is the one place the abstraction is many-to-one, so the expansion is
# canonical and round-trips back to a single `files.search`.
CAP_TO_TOOLS = {
    "files.read": ["Read"],
    "files.search": ["Grep", "Glob"],
    "files.write": ["Write"],
    "files.edit": ["MultiEdit"],
    "shell.exec": ["Bash"],
    "web.search": ["WebSearch"],
    "web.fetch": ["WebFetch"],
    "planning": ["TodoWrite"],
    "orchestrate": ["Task"],
}


def split_neutral(text: str):
    """Return (frontmatter_dict, body_str)."""
    parts = text.split("---\n")
    # parts[0] == '' (text starts with '---\n')
    fm = yaml.safe_load(parts[1])
    body = "---\n".join(parts[2:]).rstrip()
    return fm, body


def build_description(triggers: str, examples: list[dict]) -> str:
    lines = [triggers.strip()]
    if examples:
        lines[-1] = lines[-1] + " Examples:"
        for ex in examples:
            block = ["", "<example>"]
            if ex.get("context"):
                block.append(f"Context: {ex['context']}")
            if ex.get("user") is not None:
                block.append(f'user: "{ex["user"]}"')
            if ex.get("assistant") is not None:
                block.append(f'assistant: "{ex["assistant"]}"')
            if ex.get("note"):
                block += ["<commentary>", ex["note"], "</commentary>"]
            block.append("</example>")
            lines.append("\n".join(block))
    return "\n".join(lines)


def caps_to_tools(caps: list[str]) -> tuple[list[str], list[str]]:
    """Return (tool_list, warnings)."""
    tools: list[str] = []
    warnings: list[str] = []
    for cap in caps or []:
        mapped = CAP_TO_TOOLS.get(cap)
        if mapped is None:
            warnings.append(f"unknown capability {cap!r} — dropped")
            continue
        for t in mapped:
            if t not in tools:
                tools.append(t)
    return tools, warnings


def emit_claude(fm: dict, body: str) -> tuple[str, list[str]]:
    warnings: list[str] = []
    out: list[str] = ["---"]

    out.append(f"name: {fm['name']}")

    # description = triggers + embedded <example> blocks, emitted in the exact
    # raw shape the originals use: text on the `description:` line, the rest at
    # column 0 (this is Claude Code's convention; it is intentionally not a YAML
    # block scalar, so it round-trips through the extractor's line scanner).
    desc = build_description(fm.get("triggers", ""), fm.get("examples", []))
    desc_lines = desc.splitlines()
    out.append(f"description: {desc_lines[0]}")
    out.extend(desc_lines[1:])

    if fm.get("display", {}).get("color"):
        out.append(f"color: {fm['display']['color']}")

    reasoning = fm.get("reasoning", "balanced")
    model = REASONING_TO_MODEL.get(reasoning)
    if model is None:
        warnings.append(f"unknown reasoning {reasoning!r} — defaulted to balanced")
        model = REASONING_TO_MODEL["balanced"]
    out.append(f"model: {model}")
    if reasoning == "deep":
        out += ["thinking:", "  type: enabled", "  budget_tokens: 10000"]

    tools, tw = caps_to_tools(fm.get("capabilities", []))
    warnings += tw
    if tools:
        out.append(f"tools: {', '.join(tools)}")

    if "input_schema" in fm:
        block = yaml.dump({"input_schema": fm["input_schema"]},
                          sort_keys=False, allow_unicode=True, default_flow_style=False)
        out.append(block.rstrip())

    out.append("---")
    out.append(body)
    return "\n".join(out) + "\n", warnings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="neutral")
    ap.add_argument("--out", default="dist/claude")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    src = Path(args.src).resolve()
    out = Path(args.out).resolve()
    n, allw = 0, []

    for path in sorted(src.rglob("*.agent.yaml")):
        rel = path.relative_to(src)
        fm, body = split_neutral(path.read_text(encoding="utf-8"))
        md, warnings = emit_claude(fm, body)
        n += 1
        if warnings:
            allw.append((rel, warnings))
        if not args.dry_run:
            dest = out / rel.with_suffix("").with_suffix(".md")  # strip .agent.yaml
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(md, encoding="utf-8")

    print(f"Compiled {n} agents -> {out}")
    for rel, w in allw:
        print(f"  ! {rel}: {'; '.join(w)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
