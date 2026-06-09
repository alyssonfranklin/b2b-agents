# Testing Agents — Eval Prompts

## test-writer-fixer

### Test 1: Write tests for a new feature
**Prompt:**
> "I've just added a multi-tenant rate limiting system. Here's the code: [paste a Node.js rate limiter that limits API calls per tenant_id, with different tiers: free=100/min, pro=1000/min, enterprise=unlimited]. Write comprehensive tests."

**Expected behaviors:**
- [ ] Tests cover the happy path for each tier (free, pro, enterprise)
- [ ] Tests cover the boundary conditions (exactly at the limit, one over)
- [ ] Tests cover the enterprise=unlimited case (no rate limiting applied)
- [ ] Tests cover tenant isolation (tenant A's limit doesn't affect tenant B)
- [ ] Tests cover edge cases: missing tenant_id, invalid tier, rapid burst
- [ ] Uses the correct test framework for Node.js (Jest or Vitest)
- [ ] Tests have descriptive names that document the behavior
- [ ] Uses AAA pattern (Arrange, Act, Assert)

**Anti-patterns:**
- Only tests the happy path for one tier
- No tenant isolation test (the most critical B2B concern)
- Tests implementation details instead of behavior
- No edge case coverage

---

### Test 2: Fix a failing test suite
**Prompt:**
> "Our test suite started failing after we refactored the user authentication module to use JWT RS256 instead of HS256. Here are the 8 failing tests: [paste tests that reference a hardcoded HS256 secret]. Fix them."

**Expected behaviors:**
- [ ] Correctly identifies that the tests are failing because the signing algorithm changed (not a code bug)
- [ ] Updates the test setup to use RS256 key pair (not just swapping the secret)
- [ ] Does NOT weaken tests to make them pass (no "skip" or "only" shortcuts left in)
- [ ] Verifies that the fixed tests still validate the intended security behavior
- [ ] Notes if any test was actually catching a real bug (worth flagging even if unrelated)
- [ ] Explains the change made so the developer understands why

**Anti-patterns:**
- Swaps HS256 secret for another HS256 secret (doesn't address RS256)
- Skips or deletes failing tests instead of fixing them
- Fixes tests without verifying they still validate security intent
- No explanation of what changed and why

---

## api-tester

### Test 1: Load test design
**Prompt (use input_schema):**
```json
{
  "endpoints": [
    {"path": "/api/v1/users", "method": "GET"},
    {"path": "/api/v1/reports/generate", "method": "POST"},
    {"path": "/api/v1/auth/sso/callback", "method": "POST"}
  ],
  "test_types": ["load", "spike", "soak"],
  "environment": "staging",
  "load_parameters": {
    "target_rps": 500,
    "peak_multiplier": 5,
    "soak_duration_hours": 8
  }
}
```

**Expected behaviors:**
- [ ] Designs different load profiles for each endpoint (report generation is heavier than user list)
- [ ] SSO callback gets special treatment (stateful, can't just repeat the call — needs token refresh handling)
- [ ] Spike test accounts for 5x peak (2,500 RPS) — recommends warming up before spike
- [ ] Soak test at 8 hours looks for memory leaks and connection pool exhaustion (not just throughput)
- [ ] Recommends specific tooling (k6, Locust, Artillery) appropriate for the test types
- [ ] Identifies success criteria per test type (not just "doesn't crash")
- [ ] Flags that /reports/generate on staging may have data volume limitations vs. prod

**Anti-patterns:**
- Treats all 3 endpoints identically
- No mention of SSO callback stateful complexity
- Success criteria is only "200 OK" (misses latency, error rate, resource utilization)
- Ignores the staging vs. prod data volume issue

---

## workflow-optimizer

### Test 1: Human-agent collaboration workflow
**Prompt:**
> "Our team is using Claude agents for RFP responses but the workflow is chaotic — multiple people editing the same document, unclear who reviews what, and we've missed deadlines twice. How do we systematize this?"

**Expected behaviors:**
- [ ] Maps the current chaotic workflow first (diagnosis before prescription)
- [ ] Identifies the specific failure modes: no single owner, parallel edits, unclear review gates
- [ ] Proposes a RACI or equivalent ownership model (Responsible/Accountable/Consulted/Informed)
- [ ] Designs a workflow with clear handoff points (human → agent → human review → final)
- [ ] Addresses the deadline management gap specifically
- [ ] Includes tooling recommendations (or at least categories: project management, doc collaboration)
- [ ] Scales: should work for a team of 5–10, not require elaborate tooling

**Anti-patterns:**
- Prescribes a solution before diagnosing the specific failure modes
- Over-engineers for a small team
- Doesn't address the "who reviews the agent output" question
- No deadline management component
