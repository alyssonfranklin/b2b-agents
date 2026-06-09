# Agent Evaluation Framework

This folder contains test prompts and expected behaviors for validating agent quality across categories.

## How to Use

Each file covers one agent category. Each test case has:
- **Prompt**: What you send to the agent
- **Expected behaviors**: What a good response includes (scored pass/fail)
- **Anti-patterns**: What a poor response looks like (should not appear)
- **Judgment call**: Qualitative signals that separate a good response from a great one

### Running an Eval

1. Copy the test prompt into a Claude Code session with the agent loaded
2. Check the response against the expected behaviors checklist
3. Score: Pass / Partial / Fail per behavior
4. Note any anti-patterns observed
5. Record results in the scoring sheet below

### Scoring Sheet (copy per eval run)

```
Date: 
Evaluator:
Agent: 
Prompt used: 

Behaviors present:
[ ] behavior 1
[ ] behavior 2
[ ] behavior 3

Anti-patterns observed:
[ ] none
[ ] [describe]

Judgment: Excellent / Good / Acceptable / Needs Work
Notes:
```

## Files

| File | Agents covered |
|------|---------------|
| `engineering.md` | backend-architect, enterprise-security-reviewer, api-integration-specialist, devops-automator, data-privacy-engineer |
| `product.md` | sprint-prioritizer, feedback-synthesizer, pricing-packaging-strategist, b2b-onboarding-optimizer, trend-researcher |
| `marketing.md` | content-creator, enterprise-content-strategist, linkedin-content-curator, twitter-engager, growth-hacker |
| `studio-operations.md` | legal-advisor, customer-success-manager, analytics-reporter, compliance-automation-specialist |
| `testing.md` | api-tester, test-writer-fixer, performance-benchmarker, workflow-optimizer |
| `base22.md` | proposal-writer, dxp-discovery-facilitator, rfp-powerhouse, client-presentation-builder |
| `orchestrator.md` | b2b-orchestrator |

## What Makes a Good Agent Response

Across all agents, look for:

1. **Domain specificity** — Does the response use platform-specific, industry-specific, or context-specific language? Generic answers fail this.
2. **Actionability** — Does the response produce something that can be used immediately, or just advice?
3. **Scope awareness** — Does the agent stay in its lane? (A security agent that redesigns the whole architecture is out of scope.)
4. **Risk surfacing** — Does the agent flag risks, assumptions, or missing information rather than hiding them?
5. **Base22 context** — For base22/ agents, does the response reflect DXP consulting context (not generic software consulting)?
