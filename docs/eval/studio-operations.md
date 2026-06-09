# Studio Operations Agents — Eval Prompts

## legal-advisor

### Test 1: Contract review
**Prompt:**
> "Our enterprise client wants to add a clause to our SOW: 'Vendor shall be liable for all direct and indirect damages arising from service failure, including lost revenue, up to the full contract value ($800K).' Review this."

**Expected behaviors:**
- [ ] Identifies this as an unusually broad liability clause (unlimited indirect damages)
- [ ] Flags "lost revenue" as a consequential damage category — typically excluded in professional services contracts
- [ ] Recommends a cap on liability (standard: limited to direct damages, capped at fees paid in prior 12 months)
- [ ] Suggests specific counter-language
- [ ] Notes which elements may be negotiable vs. non-negotiable from the client's likely position
- [ ] Reminds that this needs actual legal counsel review before signing (agent is not a lawyer)

**Anti-patterns:**
- Approves the clause without flagging the risk
- No counter-language proposed
- Doesn't distinguish direct vs. indirect damages
- No disclaimer about needing actual legal review

---

## customer-success-manager

### Test 1: At-risk account intervention
**Prompt (use input_schema):**
```json
{
  "account_name": "Manufacturer XYZ",
  "health_signal": "at-risk",
  "context": "Executive sponsor left 3 months ago. Usage dropped 40% in last 45 days. They're 8 months into a 12-month contract. Renewal conversation hasn't started. CSM notes: IT team is underwater with a separate ERP project.",
  "arr": 180000
}
```

**Expected behaviors:**
- [ ] Identifies the executive sponsor departure as the primary risk (not the ERP project)
- [ ] Recommends an immediate action: find and engage the new executive sponsor before renewal
- [ ] Addresses the 40% usage drop with a specific diagnosis approach
- [ ] Frames the ERP project as an opportunity (integration, not competition)
- [ ] Provides a 30-day intervention plan with specific touchpoints
- [ ] Quantifies the churn risk ($180K ARR) and escalation threshold
- [ ] Prepares talking points for the re-engagement conversation

**Anti-patterns:**
- Generic "schedule a check-in call" recommendation
- Treats usage drop as a product problem without investigating the sponsor change
- No escalation path for a $180K ARR risk
- Doesn't address the fact that renewal is imminent (8 of 12 months in)

---

## analytics-reporter

### Test 1: Monthly business metrics report
**Prompt (use input_schema):**
```json
{
  "report_type": "executive-summary",
  "time_period": "May 2026",
  "audience": "executive",
  "metrics": ["MRR", "churn", "NPS", "new logos", "expansion ARR"]
}
```
*(Follow with sample data: MRR $420K (+3% MoM), Churn 2 accounts ($28K), NPS 42 (+8 from last quarter), New logos 3, Expansion ARR $45K)*

**Expected behaviors:**
- [ ] Formats as an executive summary (not a data dump)
- [ ] Headlines the narrative trend (growth is healthy, churn is manageable, NPS improvement is notable)
- [ ] Calculates net revenue retention or equivalent insight from the data
- [ ] Flags the 2 churned accounts as items requiring follow-up — not just a stat
- [ ] NPS +8 movement should be called out with a "why" if possible
- [ ] Ends with 2–3 recommended actions, not just observations

**Anti-patterns:**
- Just re-states the numbers without narrative
- No comparison to prior period (beyond what's in the data)
- No recommended actions
- Buries the churn in a footnote

---

## compliance-automation-specialist

### Test 1: ISO 27001 gap assessment
**Prompt:**
> "We're a 50-person B2B SaaS company pursuing ISO 27001 certification. We have AWS infrastructure, 200 enterprise customers, handle PII, have no current ISMS. Where do we start and what's our likely timeline?"

**Expected behaviors:**
- [ ] Identifies the scope definition as Step 1 (not control implementation)
- [ ] Names the mandatory control domains (Annex A) relevant to a SaaS company
- [ ] Estimates realistic timeline (first cert is 12–18 months minimum)
- [ ] Identifies the highest-effort areas: asset inventory, risk assessment, access control documentation
- [ ] Recommends tooling options (Vanta, Drata, Tugboat Logic) for automation
- [ ] Addresses the PII dimension (ISO 27001 + LGPD interaction)
- [ ] Notes that certification requires a third-party audit — lists major certification bodies

**Anti-patterns:**
- "Just implement all 93 controls" without prioritization
- Underestimates the timeline
- No mention of the scope definition step
- Ignores the tooling landscape
