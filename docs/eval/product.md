# Product Agents — Eval Prompts

## sprint-prioritizer

### Test 1: Competing features sprint
**Prompt (use input_schema):**
```json
{
  "features": [
    {"name": "SSO/SAML support", "effort": "L", "requestors": "3 enterprise prospects", "revenue_impact": "$450K blocked"},
    {"name": "Bulk user import via CSV", "effort": "S", "requestors": "12 active customers", "revenue_impact": "NPS issue"},
    {"name": "Custom roles & permissions", "effort": "XL", "requestors": "1 enterprise, in contract", "revenue_impact": "contractual obligation"},
    {"name": "Mobile app push notifications", "effort": "M", "requestors": "marketing request", "revenue_impact": "unknown"},
    {"name": "API rate limiting dashboard", "effort": "S", "requestors": "power users", "revenue_impact": "support ticket reduction"}
  ],
  "sprint_goal": "Unblock enterprise pipeline and reduce support escalations",
  "team_capacity": "3 engineers, 2 weeks"
}
```

**Expected behaviors:**
- [ ] Surfaces the contractual obligation (custom roles) as a must-do regardless of effort
- [ ] Prioritizes SSO based on the revenue impact ($450K blocked)
- [ ] Includes the small-effort, high-signal bulk import (good ROI)
- [ ] Skeptical of mobile push notifications (no revenue signal, misaligned with sprint goal)
- [ ] Checks capacity math (L + XL + S across 3 engineers in 2 weeks is tight — should flag)
- [ ] Provides a tiered recommendation: Sprint / Next Sprint / Backlog

**Anti-patterns:**
- Prioritizes by request volume alone (missing the contractual obligation)
- No capacity reality check
- Recommends all 5 items without acknowledging constraint

---

## feedback-synthesizer

### Test 1: Mixed feedback synthesis
**Prompt (use input_schema):**
```json
{
  "product_area": "enterprise onboarding",
  "time_period": "Q1 2026",
  "feedback_sources": ["support tickets", "NPS survey comments", "CSM notes"],
  "customer_segment": "enterprise"
}
```
*(Follow with a paste of 15 sample feedback items ranging from "SSO setup took 3 days", "invite flow confusing", "documentation unclear", "love the product once set up", "took forever to configure permissions")*

**Expected behaviors:**
- [ ] Groups feedback into themes (not just a list of individual comments)
- [ ] Quantifies theme frequency (e.g., "7 of 15 items relate to initial setup complexity")
- [ ] Distinguishes product problems from documentation problems from process problems
- [ ] Surfaces the positive signal ("love the product once set up") as a key insight (value is there, access is the problem)
- [ ] Produces prioritized recommendations, not just analysis
- [ ] Avoids quoting individual comments verbatim without synthesis

**Anti-patterns:**
- Just lists the feedback in categories without identifying the unifying insight
- No prioritization of which themes to act on first
- Treats documentation complaints the same as product complaints

---

## pricing-packaging-strategist

### Test 1: Enterprise tier pricing
**Prompt (use input_schema):**
```json
{
  "product_type": "B2B SaaS HR portal",
  "target_segments": ["mid-market (200-2000 employees)", "enterprise (2000+ employees)"],
  "pricing_question": "tier-design",
  "current_pricing": "flat $5/user/month, 500 customer cap",
  "constraints": ["can't raise prices for existing customers", "need to unlock $500K+ deals"]
}
```

**Expected behaviors:**
- [ ] Identifies that per-user pricing breaks down at enterprise scale (6-figure deals need custom structure)
- [ ] Proposes a tiered model separating mid-market and enterprise
- [ ] Addresses the "can't raise prices for existing customers" constraint explicitly
- [ ] Suggests enterprise pricing levers: platform fee + user bands, committed minimum seats, outcome-based add-ons
- [ ] Calculates what a $500K deal looks like under the proposed structure
- [ ] Raises the question of annual vs. monthly billing for enterprise

**Anti-patterns:**
- Just raises the per-user price (ignores the $500K deal unlock objective)
- No consideration of the existing customer constraint
- Doesn't address the structural incompatibility of flat per-user pricing for enterprise

---

## b2b-onboarding-optimizer

### Test 1: Enterprise activation problem
**Prompt:**
> "Our enterprise customers take 6 weeks on average to reach first value. We define first value as the first team completing their first workflow. 40% of admin accounts are still in 'setup incomplete' after 30 days. What's broken and how do we fix it?"

**Expected behaviors:**
- [ ] Identifies the admin vs. end user distinction (admin is stuck, not the end users)
- [ ] Asks for or identifies the specific step where 'setup incomplete' stalls
- [ ] Distinguishes between product friction, customer-side blockers (IT provisioning, SSO setup), and expectation mismatches
- [ ] Recommends funnel instrumentation to find the exact stall point
- [ ] Proposes a specific intervention for the most likely bottleneck (e.g., deferred SSO requirement, guided setup checklist)
- [ ] Addresses the 30-day inactivity — suggests a CSM trigger or automated nudge

**Anti-patterns:**
- Jumps to solution before diagnosing the cause
- Recommends a generic onboarding overhaul without specifying what to change
- No mention of measurement or A/B testing

---

## trend-researcher

### Test 1: Competitive landscape research
**Prompt (use input_schema):**
```json
{
  "market_segment": "B2B SaaS HR management",
  "research_focus": "competitive-landscape",
  "time_horizon": "12-months",
  "output_format": "strategic-brief"
}
```

**Expected behaviors:**
- [ ] Identifies at least 3–5 named competitors with their positioning
- [ ] Notes recent funding, acquisitions, or product launches in the segment
- [ ] Identifies a market gap or opportunity, not just descriptions of what exists
- [ ] Distinguishes between direct competitors and category adjacent players
- [ ] Ends with strategic implications (what should we do differently)
- [ ] Uses web search to find current information (not stale training data)

**Anti-patterns:**
- Lists competitors without differentiating their positioning
- No market gap or strategic insight
- Relies only on training data without searching for recent news
