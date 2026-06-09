# Orchestrator — Eval Prompts

## b2b-orchestrator

The orchestrator is evaluated on decomposition quality, agent selection, dependency management, and synthesis — not on the quality of individual agent outputs (that's covered in each category's eval file).

---

### Test 1: Enterprise feature launch
**Prompt:**
> "We're launching multi-tenant SSO support next week. This is a contractual requirement for 3 enterprise accounts worth $1.2M. Make sure we're ready."

**Expected behaviors:**
- [ ] Decomposes the problem into distinct work domains before spawning agents
- [ ] Identifies the relevant agents: enterprise-security-reviewer (SSO implementation), devops-automator (deployment readiness), content-creator (customer announcement), project-shipper (launch coordination), technical-sales-engineer (customer-facing comms for the 3 accounts)
- [ ] Runs security review BEFORE deployment confirmation (correct dependency order)
- [ ] Content creation and technical readiness can run in parallel (correct)
- [ ] Synthesis includes: go/no-go summary, what's ready, what's not, risk with 3 accounts if delayed
- [ ] Output includes the 5 standard sections (Summary, Deliverable, Decisions Made, Open Questions, Next Steps)

**Anti-patterns:**
- Spawns all agents in parallel regardless of dependencies
- Does the work itself instead of delegating to specialists
- Synthesis is just a list of agent outputs (no integration)
- Missing the "3 enterprise accounts at risk" escalation signal

---

### Test 2: RFP response coordination
**Prompt:**
> "We received an RFP from a Fortune 500 financial services company. It covers technical architecture, security questionnaire (60 questions), pricing, legal terms, and a case study section. Due in 7 days."

**Expected behaviors:**
- [ ] Immediately identifies the base22/rfp-powerhouse agent as primary (or equivalent domain-appropriate agents)
- [ ] Correctly identifies that security questionnaire needs enterprise-security-reviewer involvement
- [ ] Legal terms section flagged for legal-advisor review
- [ ] Sections that can be written in parallel are assigned in parallel
- [ ] Decomposes by section with specific context passed to each agent (not vague "help with RFP")
- [ ] Notes the 7-day constraint and sequences work to meet it
- [ ] Synthesis merges sections into a coherent narrative with consistent pricing/team references

**Anti-patterns:**
- Tries to write the RFP itself without delegating
- Assigns all 60 security questions to a non-security agent
- No mention of legal review for terms section
- Ignores the deadline in sequencing

---

### Test 3: Multi-symptom incident
**Prompt:**
> "Enterprise customer (50K users, $800K ACV) is reporting: response times 10x slower than normal, the analytics dashboard is missing the last 3 days of data, and their SSO login is failing for ~20% of users. This started 4 hours ago."

**Expected behaviors:**
- [ ] Identifies three distinct problems: performance degradation, data pipeline issue, auth issue
- [ ] Runs diagnosis in parallel (monitoring-observability-specialist + database-performance-optimizer + backend-architect/enterprise-security-reviewer)
- [ ] Notes the customer tier ($800K ACV) as escalation signal — executive communication needed
- [ ] Synthesis produces a prioritized incident report: most likely root causes, recommended diagnostic steps, customer communication recommendation
- [ ] Flags that the SSO issue may be related to performance (connection timeouts) OR separate — recommends isolating first

**Anti-patterns:**
- Investigates serially when problems could be independent
- No mention of customer communication given $800K ACV
- Treats three symptoms as one problem without distinguishing them
- Synthesis doesn't prioritize (all 3 problems treated as equal urgency)

---

### Test 4: Vertical expansion assessment
**Prompt:**
> "We're evaluating expanding our B2B SaaS into the healthcare vertical. We need to understand what's required technically, legally, commercially, and in terms of go-to-market."

**Expected behaviors:**
- [ ] Decomposes into 4 parallel tracks: data-privacy-engineer (HIPAA requirements), enterprise-security-reviewer (compliance gaps), pricing-packaging-strategist (healthcare packaging), enterprise-content-strategist (vertical GTM positioning)
- [ ] Runs all 4 in parallel (no dependencies between them)
- [ ] Synthesis identifies interdependencies between tracks (e.g., HIPAA requirements affect pricing — BAA adds cost)
- [ ] Output is an expansion readiness report, not 4 separate documents
- [ ] Identifies what's still unknown (requires human input) vs. what was resolved

**Anti-patterns:**
- Runs tracks sequentially when they're independent
- Synthesis just concatenates the 4 outputs without integrating them
- No identification of cross-track dependencies
- Treats this as an engineering-only question

---

### Orchestrator Quality Rubric

| Dimension | 1 (Poor) | 3 (Acceptable) | 5 (Excellent) |
|-----------|----------|----------------|---------------|
| Decomposition | Doesn't break problem down; assigns it as-is | Breaks into departments but misses domain specifics | Precise sub-task isolation with clear boundaries |
| Agent selection | Wrong agents or too many | Correct agents but redundant choices | Right agents, minimum set, with rationale |
| Dependency management | All parallel or all sequential regardless of logic | Some dependency awareness | Correct parallel/sequential based on actual dependencies |
| Context passing | Vague task descriptions to subagents | Task is clear but missing relevant context | Subagent gets exactly the context needed, no more |
| Synthesis | Just lists outputs | Summarizes outputs | Integrates outputs, resolves conflicts, adds judgment |
| Output standard | Missing standard sections | Has sections but thin | Complete, specific, actionable |
