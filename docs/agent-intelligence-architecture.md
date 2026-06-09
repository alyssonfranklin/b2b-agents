# Agent Intelligence Architecture

How to evolve b2b-agents from a reactive, stateless collection into an organization that learns, specializes, and improves over time.

---

## The Core Problem

The current architecture covers 56 domains with one agent each. It's wide. What it isn't is:

- **Persistent** — every session starts from zero. Agents don't remember past decisions, client history, or what worked last time.
- **Deep** — one `enterprise-security-reviewer` handles SOC2, GDPR, pen test analysis, and identity security. That's four specializations at average depth, not one at full depth.
- **Self-checking** — no agent reviews another's output before it reaches a human. Quality is the human's job.
- **Self-briefing** — agents receive only what the user gives them. They can't enrich their own context.

These four gaps map to four architectural patterns. Together they define what an organization-grade agent system looks like.

---

## The Four Patterns

```
┌─────────────────────────────────────────────────────┐
│              CONTEXT AMPLIFIERS                     │
│  Enrich context before the agent runs               │
├─────────────────────────────────────────────────────┤
│              WORKING AGENTS (current)               │
│  Do the task                                        │
├─────────────────────────────────────────────────────┤
│              QUALITY GATES                          │
│  Check output before it reaches humans              │
├─────────────────────────────────────────────────────┤
│              MEMORY LAYER                           │
│  Capture, store, and retrieve organizational        │
│  knowledge across all sessions                      │
└─────────────────────────────────────────────────────┘
```

Hierarchical Specialization is a horizontal concern — it restructures the Working Agents layer itself, making individual domains deeper.

---

## Pattern 1: Memory Layer

### What it does

Gives the organization a persistent brain. Agents read from it before working. The system writes to it after significant events. Over time, it accumulates intelligence that makes every agent in the system better.

### Why it matters

Without memory, each time you write a proposal for a client you're starting cold. With memory, the system knows the client refused a fixed-price model last year, that the CTO cares about integration risk, and that the competitor who lost this RFP last time led with price. That context changes what gets written.

### File structure

```
memory/
├── clients/
│   └── [client-slug].md        ← Per-client intelligence
├── competitive/
│   └── [competitor-slug].md    ← Competitor profiles and recent moves
├── patterns/
│   └── [pattern-name].md       ← Approved technical and delivery patterns
├── wins/
│   └── [YYYY-MM-deal-id].md    ← Won deal analysis
├── losses/
│   └── [YYYY-MM-deal-id].md    ← Lost deal analysis and lessons
└── retrospectives/
    └── [YYYY-MM-project-id].md ← Project delivery lessons
```

### Memory file format

Each memory file is Markdown with a standard frontmatter:

```markdown
---
type: client | competitive | pattern | win | loss | retrospective
entity: [client-name | competitor-name | pattern-name | deal-id | project-id]
updated: YYYY-MM-DD
confidence: high | medium | low
---

[structured content per type — see below]
```

### Per-type content schemas

**Client intelligence (`clients/[slug].md`)**
- Company overview (size, industry, decision-making style)
- Key stakeholders (names, roles, what they care about, what they've said)
- Past engagements (what we proposed, what was accepted/rejected, how delivery went)
- Known preferences and non-negotiables
- Relationship health and next opportunity signals

**Win analysis (`wins/[id].md`)**
- What we proposed
- What the client said swayed them
- Which arguments worked
- Which competitors we beat and what differentiated us
- Lessons to replicate

**Loss analysis (`losses/[id].md`)**
- What we proposed
- Who won and why (if known)
- What objections we couldn't overcome
- What we'd do differently
- Lessons to apply

**Delivery retrospective (`retrospectives/[id].md`)**
- What was planned vs. what was delivered
- What caused scope changes, delays, or cost overruns
- What went unexpectedly well
- Patterns to repeat, anti-patterns to avoid
- Client feedback summary

**Approved pattern (`patterns/[name].md`)**
- Problem it solves
- When to use it (and when not to)
- The pattern itself (architecture, methodology, approach)
- Reference implementations or past uses
- Known failure modes

### New agents for this pattern

**`intelligence/knowledge-keeper`**
Role: the memory layer's read/write interface. All other agents interact with memory through this agent.

Capabilities:
- Query memory for relevant entries by entity, type, or topic
- Write new entries after significant events
- Update existing entries with new information
- Surface conflicts (e.g., two entries that contradict each other)
- Summarize knowledge on a topic or entity

Tools: `Read, Write, Bash, Grep, Glob`
Model: `claude-sonnet-4-6`

**`intelligence/client-intelligence-agent`**
Role: deep client knowledge management. Builds and maintains per-client intelligence files. Queried before any client-facing work.

Capabilities:
- Intake new client information (from CRM notes, email summaries, meeting notes)
- Produce a pre-engagement briefing for any client
- Flag when client intelligence is stale or incomplete
- Identify patterns across similar clients

Tools: `Read, Write, WebFetch`
Model: `claude-sonnet-4-6`

**`intelligence/win-loss-analyst`**
Role: captures and analyzes deal outcomes to improve future proposals.

Capabilities:
- Structured intake after deal close (win or loss)
- Extract patterns across multiple deals
- Produce "what's working" summaries for the account team
- Feed insights back to `rfp-powerhouse` and `proposal-writer`

Tools: `Read, Write`
Model: `claude-sonnet-4-6`

**`intelligence/delivery-retrospective-agent`**
Role: captures project lessons and feeds them into delivery patterns.

Capabilities:
- Run structured retrospective interviews (async, via written prompts)
- Extract lessons from retrospective notes
- Update approved patterns based on delivery experience
- Flag recurring issues across projects

Tools: `Read, Write`
Model: `claude-sonnet-4-6`

### Integration with existing agents

The memory layer integrates passively — existing agents don't change. Integration happens at the orchestrator level:

Before client-facing work, the orchestrator calls `knowledge-keeper` → passes briefing to the working agent.

After significant events (deal close, project end), the orchestrator calls the relevant memory capture agent.

---

## Pattern 2: Hierarchical Specialization

### What it does

Restructures domain agents from flat (one per domain) to hierarchical (domain parent → sub-specialists). The parent agent owns the domain interface. Sub-specialist agents go deep on specific subtasks within that domain.

### Why it matters

A single `enterprise-security-reviewer` handling SOC2 compliance, GDPR data mapping, penetration test analysis, and identity security is four specializations at 60% depth. Two sub-specialists, each at 95% depth on their narrow domain, produce better outputs for complex tasks.

The flat structure optimizes for breadth. The hierarchical structure optimizes for depth where it matters most.

### Which agents warrant sub-specialization

Not all 56 agents need sub-specialists. The criterion: does this domain have clearly separable subtasks that each require deep expertise?

High-value candidates:

**Security**
```
enterprise-security-reviewer (parent, Task tool)
├── soc2-compliance-auditor
├── data-privacy-auditor       (GDPR/LGPD/CCPA deep specialist)
├── identity-security-reviewer (SSO, SAML, OAuth, JWT, RBAC)
└── infrastructure-security-reviewer (cloud posture, network, secrets)
```

**RFP / Proposals** (company folder agents)
```
rfp-powerhouse (parent, Task tool)
├── rfp-technical-writer
├── rfp-security-questionnaire-specialist
├── rfp-commercial-strategist
└── rfp-compliance-matrix-builder
```

**Backend Architecture**
```
backend-architect (parent, Task tool)
├── database-schema-specialist
├── api-contract-designer
├── multi-tenancy-specialist
└── event-architecture-specialist
```

**Legal**
```
legal-advisor (parent, Task tool)
├── contract-redliner          (marks up contracts with specific clause changes)
├── liability-analyzer         (focuses on indemnification, warranties, limitation)
└── data-processing-agreement-specialist
```

### Design rules for sub-specialists

1. **Sub-specialists must be useful standalone.** If a sub-specialist only works when called by its parent, it's too narrow. It should be invocable directly for focused tasks.

2. **Parents get the Task tool; sub-specialists don't.** Sub-specialists are leaf nodes — they do the work, they don't spawn further agents.

3. **Parent agents decompose, not summarize.** The parent's job is to route subtasks to the right specialist and synthesize outputs — not to redo their work.

4. **Sub-specialist descriptions must be precise.** Because they're narrow, their descriptions must be very specific about when to use them directly vs. letting the parent handle routing.

### New folder structure

```
engineering/
├── enterprise-security-reviewer.md    ← becomes parent (adds Task tool)
├── security/
│   ├── soc2-compliance-auditor.md
│   ├── data-privacy-auditor.md
│   ├── identity-security-reviewer.md
│   └── infrastructure-security-reviewer.md
├── backend-architect.md               ← becomes parent (adds Task tool)
├── architecture/
│   ├── database-schema-specialist.md
│   ├── api-contract-designer.md
│   ├── multi-tenancy-specialist.md
│   └── event-architecture-specialist.md
...
```

The parent agents remain the primary entry points. Sub-specialists are available for direct invocation when the task is precisely scoped.

---

## Pattern 3: Quality Gates

### What it does

Introduces reviewer agents that check outputs before they reach humans. Quality gates can be explicit (user invokes them) or wired into workflows (orchestrator always runs them before delivery).

### Why it matters

Currently, when `rfp-powerhouse` produces a 30-page RFP response, a human reviews it. With a `proposal-reviewer` in the workflow, many issues are caught and corrected before the human sees it — freeing human review time for judgment calls, not mechanical checks.

Quality gates also enforce consistency across multi-agent outputs. When three agents each write a section of a proposal, a `cross-document-consistency` gate ensures they all describe the same team, the same methodology, and the same pricing.

### Types of quality gates

**Document quality gates** — check outputs for structural completeness and standards compliance:

| Gate agent | Checks |
|-----------|--------|
| `proposal-reviewer` | Proposal structure, scope protection, pricing consistency, Assumptions & Exclusions completeness |
| `rfp-response-reviewer` | RFP section coverage, win theme consistency, compliance matrix completeness |
| `presentation-reviewer` | Narrative clarity, audience fit, missing slides, vague next steps |
| `content-reviewer` | Brand voice, factual accuracy, SEO signals, reading level for audience |

**Technical quality gates** — check technical outputs for standards and security:

| Gate agent | Checks |
|-----------|--------|
| `architecture-reviewer` | Alignment with approved patterns, known anti-patterns, scalability assumptions |
| `security-gate` | Any technical output for security issues before it reaches production |
| `code-standards-reviewer` | Code against team conventions, test coverage, documentation |

**Consistency gates** — check coherence across multiple outputs:

| Gate agent | Checks |
|-----------|--------|
| `cross-document-consistency` | Same story across proposal, deck, and SOW (team, pricing, methodology) |
| `pricing-consistency` | Pricing in any document matches the agreed commercial model |

### Review report format

Every quality gate produces a structured report, not prose feedback:

```markdown
---
gate: proposal-reviewer
document: [document path or name]
verdict: pass | conditional | fail
reviewed: YYYY-MM-DD
---

## Summary
[One sentence on overall quality]

## Issues Found

### Critical (must fix before delivery)
- [Issue 1]: [what's wrong] → [how to fix]
- [Issue 2]: [what's wrong] → [how to fix]

### Advisory (recommended fixes)
- [Issue 3]: [what's wrong] → [suggestion]

## What Passed
- [Element 1]: [why it's good]
- [Element 2]: [why it's good]

## Verdict
[Pass | Conditional on fixing critical issues | Fail — requires significant rework]
```

### Integration modes

**Explicit invocation** (user-triggered):
```
"Review this proposal before I send it" → proposal-reviewer
```

**Orchestrated workflow** (automatic):
```
rfp-powerhouse finishes → orchestrator runs rfp-response-reviewer → 
if conditional/fail: orchestrator loops back to rfp-powerhouse with issues →
if pass: deliver to human
```

**Composition gate** (after multi-agent work):
```
After orchestrator synthesizes multi-agent RFP → cross-document-consistency →
if issues: orchestrator resolves contradictions → re-check
```

---

## Pattern 4: Context Amplifiers

### What it does

Agents that run before a working agent to enrich its context. The main agent receives both the original task and the amplifier's briefing. It produces smarter output without its system prompt changing.

### Why it matters

When `rfp-powerhouse` writes a response, it knows about RFP strategy. It doesn't know that this specific client's CTO publicly complained about vendor lock-in last quarter, that the competitor most likely to bid just lost their lead Salesforce architect, or that the last two deals we lost in this vertical lost on price not capability.

Amplifiers deliver that context. The working agent stays generic; the context becomes specific.

### Amplifier types

**Pre-engagement briefers** — run before any client-facing work:

| Amplifier | What it produces |
|-----------|-----------------|
| `client-briefer` | Briefing from memory: client history, known concerns, relationship context, past proposal outcomes |
| `stakeholder-briefer` | Who's in the room: roles, known positions, what motivates each person, past statements |
| `competitive-briefer` | Who we're likely competing against, their recent moves, how to position against them |
| `project-briefer` | Before delivery work: relevant approved patterns, past lessons from similar projects |

**Real-time enrichment amplifiers** — pull live external context:

| Amplifier | What it produces |
|-----------|-----------------|
| `market-researcher` | Current market conditions, recent news, relevant industry events |
| `regulatory-updater` | Recent regulatory changes affecting compliance work |
| `competitor-watcher` | Recent competitor activity: product launches, pricing changes, personnel moves |
| `reference-finder` | Relevant case studies and reference clients for the specific situation |

### Composition pattern

Amplifiers compose. For a complex task, multiple amplifiers run before the main agent:

```
Task: "Write RFP response for Petrobras"
    ↓
client-briefer    → "Petrobras history, known concerns, past outcomes"
competitive-briefer → "IBM Services likely bidding, recently lost CAIXA, lead on price"
regulatory-updater → "LGPD amendment passed Q1 2026, new data residency req"
    ↓
rfp-powerhouse receives: original task + all three briefings
    ↓
Produces: RFP response informed by client history, competitive landscape, current regulations
```

### Amplifier output format

Each amplifier produces a structured briefing that becomes part of the main agent's context:

```markdown
---
amplifier: client-briefer
entity: Petrobras
generated: YYYY-MM-DD
confidence: high | medium | low
---

## Quick Brief
[3-4 sentence summary the working agent should internalize immediately]

## What We Know

### Relationship History
[Key facts about past interactions]

### Known Concerns and Non-Negotiables
[What this client has said they care about, what they've rejected before]

### Decision Dynamics
[Who decides, who influences, how decisions get made]

## What to Emphasize
[Based on this client's history, what arguments land]

## What to Avoid
[Based on this client's history, what triggers objections]

## Confidence Notes
[Where this intelligence is solid vs. where it's inference or stale]
```

---

## How the Patterns Compound

The real power emerges when all four patterns work together. Here's the same scenario — "write an RFP response for Petrobras" — run through the full system:

```
1. MEMORY LAYER reads:
   → client-intelligence-agent: Petrobras client file (3 past engagements, CTO profile)
   → win-loss-analyst: 2 similar wins, 1 loss in oil & gas vertical

2. CONTEXT AMPLIFIERS enrich:
   → client-briefer: summarizes Petrobras history for rfp-powerhouse
   → competitive-briefer: IBM Services likely bidding, their recent DX win at Petrobras rival
   → regulatory-updater: new ANPD data residency guidance in effect

3. HIERARCHICAL SPECIALISTS execute:
   → rfp-powerhouse (parent) decomposes the RFP
   → rfp-technical-writer: handles HCL DX migration approach section
   → rfp-security-questionnaire-specialist: handles 60-question security section
   → rfp-commercial-strategist: handles pricing and commercial terms

4. QUALITY GATES verify:
   → rfp-response-reviewer: checks coverage, win theme consistency
   → cross-document-consistency: ensures pricing matches commercial section
   → Result: conditional — one pricing discrepancy, two missing compliance answers

5. LOOP: rfp-powerhouse fixes the two flagged issues

6. MEMORY LAYER captures:
   → knowledge-keeper: stores the final RFP response as a reference
   → win-loss-analyst: ready to record outcome when deal closes
```

Compare this to the current architecture: `rfp-powerhouse` runs once, produces a response, human reviews. The compounded system produces better output faster — and learns from the outcome.

---

## New Agent Inventory

### `intelligence/` folder (new)

| Agent | Pattern | Model | Tools |
|-------|---------|-------|-------|
| `knowledge-keeper` | Memory | sonnet | Read, Write, Bash, Grep, Glob |
| `client-intelligence-agent` | Memory | sonnet | Read, Write, WebFetch |
| `win-loss-analyst` | Memory | sonnet | Read, Write |
| `delivery-retrospective-agent` | Memory | sonnet | Read, Write |
| `client-briefer` | Amplifier | sonnet | Read, Grep |
| `competitive-briefer` | Amplifier | sonnet | Read, WebSearch, WebFetch |
| `stakeholder-briefer` | Amplifier | sonnet | Read, Grep |
| `regulatory-updater` | Amplifier | sonnet | WebSearch, WebFetch |
| `market-researcher` | Amplifier | sonnet | WebSearch, WebFetch |

### `quality/` folder (new)

| Agent | Pattern | Model | Tools |
|-------|---------|-------|-------|
| `proposal-reviewer` | Quality Gate | sonnet | Read |
| `rfp-response-reviewer` | Quality Gate | sonnet | Read |
| `presentation-reviewer` | Quality Gate | sonnet | Read |
| `cross-document-consistency` | Quality Gate | sonnet | Read, Glob |
| `architecture-reviewer` | Quality Gate | opus | Read, Grep |
| `security-gate` | Quality Gate | opus | Read, Grep, Bash |
| `content-reviewer` | Quality Gate | haiku | Read |

### Modifications to existing agents

| Agent | Change | Reason |
|-------|--------|--------|
| `enterprise-security-reviewer` | Add `Task` tool | Becomes parent, delegates to security sub-specialists |
| `backend-architect` | Add `Task` tool | Becomes parent, delegates to architecture sub-specialists |
| `legal-advisor` | Add `Task` tool | Becomes parent, delegates to legal sub-specialists |
| `rfp-powerhouse` | Add `Task` tool | Becomes parent, delegates to RFP sub-specialists |
| `b2b-orchestrator` | Expand catalog | Knows about new intelligence, quality, and amplifier agents |

### New sub-specialist folders

```
engineering/security/          ← 4 security sub-specialists
engineering/architecture/      ← 4 architecture sub-specialists
studio-operations/legal/       ← 3 legal sub-specialists
[company]/rfp/                 ← 4 RFP sub-specialists (generated by company-builder)
```

---

## Updated Repository Structure

```
b2b-agents/
├── company-builder.md
├── b2b-orchestrator.md
├── intelligence/              ← NEW: memory + amplifier agents
│   ├── knowledge-keeper.md
│   ├── client-intelligence-agent.md
│   ├── win-loss-analyst.md
│   ├── delivery-retrospective-agent.md
│   ├── client-briefer.md
│   ├── competitive-briefer.md
│   ├── stakeholder-briefer.md
│   ├── regulatory-updater.md
│   └── market-researcher.md
├── quality/                   ← NEW: quality gate agents
│   ├── proposal-reviewer.md
│   ├── rfp-response-reviewer.md
│   ├── presentation-reviewer.md
│   ├── cross-document-consistency.md
│   ├── architecture-reviewer.md
│   ├── security-gate.md
│   └── content-reviewer.md
├── engineering/
│   ├── enterprise-security-reviewer.md  ← modified: +Task tool
│   ├── security/              ← NEW: security sub-specialists
│   ├── backend-architect.md             ← modified: +Task tool
│   ├── architecture/          ← NEW: architecture sub-specialists
│   └── ... (unchanged)
├── memory/                    ← NEW: organizational knowledge store
│   ├── clients/
│   ├── competitive/
│   ├── patterns/
│   ├── wins/
│   ├── losses/
│   └── retrospectives/
├── company/
├── space-industries/
├── [company]/
│   └── rfp/                   ← NEW: generated RFP sub-specialists
└── docs/
```

---

## Implementation Sequence

Build in this order. Each phase delivers value independently — you don't need all four to start benefiting.

### Phase 1: Memory Layer
**Why first:** Every other pattern benefits from memory being populated. Start early so it accumulates knowledge during Phases 2–4.

Deliverables:
- `memory/` folder structure and file format specification
- `intelligence/knowledge-keeper`
- `intelligence/client-intelligence-agent`
- Memory read/write integration in `b2b-orchestrator`

Value delivered: agents can retrieve client history and approved patterns; knowledge starts accumulating.

### Phase 2: Quality Gates
**Why second:** Immediately improves output quality with no dependencies. Can run on existing agent outputs from day one.

Deliverables:
- `quality/proposal-reviewer`
- `quality/rfp-response-reviewer`
- `quality/cross-document-consistency`
- `quality/architecture-reviewer`

Value delivered: documents are reviewed before human eyes; multi-agent outputs are checked for consistency.

### Phase 3: Context Amplifiers
**Why third:** Depends on the memory layer being populated (Phase 1). With real client intelligence in memory, amplifiers can produce useful briefings.

Deliverables:
- `intelligence/client-briefer`
- `intelligence/competitive-briefer`
- Orchestrator workflow: amplifiers run before client-facing agents
- `intelligence/win-loss-analyst` + `intelligence/delivery-retrospective-agent` (memory capture)

Value delivered: agents receive client and competitive context automatically; memory starts learning from outcomes.

### Phase 4: Hierarchical Specialization
**Why last:** Highest complexity. Requires modifying existing agents and creating multiple sub-specialists. Build after the other three patterns are stable.

Deliverables:
- Security sub-specialists (4)
- Architecture sub-specialists (4)
- Modifications to parent agents (add Task tool, update system prompts)
- Company-builder update: generates RFP sub-specialists in company folder

Value delivered: deep specialization on high-stakes domains; RFP and security work at full capability depth.

---

## Design Principles Across All Patterns

**Every new agent must work standalone.** Sub-specialists, quality gates, amplifiers, and memory agents must all be directly invocable. No agent should only work when called by another.

**Memory is the organization's, not any agent's.** The `memory/` folder belongs to the organization. Agents read and write to it, but no single agent owns it. `knowledge-keeper` is the interface, not the owner.

**Quality gates have opinions.** A gate that approves everything is noise. Gates should surface real issues — including uncomfortable ones. They're not copyeditors; they're standards enforcers.

**Amplifiers deliver conclusions, not raw data.** An amplifier that dumps 500 lines of client history into a briefing is worse than useless. Amplifiers distill: "here are the 5 things the working agent needs to know" — not "here is everything we know."

**The orchestrator wires it all together.** None of the new patterns require changes to the 56 working agents. The orchestrator decides when to run amplifiers, when to invoke quality gates, when to capture memory. Working agents stay focused on their domain.
