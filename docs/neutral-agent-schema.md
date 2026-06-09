# Neutral Agent Schema

A platform-neutral way to define b2b-agents once and compile them to any target — Claude
Code, the OpenAI Agents SDK, a Custom GPT, and anything with similar architecture.

This is a design spec, not yet an implementation. It defines the neutral format, the three
adapter "buckets," and shows one real agent converted and emitted to each target.

---

## Why

Today an agent is a Markdown file whose frontmatter is Claude-specific: `model:
claude-opus-4-6`, `thinking:`, `tools: Task, Read, ...`. The *body* — the persona, domain
knowledge, and examples — is fully portable; the *wrapper* is not.

The product is the library plus the compiler. Adapters are distribution. So the goal is a
strict separation: a neutral source of truth that knows nothing about any vendor, and thin
adapters that bind it to a platform.

```
neutral agent (.agent.yaml + body)
        │
        ▼
   ┌──────────┐   compiles to
   │ compiler │ ───────────────► claude  (.md + frontmatter)
   └──────────┘ ───────────────► sdk     (Python Agent(...))
                ───────────────► gpt     (instructions blob + Actions)
```

---

## The three buckets

Adapters target **capability tiers**, not vendors. Every platform we care about collapses
into one of three buckets, and a single adapter covers the whole bucket.

| Bucket | Capability | Example platforms | Orchestration |
|--------|-----------|-------------------|---------------|
| `claude` | Code-orchestrated, native subagents | Claude Code | Native (`Task`) |
| `sdk` | Code-orchestrated, multi-agent framework | OpenAI Agents SDK, LangGraph, CrewAI | Handoffs / agents-as-tools |
| `gpt` | Single-agent, instructions-only | Custom GPTs, Gemini Gems, most no-code builders | None — degrades gracefully |

`claude` and `sdk` are full-fidelity. `gpt` is the widest market and the lossiest — the
compiler must degrade explicitly and warn, never silently drop capability.

---

## Neutral schema

A neutral agent is a YAML front block plus a Markdown body. Nothing in it names a model,
a tool, or a runtime.

```yaml
name: backend-architect
summary: Designs B2B APIs, multi-tenant databases, and scalable enterprise backends.
triggers: >
  Use when designing B2B APIs, building enterprise server-side logic, implementing
  multi-tenant databases, or architecting scalable business backend systems.
role: specialist            # specialist | orchestrator
reasoning: deep             # fast | balanced | deep
capabilities:               # neutral grants, not tool names (fine-grained, namespaced)
  - files.read
  - files.search
  - files.write
  - files.edit
  - shell.exec
display:
  color: purple             # cosmetic; honored only where supported
examples:                   # structured, not embedded in the description string
  - context: Designing a new API
    user: "We need APIs for our B2B onboarding platform's company management features"
    assistant: "I'll design enterprise-grade APIs with multi-tenancy, RBAC, and audit logging."
    note: B2B API design requires enterprise security and multi-tenant considerations.
input_schema:               # optional; standard JSON Schema, portable verbatim
  type: object
  properties: { ... }
  required: [ ... ]
---
You are a backend architect specializing in enterprise B2B systems...
(system prompt body — portable, contains no platform references)
```

### Field reference

| Field | Required | Purpose | Notes |
|-------|----------|---------|-------|
| `name` | yes | Stable identifier | Passes through to every target |
| `summary` | yes | One-line what-it-does | Used where a short description is needed |
| `triggers` | yes | When to invoke | Becomes the selection/routing text |
| `role` | yes | `specialist` or `orchestrator` | Drives orchestration emission |
| `reasoning` | yes | `fast` / `balanced` / `deep` | Abstracts model + thinking budget |
| `capabilities` | no | Neutral capability grants | Mapped per bucket (table below) |
| `display.color` | no | Cosmetic tag | Claude-only; ignored elsewhere |
| `examples` | no | Few-shot dialogue | Rendered differently per bucket |
| `input_schema` | no | Structured input contract | JSON Schema, portable as-is |
| *(body)* | yes | The system prompt | Must contain **no** tool or model names |

### The single hard rule

Nothing platform-specific may leak into the source. The moment a body says "use the Task
tool" or "I'm Opus," portability breaks. If an agent needs a capability, it declares it in
`capabilities` and refers to it generically ("delegate to a security specialist", not "call
the enterprise-security-reviewer subagent via Task").

---

## Mapping: reasoning tier

Derived from the current repo — 3 models and an optional `thinking` block collapse to three
tiers.

| Neutral | `claude` | `sdk` | `gpt` |
|---------|----------|-------|-------|
| `fast` | `claude-haiku-4-5` | fast chat model | builder model set to fast |
| `balanced` | `claude-sonnet-4-6` | balanced model | default model |
| `deep` | `claude-opus-4-6` + `thinking: {enabled, 10000}` | reasoning model, `reasoning_effort: high` | reasoning model — **manual** in builder + warn |

`gpt` can't set reasoning declaratively, so `deep` on a `gpt` target emits a warning telling
the builder which model to pick by hand.

## Mapping: capabilities → tools

The vocabulary is **fine-grained**: one verb per distinct tool, so an adapter can bind, drop,
or warn on each precisely. Verbs are namespaced (`files.*`, `web.*`) so future targets can
grant a whole namespace or a single verb.

| Neutral capability | Source tool | `claude` | `sdk` | `gpt` |
|--------------------|-------------|----------|-------|-------|
| `files.read` | `Read` | `Read` | `read_file` fn | Knowledge files (not live FS) |
| `files.search` | `Glob`, `Grep` | `Glob, Grep` | `grep`/`glob` fns / `FileSearchTool` | — (warn: no FS search) |
| `files.write` | `Write` | `Write` | `write_file` fn | — (warn: no write surface) |
| `files.edit` | `MultiEdit` | `MultiEdit` | `edit_file` fn | — (warn) |
| `shell.exec` | `Bash` | `Bash` | `CodeInterpreterTool` / `run_shell` fn | Code Interpreter |
| `web.search` | `WebSearch` | `WebSearch` | `WebSearchTool` (hosted) | Web browsing |
| `web.fetch` | `WebFetch` | `WebFetch` | `fetch_url` fn | Web browsing |
| `planning` | `TodoWrite` | `TodoWrite` | built into run loop (drop) | drop |
| `orchestrate` | `Task` | `Task` | `handoffs=[...]` / agents-as-tools | **flatten + warn** |

When a capability has no target equivalent (e.g. `files.write` on `gpt`), the adapter omits
it and records a warning in the build report rather than failing.

Verbs marked "fn" on `sdk` are the ones the bundled runtime must implement (see Decision 3);
`web.search` and `CodeInterpreterTool` are hosted by the SDK and need no shipped code.

## Mapping: orchestration (`role` + `orchestrate`)

This is the deepest fork and the reason buckets exist.

- **`claude`** — orchestrator keeps `Task` and delegates to named subagents at runtime.
- **`sdk`** — orchestrator emits `handoffs=[specialist_a, specialist_b]` (or specialists as
  tools), the SDK's native multi-agent pattern.
- **`gpt`** — no multi-agent. The compiler **flattens**: it inlines a condensed brief of
  each referenced specialist into the orchestrator's instructions, producing one capable
  single agent, and emits a warning: *"multi-agent handoffs collapsed into a single agent;
  N specialists inlined."* Capability is degraded, not dropped, and the loss is visible.

## Mapping: examples

| Bucket | How examples render |
|--------|---------------------|
| `claude` | Re-embedded as `<example>` blocks inside the `description` (current convention) |
| `sdk` | Omitted from the prompt; optionally emitted as eval fixtures |
| `gpt` | Rendered as an "Example interactions" section in the instructions |

---

## Worked example: `backend-architect`

Neutral source is the YAML shown above (`reasoning: deep`, capabilities `files.read`,
`files.search`, `files.write`, `files.edit`, `shell.exec`). Here is what each adapter emits.

### → `claude` (Markdown + frontmatter)

```markdown
---
name: backend-architect
description: |
  Use when designing B2B APIs, building enterprise server-side logic... Examples:
  <example>
  Context: Designing a new API
  user: "We need APIs for our B2B onboarding platform's company management features"
  assistant: "I'll design enterprise-grade APIs with multi-tenancy, RBAC, and audit logging."
  <commentary>B2B API design requires enterprise security and multi-tenant considerations.</commentary>
  </example>
color: purple
model: claude-opus-4-6
thinking:
  type: enabled
  budget_tokens: 10000
tools: Write, Read, MultiEdit, Bash, Grep
---
You are a backend architect specializing in enterprise B2B systems...
```

### → `sdk` (OpenAI Agents SDK, Python)

```python
backend_architect = Agent(
    name="backend-architect",
    instructions=BACKEND_ARCHITECT_PROMPT,   # the portable body
    model="<reasoning-model>",
    model_settings=ModelSettings(reasoning={"effort": "high"}),
    tools=[read_file, grep, write_file, edit_file, run_shell],  # runtime fns per capabilities
)
```

### → `gpt` (Custom GPT instructions blob)

```
# backend-architect
Use when designing B2B APIs, building enterprise server-side logic...

[full system prompt body]

## Example interactions
**Designing a new API**
User: We need APIs for our B2B onboarding platform's company management features
Assistant: I'll design enterprise-grade APIs with multi-tenancy, RBAC, and audit logging.

## Setup notes (build report)
- reasoning: deep → select a reasoning-capable model manually in the builder.
- capability files.write has no Custom GPT equivalent — omitted.
- Enable Code Interpreter (shell) and Web Browsing (web).
```

The same flow applies to `sprint-prioritizer` (carries `input_schema`, which passes through
verbatim on `claude`/`sdk` and folds into the instructions on `gpt`) and to
`b2b-orchestrator` (`role: orchestrator`, which triggers the orchestration fork above).

---

## What the compiler does

The target is **not** a manual flag — `company-builder` already runs a structured intake, so
it asks the buyer's stack and derives the target from the answer:

```
company-builder intake
  └─ "What platform will you run these agents on?"
        Claude Code / Cursor / Copilot      → target: claude
        OpenAI Agents SDK / LangGraph / CrewAI → target: sdk
        Custom GPT / Gemini Gem / no-code    → target: gpt
  └─ generates company-specific neutral agents
  └─ compiles them to the derived target(s)   # multi-target allowed
```

Each compile: parse neutral agents → apply the bucket adapter → emit target files → write a
**build report** listing every degradation and warning, so a buyer on a limited platform
knows exactly what they gave up. A company on multiple stacks can emit multiple targets from
the one neutral source.

## Resolved decisions

1. **Target selection — at intake, by stack.** `company-builder` asks the buyer's platform
   and deploys to the matching bucket(s) automatically. No `--target` flag for end users; the
   stack answer drives it. Multi-target output is supported for mixed environments.
2. **Capability vocabulary — fine-grained.** One verb per tool, namespaced
   (`files.read/search/write/edit`, `shell.exec`, `web.search/fetch`, `planning`,
   `orchestrate`), so adapters bind, drop, or warn on each precisely. See the mapping table.
3. **`sdk` runtime — thin reference library, not a heavyweight bundle.** The repo is ~120
   agents / ~600KB of Markdown — small, and the runtime scales with *capability count*, not
   agent count. So one module of reference implementations for the `fn` verbs
   (`files.read/search/write/edit`, `web.fetch`, `shell.exec`) is all that ships — a few
   hundred lines. Hosted tools (`web.search`, Code Interpreter) need no code. `shell.exec`
   must be sandboxed and is the main security surface, so keep it minimal and swappable rather
   than comprehensive; advanced users can substitute their own tool functions.

### Still open

- **Migration path.** Hand-author new agents in neutral format, or write a one-time extractor
  that lifts the existing `.md` files into neutral YAML? Bodies lift cleanly; `description`
  and the embedded `<example>` blocks need parsing into `triggers` + structured `examples`.
  (Recommended next build.)
```
