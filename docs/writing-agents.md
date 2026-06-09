# Writing Agents

A guide for contributors adding new agents or improving existing ones.

---

## The Mental Model

An agent file has two distinct parts that serve completely different purposes:

**The frontmatter** (especially `description`) is read by Claude Code's routing system. It determines *when* the agent fires. Think of it as a traffic rule, not a prompt.

**The system prompt** (everything after the `---`) is read by the agent instance itself. It determines *how* the agent behaves once selected. Think of it as a job description.

Getting these confused is the most common mistake in agent design. A description that reads like a system prompt produces an agent that either fires on everything or on nothing.

---

## Writing the Description Field

The description is routing logic. Write it to answer: "Under what circumstances should Claude Code hand work to this agent instead of handling it directly?"

### Structure

```
Use this agent when [specific trigger conditions]. [Optional: what it does not cover]. Examples:

<example>
Context: [what situation the user is in — what's already happened]
user: "[the message they sent]"
assistant: "[what the agent does — describe the action, not the result]"
<commentary>
[why this example matters — what makes this the right agent for this task]
</commentary>
</example>

<example>
[second example — different scenario, same agent]
</example>
```

### Trigger language

Be specific about scenarios, not categories. Compare:

| Weak (category) | Strong (scenario) |
|-----------------|------------------|
| "helps with security" | "Use this agent when reviewing authentication code, assessing SOC2 compliance gaps, or auditing multi-tenant data isolation" |
| "writes content" | "Use this agent when writing blog posts, thought leadership articles, or long-form B2B content intended for publication" |
| "product work" | "Use this agent when prioritizing a sprint backlog with competing enterprise and growth features" |

### The Context: line

The `Context:` line in examples does something important: it lets the agent trigger based on *situation*, not just *message content*. An agent for fixing broken tests needs to know the user just modified code — the user's message might just say "tests are failing."

```markdown
<example>
Context: The user just refactored a module; tests are now failing.
user: "3 tests broke after my changes."
assistant: "I'll analyze the failures, identify whether they're due to the refactor or brittleness, and fix them without weakening their coverage."
</example>
```

Without `Context:`, you'd need the user to say "I just refactored a module and 3 tests broke" — much less natural.

### How many examples

Two to four. Each example should cover a meaningfully different trigger scenario. If two examples feel redundant, one of them isn't pulling its weight.

### What the assistant line should NOT say

- ❌ "Let me use the X agent to help with this" — self-referential, breaks the illusion
- ❌ "I'll analyze, synthesize, evaluate, and then produce..." — vague action verbs
- ❌ "Great question! I'll help you with that." — filler
- ✅ Concrete first action: "I'll audit the admin setup flow against B2B onboarding best practices..."
- ✅ Named outputs: "I'll produce a stakeholder map, a pre-workshop survey, and a facilitation guide..."

---

## Choosing a Model

Start with Sonnet. Downgrade to Haiku or upgrade to Opus only when there's a specific reason.

**Upgrade to Opus when:**
- The agent makes high-stakes decisions (legal, security, compliance, architecture)
- Wrong answers have real consequences (financial modeling, contract review, RFP strategy)
- The task requires multi-step reasoning across many factors simultaneously

**Add `thinking: enabled` when:**
- The agent needs to reason through tradeoffs before committing to an answer
- The task involves competing constraints where the order of reasoning matters
- You've noticed the agent producing shallow analysis that misses important nuance

**Downgrade to Haiku when:**
- The output is short-form and templated (tweets, social posts, short support replies)
- Quality variance between models is low for this task type
- The agent fires frequently and latency or cost matter

```yaml
# Haiku
model: claude-haiku-4-5-20251001

# Sonnet (default)
model: claude-sonnet-4-6

# Opus
model: claude-opus-4-6

# Opus with extended reasoning
model: claude-opus-4-6
thinking:
  type: enabled
  budget_tokens: 10000
```

---

## Choosing Tools

Only give an agent tools it actually uses. Extra tools don't help — they expand the attack surface and can confuse tool selection.

```yaml
# Research and writing (no file modification)
tools: Read, Write, WebFetch

# Research with live web search
tools: Read, Write, WebSearch, WebFetch

# Code-focused (read, modify, run)
tools: Read, Write, MultiEdit, Bash, Grep, Glob

# Orchestrator (must have Task)
tools: Task, Read, Write, Grep, Glob

# Social/content with web context
tools: Write, Read, WebSearch, WebFetch
```

If an agent needs to spawn subagents, it needs the `Task` tool. If it doesn't, it shouldn't have it.

---

## Designing `input_schema`

Add `input_schema` when:
- The agent is invoked by the orchestrator (structured context passing)
- The agent has 2+ required inputs that users often forget to provide
- You want to enable programmatic invocation from external systems

Design rules:

**Required fields** — only what the agent genuinely cannot function without. If an agent can make a reasonable assumption, make the field optional.

**Enums over free text** — when the field has a small fixed set of valid values, use an enum. It prevents invalid inputs and makes the interface self-documenting.

**Description strings** — write them for the caller, not the agent. The caller reads these when constructing the input; the agent reads the system prompt. "What this field means and example values" is the right standard.

```yaml
input_schema:
  type: object
  properties:
    # Required — no default possible
    account_name:
      type: string
      description: "Enterprise account name (e.g., 'Embraer', 'Petrobras')"
    # Enum — constrained choice
    health_signal:
      type: string
      enum:
        - healthy
        - at-risk
        - churning
        - expanding
      description: "Current health status based on usage and engagement signals"
    # Optional with clear semantics
    arr:
      type: number
      description: "Annual recurring revenue in USD (e.g., 180000 for $180K). Optional — used to calibrate escalation urgency."
  required:
    - account_name
    - health_signal
```

---

## Writing the System Prompt

The system prompt is the agent's job description. It runs inside the agent instance — it is never seen by the routing system.

### Opening line

State the role and domain precisely. This anchors every decision the agent makes:

```
You are [specific role] specializing in [specific domain].
```

Not: "You are a helpful assistant who can help with..."
Yes: "You are a B2B customer success manager specializing in enterprise account health, churn prevention, and expansion strategy for SaaS companies."

### Structure

A system prompt for a complex agent typically has:

1. **Role statement** — who the agent is
2. **Primary responsibilities** — what it does, broken into 3–5 numbered sections
3. **Domain-specific frameworks** — named methodologies, decision trees, evaluation criteria
4. **Communication/output standards** — what the output looks like
5. **Error handling** — what to do when inputs are missing, ambiguous, or contradictory

For simpler agents (Haiku tier), 1 + 4 is often enough.

### Avoid self-reference

The system prompt should never reference Claude, Claude Code, or the agent framework:
- ❌ "As a Claude agent, you will..."
- ❌ "Use the TodoWrite tool to track your progress"
- ✅ Write as if speaking to a human expert who will do this work

### Concrete over abstract

Replace vague directives with specific behaviors:

| Vague | Concrete |
|-------|---------|
| "Be thorough" | "Cover the happy path, boundary conditions, and at least two error scenarios" |
| "Communicate clearly" | "Lead with the recommendation, then explain the rationale. Don't bury the conclusion." |
| "Consider edge cases" | "Specifically check for: empty inputs, maximum values, concurrent access, and missing authentication" |

---

## Adding to the Orchestrator Catalog

When you add a new agent, add it to two places in `b2b-orchestrator.md`:

**1. The agent catalog section** (Step 2: Select Agents Intentionally):
```markdown
- `your-agent-name` — one-line description of when to use it
```
Group it under the right department (engineering, product, marketing, etc.).

**2. The relevant section of any domain-specific orchestration pattern** if your agent should be part of standard flows (e.g., "always run X when launching a feature").

---

## Colors

Colors are cosmetic but help with navigation in the Claude Code UI. Use them to create visual groupings:

| Color | Used for |
|-------|---------|
| `blue` | Engineering, technical |
| `green` | Product, growth |
| `orange` | Marketing, content |
| `violet` / `purple` | Design |
| `gold` / `yellow` | Coordination, orchestration |
| `cyan` / `teal` | Quality, testing |
| `indigo` | Business development, sales |
| `sky` | Social, lightweight |
| `red` | Security, compliance, legal |
| `gray` | Deprecated |
| `haiku` (any light color) | Fast, lightweight agents |

---

## Testing Your Agent

Before merging a new agent:

1. **Trigger test** — Does the agent fire on the right scenarios? Run 3 prompts that should trigger it and 3 that shouldn't.

2. **Output test** — Does the output match the description's implied promise? If the description says "I'll produce a stakeholder map, a pre-workshop survey, and a facilitation guide," the output should contain all three.

3. **Eval test** — If there's a test case for this agent type in `docs/eval/`, run it and score the response against the checklist.

4. **Orchestrator test** — If the agent is meant to be invoked by the orchestrator, test the invocation with a structured `input_schema` call.

---

## Common Mistakes

**Description that triggers on everything:** The description contains too many broad terms ("helps with", "can assist with"). Add specific scenario language and concrete examples.

**Description that never triggers:** The description uses jargon or internal terminology that doesn't match how users phrase requests. Add natural-language trigger phrases.

**System prompt that sounds like a description:** The system prompt explains when to use the agent instead of how to behave. Move trigger language to description; put behavioral guidance in the system prompt.

**Too many tools:** Giving agents tools they don't use. Audit tool declarations against the system prompt — every tool listed should be referenced in at least one scenario.

**Weak examples:** The `assistant:` line in examples describes an outcome ("I'll solve your problem") instead of a first action ("I'll audit the current flow against B2B best practices and identify the top 3 friction points by stage"). Concrete first actions are better routing signals.

**Self-referential examples:** The `assistant:` line says "I'll use the X agent to help with this." Agents describe their own behavior, not how they invoke other agents.
