# Architecture

How the b2b-agents system works, for developers building on or extending it.

---

## What a Sub-Agent Is

In Claude Code, a sub-agent is a Markdown file with a YAML frontmatter block followed by a system prompt. When Claude Code encounters a task that matches an agent's description, it spawns a new Claude instance running that agent's system prompt, with access only to the tools listed in that agent's frontmatter.

An agent file looks like this:

```markdown
---
name: my-agent
description: Use this agent when [trigger condition]. Examples: ...
color: blue
model: claude-sonnet-4-6
tools: Read, Write, Bash
---

You are a [role] specializing in [domain]...
```

That's the entire format. No framework, no configuration files, no runtime. The file IS the agent.

---

## How Agent Selection Works

The `description` field is routing logic, not a summary. Claude Code reads all available agent descriptions and uses them to decide which agent — if any — to delegate a task to.

This means the description field has two jobs:
1. **Trigger matching** — the words and phrases in the description are what Claude Code pattern-matches against incoming requests
2. **Expectation setting** — the `Examples:` block shows Claude Code what the agent will actually do, which helps it avoid false positives

A description that just says "helps with backend engineering" will fire unpredictably. A description that says "Use this agent when you need to design multi-tenant PostgreSQL schemas, implement SSO/SAML authentication, or architect scalable B2B APIs" fires on the right tasks.

The examples block uses a specific structure:

```markdown
<example>
Context: [what situation the user is in]
user: "[the message they sent]"
assistant: "[what the agent does — no self-reference, no 'I'll use the X agent']"
<commentary>
[why this example matters — what makes this agent the right choice here]
</commentary>
</example>
```

The `Context:` line is critical. It frames what's already happened before the user message — which lets the agent trigger on situations, not just keywords.

---

## Frontmatter Reference

| Field | Required | Values | Effect |
|-------|----------|--------|--------|
| `name` | Yes | kebab-case string | Agent identifier; shown in Claude Code UI |
| `description` | Yes | Free text with `Examples:` block | **Routing logic** — determines when this agent is selected |
| `model` | Yes | `claude-opus-4-6`, `claude-sonnet-4-6`, `claude-haiku-4-5-20251001` | Which model runs this agent |
| `tools` | Yes | Comma-separated tool names | Which tools the agent can use |
| `color` | No | Any CSS color name | Visual indicator in Claude Code UI |
| `thinking` | No | See below | Enables extended reasoning before responding |
| `input_schema` | No | JSON Schema (in YAML) | Enables structured programmatic invocation |

### `thinking` block

```yaml
thinking:
  type: enabled
  budget_tokens: 10000
```

When enabled, the agent reasons through the problem internally before producing output. The `budget_tokens` value sets the maximum tokens used for reasoning (this counts against context but not output). Use for agents making high-stakes decisions (security assessments, architecture design, legal review, complex pricing). Expect 10–30% longer response times.

### `input_schema` block

```yaml
input_schema:
  type: object
  properties:
    field_name:
      type: string
      description: "What this field means"
    enum_field:
      type: string
      enum: [option-a, option-b, option-c]
      description: "Constrained choice"
    array_field:
      type: array
      items:
        type: string
      description: "List of items"
  required:
    - field_name
```

When defined, this allows agents to receive structured JSON input — either from the orchestrator via the `Task` tool, or from external systems calling the agent programmatically. Agents without `input_schema` accept only natural language input.

---

## The Orchestration Pattern

`b2b-orchestrator.md` coordinates multi-domain tasks using the `Task` tool. The Task tool spawns a subagent as a background process, runs it with a specific prompt and context, and returns its output.

```
b2b-orchestrator
    ├── Task → enterprise-security-reviewer (parallel)
    ├── Task → devops-automator (parallel)
    ├── Task → content-creator (parallel)
    └── synthesize outputs → unified deliverable
```

The orchestrator's value is in three things:
1. **Decomposition** — breaking a multi-domain task into well-scoped subproblems
2. **Context passing** — giving each subagent exactly the context it needs (not the full problem)
3. **Synthesis** — integrating outputs into something coherent, resolving conflicts between agents

**Parallel vs. sequential execution:**
- Parallel: tasks with no dependency on each other (security review + marketing copy)
- Sequential: tasks where output A feeds input B (architecture design → implementation)

**What the orchestrator passes to each subagent via Task:**
- The specific sub-task (not the full original request)
- Relevant upstream context (decisions already made, constraints established)
- Expected output format
- Any constraints from other agents' work

---

## The White-Label Architecture

The repo is structured in three layers:

```
Layer 1: Horizontal agents (company-agnostic)
  engineering/, product/, marketing/, design/,
  project-management/, studio-operations/, testing/, bonus/

Layer 2: Business-development templates (company-aware)
  company/  ← placeholder-based templates

Layer 3: Company instance (generated)
  [your-company]/  ← filled-in templates for a specific org
```

`company-builder.md` is the agent that moves work from Layer 2 to Layer 3. It runs an intake interview, fills in all `[PLACEHOLDER]` values, generates the company folder, rewrites `CLAUDE.md`, and outputs an install script.

`space-industries/` is a committed example of what Layer 3 looks like for a DXP consulting firm. It shows the expected output of running `company-builder` for that company profile.

`CLAUDE.md` is generated by `company-builder` and provides persistent project context. Every Claude Code session in this directory reads `CLAUDE.md` automatically — it's how all agents know which company they're working for, what the tech stack is, and what the deliverable standards are.

---

## Persistent Context via CLAUDE.md

Claude Code reads `CLAUDE.md` at the start of every session and injects its contents into context. This means you can write things once in `CLAUDE.md` and have them influence all 56 agents without modifying each agent's system prompt.

Appropriate for `CLAUDE.md`:
- Company identity and what you do
- Client profile and industry context
- Tech stack and platform expertise
- Business model and deal structure
- Deliverable conventions and standards
- Agent selection guidance for common tasks

Not appropriate for `CLAUDE.md` (already in agent prompts):
- Domain-specific technical guidance
- Agent-specific decision frameworks
- Tool usage instructions

The rule: if it's relevant to every agent, put it in `CLAUDE.md`. If it's specific to one agent's domain, put it in that agent's system prompt.

---

## Tool Access Model

Each agent declares exactly which tools it can use. This is both a capability gate and a signal to users about what the agent will do.

Common tool combinations:

| Combination | Typical agent type |
|------------|-------------------|
| `Read, Write, Bash, Grep, Glob` | Code-focused agents that modify files |
| `Read, Write, WebFetch` | Research and document-writing agents |
| `Read, Write, WebSearch, WebFetch` | Market research, trend analysis |
| `Task, Read, Write, Grep, Glob` | Orchestrator (Task tool required for spawning subagents) |
| `Write, Read, WebSearch, WebFetch` | Social media and content agents |

The `Task` tool is what enables orchestration. Only the `b2b-orchestrator` has it by default. If you build a custom orchestrator for a specific domain, give it the `Task` tool.

---

## Model Selection Rationale

| When to use | Model |
|------------|-------|
| Simple, fast, high-volume tasks (social posts, support responses, quick formatting) | `claude-haiku-4-5-20251001` |
| Most engineering, product, design, writing tasks | `claude-sonnet-4-6` |
| Tasks requiring deep multi-step reasoning, high-stakes decisions, complex analysis | `claude-opus-4-6` |

Opus with `thinking: enabled` is the highest-capability configuration. Reserve it for agents where the quality of reasoning directly affects business outcomes — legal review, security assessment, RFP strategy, architectural decisions.

Cost and latency both increase significantly from Haiku → Sonnet → Opus + thinking. Route accordingly.

---

## Eval Framework

`docs/eval/` contains test prompts and expected behavior checklists per agent category. The eval files are not agents — they don't have frontmatter and cannot be invoked.

To evaluate an agent:
1. Open `docs/eval/[category].md`
2. Find a test case for the agent you're evaluating
3. Run the test prompt in a Claude Code session with that agent loaded
4. Score the response against the expected behaviors checklist
5. Note any anti-patterns observed
6. Adjust the agent's system prompt where it falls short

The eval framework is most valuable after customization. Any time you modify an agent's system prompt or update `CLAUDE.md`, run the relevant evals to confirm quality didn't regress.
