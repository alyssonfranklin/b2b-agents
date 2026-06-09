# Multi-platform agent pipeline

Compile the b2b-agents library to any platform from a single source. The agent
`.md` files in this repo are the source of truth; this pipeline lifts them into a
platform-neutral format and compiles that out to each target.

See [`docs/neutral-agent-schema.md`](../docs/neutral-agent-schema.md) for the schema
and design rationale.

```
.md agents  ──(extract)──►  neutral/*.agent.yaml  ──(adapter)──►  dist/<target>/
                                                    ├─ claude  →  .md agents
                                                    ├─ sdk     →  OpenAI Agents SDK package
                                                    └─ gpt     →  single-agent instruction blobs
```

## Requirements

    pip install pyyaml --break-system-packages

## Scripts

| Script | Direction | Output |
|--------|-----------|--------|
| `extract_neutral.py` | `.md` → neutral | `neutral/*.agent.yaml` + `_conversion_report.md` |
| `adapter_claude.py` | neutral → `claude` | `dist/claude/*.md` (Claude Code agents) |
| `adapter_sdk.py` | neutral → `sdk` | `dist/sdk/` package (`agents.py`, `runtime.py`, `prompts/`) |
| `adapter_gpt.py` | neutral → `gpt` | `dist/gpt/*.gpt.md` blobs + `_build_report.md` |

Every script takes `--src`, `--out`, and `--dry-run`.

## Usage

Lift the current agents into neutral form, then compile to whichever targets you need:

```bash
python3 scripts/extract_neutral.py --src .       --out neutral
python3 scripts/adapter_claude.py  --src neutral --out dist/claude
python3 scripts/adapter_sdk.py     --src neutral --out dist/sdk
python3 scripts/adapter_gpt.py     --src neutral --out dist/gpt
```

`company-builder` runs this automatically — it asks which platform you run on during
intake and compiles to the matching target(s). Run the scripts directly only when
working on the pipeline itself.

## What each target produces

**`claude`** — Claude Code `.md` agents, full fidelity. Round-trips exactly:
`neutral → claude → neutral` is byte-identical, so the transform is lossless.

**`sdk`** — a runnable OpenAI Agents SDK package. Set your model IDs via
`MODEL_FAST` / `MODEL_BALANCED` / `MODEL_DEEP` (see `dist/sdk/README.md`). `deep`
agents request `reasoning_effort="high"`; orchestrators get `handoffs`. The bundled
`runtime.py` is a thin reference — **sandbox `run_shell` before production use.**

**`gpt`** — paste-ready single-agent instruction blobs for Custom GPTs / Gemini Gems.
This is the lossiest target: orchestrators are flattened into one agent and some
capabilities have no equivalent. `dist/gpt/_build_report.md` lists every degradation
and the manual setup each agent needs — read it before shipping.

## Mappings (summary)

| Neutral | `claude` | `sdk` | `gpt` |
|---------|----------|-------|-------|
| `reasoning: fast/balanced/deep` | haiku / sonnet / opus(+thinking) | model tier + `reasoning_effort` | manual model choice (warns on `deep`) |
| `files.*`, `web.fetch`, `shell.exec` | native tools | runtime function tools | Code Interpreter / Knowledge / warn |
| `web.search` | `WebSearch` | hosted `WebSearchTool` | Web Browsing |
| `orchestrate` (role: orchestrator) | `Task` | `handoffs` | flatten + warn |
| `examples` | `<example>` blocks | dropped (eval fixtures) | "Example interactions" section |
| `input_schema` | passthrough | `INPUT_SCHEMAS` doc | "Expected input" section |

Full table and per-field reference: [`docs/neutral-agent-schema.md`](../docs/neutral-agent-schema.md).

## Notes

- `neutral/` and `dist/` are generated and git-ignored. Rebuild them; don't edit by hand.
- To change an agent, edit its `.md` and re-run the pipeline.
- The extractor's `summary` field is the first sentence of the description — a
  starting point for human review, not final copy.
