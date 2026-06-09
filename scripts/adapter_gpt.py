#!/usr/bin/env python3
"""
adapter_gpt.py — compile neutral .agent.yaml files into single-agent,
instructions-only builds (see docs/neutral-agent-schema.md, bucket `gpt`).

Targets Custom GPTs, Gemini Gems, and similar no-code builders: one agent, one
instructions blob, no multi-agent orchestration. This is the lossiest bucket, so
every degradation is surfaced — never silently dropped.

Per agent it emits a paste-ready instructions blob (`<rel>.gpt.md`). Across the
build it emits `_build_report.md` listing, for every agent: the model the buyer
must pick by hand, which builder features to enable, which capabilities had no
equivalent, and (for orchestrators) how many specialists were inlined.

Behaviour:
  * reasoning deep -> WARN (pick a reasoning model manually; effort not declarable)
  * orchestrate    -> FLATTEN: inline a one-line brief of every specialist into the
                       orchestrator's instructions, + WARN how many were folded in
  * shell.exec     -> enable Code Interpreter
  * web.search/fetch -> enable Web Browsing
  * files.read     -> note: upload as Knowledge (not live FS)
  * files.search/write/edit -> WARN: no equivalent, omitted
  * planning       -> dropped silently (handled by the runtime)
  * examples       -> rendered as an "Example interactions" section
  * input_schema   -> rendered as an "Expected input" section

Usage:
    python3 scripts/adapter_gpt.py [--src neutral] [--out dist/gpt] [--dry-run]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required: pip install pyyaml --break-system-packages")


def split_neutral(text: str):
    parts = text.split("---\n")
    return yaml.safe_load(parts[1]), "---\n".join(parts[2:]).rstrip()


def render_examples(examples: list[dict]) -> str:
    if not examples:
        return ""
    lines = ["", "## Example interactions", ""]
    for ex in examples:
        if ex.get("context"):
            lines.append(f"**{ex['context']}**")
        if ex.get("user") is not None:
            lines.append(f"User: {ex['user']}")
        if ex.get("assistant") is not None:
            lines.append(f"Assistant: {ex['assistant']}")
        lines.append("")
    return "\n".join(lines)


def render_input_schema(schema: dict) -> str:
    if not schema:
        return ""
    props = schema.get("properties", {})
    required = set(schema.get("required", []))
    lines = ["", "## Expected input", "",
             "When invoked, expect the user to provide:"]
    for name, spec in props.items():
        typ = spec.get("type", "any")
        desc = spec.get("description", "")
        req = " (required)" if name in required else ""
        lines.append(f"- **{name}** ({typ}){req}: {desc}")
    return "\n".join(lines)


def render_flatten(specialists: list[dict]) -> str:
    lines = ["", "## Embodied specialist roles", "",
             "This platform runs a single agent, so the specialist roles this "
             "coordinator would normally delegate to are combined into you. Act "
             "as whichever role the task calls for:", ""]
    for s in specialists:
        lines.append(f"- **{s['name']}**: {s['summary']}")
    return "\n".join(lines)


def setup_notes(fm: dict) -> list[str]:
    """Return human-facing setup notes / warnings for one agent."""
    notes: list[str] = []
    reasoning = fm.get("reasoning", "balanced")
    if reasoning == "deep":
        notes.append("WARN: reasoning=deep — select a reasoning-capable model by "
                     "hand; reasoning effort is not declarable here.")
    else:
        notes.append(f"Model tier: {reasoning} (use the builder default or a "
                     f"comparable model).")

    enable: set[str] = set()
    for cap in fm.get("capabilities", []):
        if cap in ("web.search", "web.fetch"):
            enable.add("Web Browsing")
        elif cap == "shell.exec":
            enable.add("Code Interpreter")
        elif cap == "files.read":
            notes.append("Note: files.read — upload reference files as Knowledge "
                         "(not live filesystem access).")
        elif cap in ("files.search", "files.write", "files.edit"):
            notes.append(f"WARN: capability {cap} has no Custom GPT equivalent — "
                         f"omitted.")
        # planning, orchestrate handled elsewhere / dropped
    for feat in sorted(enable):
        notes.append(f"Enable: {feat}.")
    return notes


def build_blob(fm: dict, body: str, flatten: list[dict] | None) -> str:
    parts = [f"# {fm['name']}", "", fm.get("triggers", "").strip(), "", body.strip()]
    if flatten:
        parts.append(render_flatten(flatten))
    ex = render_examples(fm.get("examples", []))
    if ex:
        parts.append(ex)
    isch = render_input_schema(fm.get("input_schema", {}))
    if isch:
        parts.append(isch)
    return "\n".join(p for p in parts if p is not None).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="neutral")
    ap.add_argument("--out", default="dist/gpt")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    src = Path(args.src).resolve()
    out = Path(args.out).resolve()

    # pass 1: load all, identify specialists for flatten briefs
    records = []
    for path in sorted(src.rglob("*.agent.yaml")):
        rel = path.relative_to(src)
        fm, body = split_neutral(path.read_text(encoding="utf-8"))
        is_orch = fm.get("role") == "orchestrator" or \
            "orchestrate" in (fm.get("capabilities") or [])
        records.append({"rel": rel, "fm": fm, "body": body, "is_orch": is_orch})

    specialist_briefs = [
        {"name": r["fm"]["name"], "summary": r["fm"].get("summary", "")}
        for r in records if not r["is_orch"]
    ]

    report = ["# `gpt` build — degradation report", "",
              "Single-agent, instructions-only target. Each agent below lists the "
              "manual setup it needs and any capability that could not be carried "
              "over.", ""]
    n = 0

    for r in records:
        fm, body, rel = r["fm"], r["body"], r["rel"]
        flatten = specialist_briefs if r["is_orch"] else None
        blob = build_blob(fm, body, flatten)
        notes = setup_notes(fm)
        if r["is_orch"]:
            notes.insert(0, f"FLATTEN: orchestration unavailable — {len(specialist_briefs)} "
                            f"specialist roles inlined into this single agent.")
        n += 1
        if not args.dry_run:
            dest = out / rel.with_suffix("").with_suffix(".gpt.md")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(blob, encoding="utf-8")
        report.append(f"## {fm['name']}")
        for note in notes:
            report.append(f"- {note}")
        report.append("")

    if not args.dry_run:
        out.mkdir(parents=True, exist_ok=True)
        (out / "_build_report.md").write_text("\n".join(report), encoding="utf-8")

    n_orch = sum(1 for r in records if r["is_orch"])
    print(f"Compiled {n} agents -> {out}")
    print(f"  flattened orchestrators: {n_orch}  "
          f"(each inlined {len(specialist_briefs)} specialist briefs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
