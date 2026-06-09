#!/usr/bin/env python3
"""
extract_neutral.py — lift existing Claude-format agent .md files into the neutral
agent schema (see docs/neutral-agent-schema.md).

The source frontmatter is NOT valid YAML: the `description` field embeds raw
<example> blocks with unquoted `user:` / `assistant:` lines. So we parse the
frontmatter with a small hand-rolled scanner rather than a YAML loader, and only
use YAML to (a) load the embedded `input_schema` block and (b) dump the neutral
output.

Usage:
    python3 scripts/extract_neutral.py [--src .] [--out neutral] [--dry-run]

Output: mirrors the source tree under --out, one .agent.yaml per agent, plus a
conversion report (neutral/_conversion_report.md) listing every mapping warning.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required: pip install pyyaml --break-system-packages")

# --- mapping tables (mirror of docs/neutral-agent-schema.md) -----------------

# model -> reasoning tier
def model_to_reasoning(model: str | None) -> str:
    if not model:
        return "balanced"
    m = model.lower()
    if "haiku" in m:
        return "fast"
    if "opus" in m:
        return "deep"
    return "balanced"  # sonnet / unknown


# source tool -> neutral capability verb
TOOL_TO_CAP = {
    "Read": "files.read",
    "Glob": "files.search",
    "Grep": "files.search",
    "Write": "files.write",
    "MultiEdit": "files.edit",
    "Edit": "files.edit",
    "Bash": "shell.exec",
    "WebSearch": "web.search",
    "WebFetch": "web.fetch",
    "TodoWrite": "planning",
    "Task": "orchestrate",
}

# top-level frontmatter keys we recognise (anything else is treated as a stray
# line and reported)
TOP_KEYS = {"name", "description", "color", "model", "thinking", "tools", "input_schema"}

KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):(.*)$")


# --- frontmatter splitting ---------------------------------------------------

def split_frontmatter(text: str):
    """Return (frontmatter_str, body_str) or (None, None) if no frontmatter."""
    if not text.startswith("---"):
        return None, None
    lines = text.splitlines()
    # find the closing --- (second one)
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, None
    fm = "\n".join(lines[1:end])
    body = "\n".join(lines[end + 1:]).lstrip("\n")
    return fm, body


def scan_frontmatter(fm: str) -> dict:
    """
    Hand-rolled scanner. Walks lines, recognises top-level keys, and accumulates
    each key's raw block (the key line remainder + all following lines until the
    next recognised top-level key at column 0).
    """
    lines = fm.splitlines()
    blocks: dict[str, list[str]] = {}
    order: list[str] = []
    current = None

    for line in lines:
        m = KEY_RE.match(line)
        # A new top-level key starts only if it's at column 0 and is recognised.
        if m and not line[0].isspace() and m.group(1) in TOP_KEYS:
            current = m.group(1)
            order.append(current)
            blocks[current] = [m.group(2).lstrip()]  # remainder after "key:"
        elif current is not None:
            blocks[current].append(line)

    return {k: "\n".join(v).strip("\n") for k, v in blocks.items()}, order


# --- example-block parsing ---------------------------------------------------

EXAMPLE_RE = re.compile(r"<example>(.*?)</example>", re.DOTALL)
COMMENTARY_RE = re.compile(r"<commentary>(.*?)</commentary>", re.DOTALL)


def parse_examples(description: str):
    """Split description into (triggers_text, [example dicts])."""
    first = description.find("<example>")
    if first == -1:
        return _clean_triggers(description), []
    triggers = description[:first]
    examples = []
    for block in EXAMPLE_RE.findall(description):
        ex = {}
        commentary = COMMENTARY_RE.search(block)
        note = commentary.group(1).strip() if commentary else None
        # strip commentary out before line scanning
        body = COMMENTARY_RE.sub("", block)
        for line in body.splitlines():
            s = line.strip()
            if s.lower().startswith("context:"):
                ex["context"] = s[len("context:"):].strip()
            elif s.lower().startswith("user:"):
                ex["user"] = _unquote(s[len("user:"):].strip())
            elif s.lower().startswith("assistant:"):
                ex["assistant"] = _unquote(s[len("assistant:"):].strip())
        if note:
            ex["note"] = note
        # only keep examples that captured at least a user turn
        if ex.get("user") or ex.get("context"):
            examples.append(ex)
    return _clean_triggers(triggers), examples


def _clean_triggers(text: str) -> str:
    t = text.strip()
    # drop a trailing "Examples:" lead-in
    t = re.sub(r"\s*Examples:\s*$", "", t, flags=re.IGNORECASE)
    return t.strip()


def _unquote(s: str) -> str:
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1]
    return s


def first_sentence(text: str) -> str:
    # naive: up to first period followed by space/end
    m = re.search(r"(.+?\.)(\s|$)", text)
    return (m.group(1) if m else text).strip()


# --- per-file conversion -----------------------------------------------------

def convert_file(path: Path):
    """Return (neutral_dict, body, warnings) or (None, None, reason) if skipped."""
    text = path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)
    if fm is None:
        return None, None, "no frontmatter"

    blocks, _order = scan_frontmatter(fm)
    if "name" not in blocks or "description" not in blocks:
        return None, None, "not an agent (missing name/description)"
    if "model" not in blocks and "tools" not in blocks:
        return None, None, "not an agent (no model/tools)"

    warnings: list[str] = []
    name = blocks["name"].strip()

    triggers, examples = parse_examples(blocks["description"])
    summary = first_sentence(triggers)

    reasoning = model_to_reasoning(blocks.get("model"))
    # cross-check: thinking present but model not opus -> note it
    if "thinking" in blocks and reasoning != "deep":
        warnings.append(
            f"has `thinking:` but model is {blocks.get('model')!r}; emitted reasoning={reasoning}"
        )

    # tools -> capabilities
    caps: list[str] = []
    role = "specialist"
    tools_raw = blocks.get("tools", "")
    if tools_raw:
        for tok in tools_raw.split(","):
            tok = tok.strip()
            if not tok:
                continue
            cap = TOOL_TO_CAP.get(tok)
            if cap is None:
                warnings.append(f"unmapped tool {tok!r} — dropped")
                continue
            if cap == "orchestrate":
                role = "orchestrator"
            if cap not in caps:
                caps.append(cap)

    neutral: dict = {
        "name": name,
        "summary": summary,
        "triggers": triggers,
        "role": role,
        "reasoning": reasoning,
    }
    if caps:
        neutral["capabilities"] = caps
    if "color" in blocks and blocks["color"].strip():
        neutral["display"] = {"color": blocks["color"].strip()}
    if examples:
        neutral["examples"] = examples

    # input_schema: embedded block IS valid YAML (indented) — load and re-emit
    if "input_schema" in blocks:
        raw = blocks["input_schema"]
        # the scanned block lost its own indentation context; re-dedent: the
        # block was captured as the lines following "input_schema:" verbatim, so
        # it is already a valid mapping body. Parse with a wrapper.
        try:
            parsed = yaml.safe_load("input_schema:\n" + _indent(raw, 2))
            neutral["input_schema"] = parsed["input_schema"]
        except Exception as e:  # noqa: BLE001
            warnings.append(f"input_schema failed to parse ({e}); left out")

    # placeholder detection (company/ templates)
    if re.search(r"\[[A-Z_]{3,}\]", fm + body):
        warnings.append("contains [PLACEHOLDER] tokens — template, review after extract")

    return neutral, body, warnings


def _indent(text: str, n: int) -> str:
    pad = " " * n
    return "\n".join(pad + ln if ln.strip() else ln for ln in text.splitlines())


# --- YAML emission -----------------------------------------------------------

class _LiteralStr(str):
    pass


def _literal_representer(dumper, data):
    return dumper.represent_scalar("tag:yaml.org,2002:str", str(data), style="|")


yaml.add_representer(_LiteralStr, _literal_representer)


def emit(neutral: dict, body: str) -> str:
    # keep a stable, readable key order
    order = ["name", "summary", "triggers", "role", "reasoning",
             "capabilities", "display", "examples", "input_schema"]
    ordered = {k: neutral[k] for k in order if k in neutral}
    fm = yaml.dump(ordered, sort_keys=False, allow_unicode=True,
                   default_flow_style=False, width=100)
    return f"---\n{fm}---\n{body.rstrip()}\n"


# --- driver ------------------------------------------------------------------

SKIP_DIRS = {".git", "docs", "scripts", "neutral"}
SKIP_NAMES = {"README.md", "CLAUDE.md"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=".")
    ap.add_argument("--out", default="neutral")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    src = Path(args.src).resolve()
    out = Path(args.out).resolve()

    converted, skipped, all_warnings = [], [], []

    for path in sorted(src.rglob("*.md")):
        rel = path.relative_to(src)
        if set(rel.parts) & SKIP_DIRS or path.name in SKIP_NAMES:
            continue
        neutral, body, info = convert_file(path)
        if neutral is None:
            skipped.append((rel, info))
            continue
        converted.append(rel)
        if info:
            all_warnings.append((rel, info))
        if not args.dry_run:
            dest = out / rel.with_suffix(".agent.yaml")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(emit(neutral, body), encoding="utf-8")

    # report
    report = ["# Neutral extraction — conversion report", "",
              f"Converted: **{len(converted)}**  |  Skipped: **{len(skipped)}**  "
              f"|  With warnings: **{len(all_warnings)}**", ""]
    if all_warnings:
        report += ["## Warnings", ""]
        for rel, warns in all_warnings:
            report.append(f"- `{rel}`")
            for w in warns:
                report.append(f"    - {w}")
        report.append("")
    if skipped:
        report += ["## Skipped (not agents)", ""]
        for rel, why in skipped:
            report.append(f"- `{rel}` — {why}")
        report.append("")

    report_text = "\n".join(report)
    if not args.dry_run:
        out.mkdir(parents=True, exist_ok=True)
        (out / "_conversion_report.md").write_text(report_text, encoding="utf-8")

    print(report_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
