#!/usr/bin/env python3
"""
adapter_sdk.py — compile neutral .agent.yaml files into an OpenAI Agents SDK
package (see docs/neutral-agent-schema.md, bucket `sdk`).

Emits a runnable package:

    dist/sdk/
      runtime.py          thin reference function-tools for the `fn` capabilities
      prompts/<rel>.md     each agent's portable system prompt (instructions)
      agents.py            builds every Agent, wires handoffs, exposes REGISTRY
      README.md            how to wire models and run

Design choices (documented in the build report):
  * reasoning  -> model tier + ModelSettings(reasoning_effort) ; `deep` => "high"
  * capabilities -> tools: hosted WebSearchTool for `web.search`; runtime function
    tools for files.*/web.fetch/shell.exec; `planning` is dropped (the SDK run
    loop handles planning); `orchestrate` becomes `handoffs`.
  * orchestrators hand off to ALL specialists in the build (neutral does not
    encode explicit targets) — flagged so you can narrow it.
  * examples are omitted from the prompt (kept in the neutral source for evals).
  * input_schema becomes a documented INPUT_SCHEMAS entry (the SDK passes input
    as the run message, not a declared schema).

Usage:
    python3 scripts/adapter_sdk.py [--src neutral] [--out dist/sdk] [--dry-run]
"""

from __future__ import annotations

import argparse
import keyword
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required: pip install pyyaml --break-system-packages")

# capability -> how it is realised on the SDK
#   ("hosted", "WebSearchTool()")  -> appended to tools as-is
#   ("fn", "read_file")            -> a runtime function tool
#   ("handoff", None)              -> handled via handoffs, not tools
#   ("drop", None)                 -> intentionally not represented
CAP_REALISATION = {
    "files.read":   [("fn", "read_file")],
    "files.search": [("fn", "grep_search"), ("fn", "glob_search")],
    "files.write":  [("fn", "write_file")],
    "files.edit":   [("fn", "edit_file")],
    "shell.exec":   [("fn", "run_shell")],
    "web.search":   [("hosted", "WebSearchTool()")],
    "web.fetch":    [("fn", "fetch_url")],
    "planning":     [("drop", None)],
    "orchestrate":  [("handoff", None)],
}

# default model IDs per tier — placeholders; the buyer sets these once.
MODEL_TIERS = {
    "fast": "MODEL_FAST",
    "balanced": "MODEL_BALANCED",
    "deep": "MODEL_DEEP",
}


def split_neutral(text: str):
    parts = text.split("---\n")
    return yaml.safe_load(parts[1]), "---\n".join(parts[2:]).rstrip()


def py_ident(name: str) -> str:
    ident = re.sub(r"\W", "_", name)
    if ident and ident[0].isdigit():
        ident = "_" + ident
    if keyword.iskeyword(ident):
        ident += "_"
    return ident


# --- static files emitted verbatim ------------------------------------------

RUNTIME_PY = '''\
"""
runtime.py — thin reference implementations of the neutral capability verbs that
the OpenAI Agents SDK does not host. Keep this minimal; `run_shell` is the main
security surface — sandbox it or swap in your own before production use.
"""
from __future__ import annotations

import subprocess
import urllib.request
from pathlib import Path

from agents import function_tool


@function_tool
def read_file(path: str) -> str:
    """Read a UTF-8 text file and return its contents."""
    return Path(path).read_text(encoding="utf-8")


@function_tool
def write_file(path: str, content: str) -> str:
    """Create or overwrite a UTF-8 text file."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"wrote {len(content)} bytes to {path}"


@function_tool
def edit_file(path: str, find: str, replace: str) -> str:
    """Replace the first occurrence of `find` with `replace` in a text file."""
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if find not in text:
        return f"no match for find-string in {path}"
    p.write_text(text.replace(find, replace, 1), encoding="utf-8")
    return f"edited {path}"


@function_tool
def glob_search(pattern: str, root: str = ".") -> list[str]:
    """Return file paths under `root` matching a glob pattern."""
    return [str(p) for p in Path(root).rglob(pattern) if p.is_file()]


@function_tool
def grep_search(pattern: str, root: str = ".") -> list[str]:
    """Return 'path:line: text' for lines matching `pattern` under `root`."""
    import re as _re
    rx = _re.compile(pattern)
    hits: list[str] = []
    for p in Path(root).rglob("*"):
        if not p.is_file():
            continue
        try:
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if rx.search(line):
                    hits.append(f"{p}:{i}: {line.strip()}")
        except (UnicodeDecodeError, OSError):
            continue
    return hits


@function_tool
def fetch_url(url: str, timeout: int = 30) -> str:
    """Fetch a URL and return the response body as text."""
    with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310
        return r.read().decode("utf-8", errors="replace")


@function_tool
def run_shell(command: str, timeout: int = 60) -> str:
    """Run a shell command and return combined stdout/stderr.

    SECURITY: reference implementation only. Sandbox this (container, seccomp,
    restricted user) or replace it before any untrusted use.
    """
    proc = subprocess.run(  # noqa: S602
        command, shell=True, capture_output=True, text=True, timeout=timeout
    )
    return (proc.stdout or "") + (proc.stderr or "")
'''

README_MD = '''\
# B2B Agents — OpenAI Agents SDK build

Generated from the neutral agent library by `scripts/adapter_sdk.py`. Do not edit
by hand; edit the neutral sources and recompile.

## Install

    pip install openai-agents

## Set your models

`agents.py` references three tier placeholders. Set them to your provider's model
IDs (a fast chat model, a balanced model, and a reasoning model):

    export MODEL_FAST=...        # small/fast
    export MODEL_BALANCED=...    # default
    export MODEL_DEEP=...        # reasoning model (used for `deep` agents)

`deep` agents also request `reasoning_effort="high"` via `ModelSettings`.

## Use

    from agents import Runner
    from agents_pkg.agents import REGISTRY

    agent = REGISTRY["backend-architect"]
    result = Runner.run_sync(agent, "Design a multi-tenant API for ...")
    print(result.final_output)

## Notes

* `run_shell` in `runtime.py` is a reference implementation — sandbox it.
* Orchestrators hand off to every specialist by default; narrow `handoffs` per
  orchestrator if you want tighter routing.
* `INPUT_SCHEMAS` documents the structured input each agent expects; the SDK
  itself takes the input as the run message.
'''


def realise_caps(caps: list[str]):
    """Return (tool_exprs, is_orchestrator, warnings)."""
    tools: list[str] = []
    is_orch = False
    warnings: list[str] = []
    for cap in caps or []:
        plan = CAP_REALISATION.get(cap)
        if plan is None:
            warnings.append(f"unknown capability {cap!r} dropped")
            continue
        for kind, expr in plan:
            if kind == "fn":
                tools.append(expr)
            elif kind == "hosted":
                tools.append(expr)
            elif kind == "handoff":
                is_orch = True
            # drop -> nothing
    return tools, is_orch, warnings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="neutral")
    ap.add_argument("--out", default="dist/sdk")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    src = Path(args.src).resolve()
    out = Path(args.out).resolve()

    specialists: list[dict] = []
    orchestrators: list[dict] = []
    input_schemas: dict[str, dict] = {}
    warnings: list[tuple[str, list[str]]] = []

    for path in sorted(src.rglob("*.agent.yaml")):
        rel = path.relative_to(src)
        fm, body = split_neutral(path.read_text(encoding="utf-8"))
        tools, is_orch, w = realise_caps(fm.get("capabilities", []))
        if fm.get("role") == "orchestrator":
            is_orch = True
        rec = {
            "name": fm["name"],
            "var": py_ident(fm["name"]),
            "prompt_rel": str(rel.with_suffix("").with_suffix(".md")),
            "model_tier": fm.get("reasoning", "balanced"),
            "tools": tools,
            "body": body,
        }
        if fm["name"] != rec["var"]:
            w.append(f"name {fm['name']!r} sanitised to identifier {rec['var']!r}")
        if "input_schema" in fm:
            input_schemas[fm["name"]] = fm["input_schema"]
        (orchestrators if is_orch else specialists).append(rec)
        if w:
            warnings.append((str(rel), w))

    # ---- emit agents.py ----
    L: list[str] = []
    L.append('"""Generated by scripts/adapter_sdk.py — do not edit by hand."""')
    L.append("import os")
    L.append("from pathlib import Path")
    L.append("from agents import Agent, ModelSettings, WebSearchTool")
    L.append("from .runtime import (")
    L.append("    read_file, write_file, edit_file, glob_search,")
    L.append("    grep_search, fetch_url, run_shell,")
    L.append(")")
    L.append("")
    L.append("_PROMPTS = Path(__file__).parent / \"prompts\"")
    L.append("def _p(rel: str) -> str:")
    L.append("    return (_PROMPTS / rel).read_text(encoding=\"utf-8\")")
    L.append("")
    L.append("MODELS = {")
    for tier, env in MODEL_TIERS.items():
        L.append(f"    {tier!r}: os.environ.get({env!r}, {env!r}),")
    L.append("}")
    L.append("")
    L.append("def _settings(tier: str) -> ModelSettings:")
    L.append("    if tier == \"deep\":")
    L.append("        return ModelSettings(reasoning={\"effort\": \"high\"})")
    L.append("    return ModelSettings()")
    L.append("")

    def emit_agent(rec, handoffs_expr=None):
        tools_expr = ", ".join(rec["tools"])
        L.append(f"{rec['var']} = Agent(")
        L.append(f"    name={rec['name']!r},")
        L.append(f"    instructions=_p({rec['prompt_rel']!r}),")
        L.append(f"    model=MODELS[{rec['model_tier']!r}],")
        L.append(f"    model_settings=_settings({rec['model_tier']!r}),")
        if tools_expr:
            L.append(f"    tools=[{tools_expr}],")
        if handoffs_expr:
            L.append(f"    handoffs={handoffs_expr},")
        L.append(")")
        L.append("")

    L.append("# ---- specialists ----")
    for rec in specialists:
        emit_agent(rec)

    L.append("SPECIALISTS = [")
    for rec in specialists:
        L.append(f"    {rec['var']},")
    L.append("]")
    L.append("")

    L.append("# ---- orchestrators (handoffs default to all specialists) ----")
    for rec in orchestrators:
        emit_agent(rec, handoffs_expr="SPECIALISTS")

    L.append("REGISTRY = {a.name: a for a in SPECIALISTS + [")
    for rec in orchestrators:
        L.append(f"    {rec['var']},")
    L.append("]}")
    L.append("")

    # INPUT_SCHEMAS
    L.append("INPUT_SCHEMAS = " + repr(input_schemas))
    L.append("")
    agents_py = "\n".join(L)

    # ---- write ----
    n = len(specialists) + len(orchestrators)
    if not args.dry_run:
        out.mkdir(parents=True, exist_ok=True)
        (out / "__init__.py").write_text("", encoding="utf-8")
        (out / "runtime.py").write_text(RUNTIME_PY, encoding="utf-8")
        (out / "README.md").write_text(README_MD, encoding="utf-8")
        (out / "agents.py").write_text(agents_py, encoding="utf-8")
        for rec in specialists + orchestrators:
            dest = out / "prompts" / rec["prompt_rel"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(rec["body"] + "\n", encoding="utf-8")

    print(f"Compiled {n} agents -> {out}")
    print(f"  specialists: {len(specialists)}  orchestrators: {len(orchestrators)}"
          f"  input_schemas: {len(input_schemas)}")
    for rel, w in warnings:
        print(f"  ! {rel}: {'; '.join(w)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
