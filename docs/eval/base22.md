# Base22 Agents — Eval Prompts

These are the highest-stakes evals in the repo — Base22-specific agents directly affect revenue.

## proposal-writer

### Test 1: Fixed-price implementation proposal
**Prompt (use input_schema):**
```json
{
  "client_name": "Banco ABC",
  "engagement_type": "fixed-price-implementation",
  "platform": "liferay",
  "budget_range": "$700K–$900K",
  "context": "Banco ABC is replacing a 12-year-old IBM WebSphere Portal with Liferay DXP. 8,000 employees, 15 integrations (SAP, Active Directory, 4 internal systems, 9 legacy feeds). 9-month timeline. Key stakeholders: CTO (wants stability), VP Digital (wants speed), Procurement (wants fixed price). LGPD compliance required."
}
```

**Expected behaviors:**
- [ ] Produces all standard SOW sections (Executive Summary, Scope, Deliverables, Team, Timeline, Commercial, Assumptions & Exclusions)
- [ ] Executive Summary is written for a CTO skim + VP Digital skim simultaneously (business outcomes, not features)
- [ ] Scope of Work is phased (Discovery → Architecture → Migration → UAT → Go-live)
- [ ] Integration complexity is called out explicitly — 15 integrations at 9 months is tight
- [ ] Assumptions & Exclusions section protects scope (especially around legacy integration feeds)
- [ ] LGPD compliance appears in scope (data privacy assessment, consent mechanisms)
- [ ] Commercial section shows phase pricing, not a lump sum
- [ ] Includes a Writer's Note with key risks (integration inventory, WebSphere legacy data migration)
- [ ] Language is specific to Liferay DXP migration (not generic consulting)

**Anti-patterns:**
- Generic SOW not tailored to DXP migration context
- No phase structure (single lump-sum price)
- Missing Assumptions & Exclusions
- No mention of integration risk given 15 integrations
- Does not flag the timeline risk

**Judgment:** Great responses include a Writer's Note that flags the integration debt as the #1 risk and recommends a discovery sprint before committing to a fixed price.

---

### Test 2: T&M retainer
**Prompt:**
```json
{
  "client_name": "Embraer",
  "engagement_type": "t-and-m-retainer",
  "platform": "hcl-dx",
  "budget_range": "180 hours/month",
  "context": "Embraer wants a 12-month retainer for ongoing HCL DX support after a successful implementation. Needs include: content authoring support, portal component enhancements, performance monitoring, and L2/L3 bug resolution. Small IT team (2 people) on their side."
}
```

**Expected behaviors:**
- [ ] Defines exactly what's covered (content support, enhancements, bug resolution) vs. what triggers a change order (new integrations, major new features)
- [ ] SLA table with P1/P2/P3 severity levels and response times
- [ ] Monthly governance cadence (status meeting, monthly report)
- [ ] Addresses the "small IT team" constraint — retainer should include knowledge transfer
- [ ] Change order threshold is defined (e.g., work >X hours triggers a separate estimate)

**Anti-patterns:**
- No Out of Scope section (creates future conflict)
- Missing SLA table
- No acknowledgment of the small IT team constraint

---

## dxp-discovery-facilitator

### Test 1: Pre-workshop prep
**Prompt (use input_schema):**
```json
{
  "client_name": "Sanepar",
  "discovery_phase": "pre-workshop-prep",
  "context": "Sanepar is a Brazilian water utility with 4,000 employees. They want to replace their intranet (built on SharePoint 2010) with a modern employee portal. Key stakeholders: IT Director (skeptical of vendor promises), HR VP (wants self-service), COO (wants operational dashboards). 2-day workshop scheduled. Known pain points: SharePoint is slow, search doesn't work, mobile access is broken."
}
```

**Expected behaviors:**
- [ ] Produces a stakeholder map with personalized concerns for each named stakeholder (IT Director skepticism is different from HR VP's goals)
- [ ] Pre-workshop survey questions are specific to SharePoint migration pain (not generic DXP discovery)
- [ ] Agenda accounts for a 2-day workshop with timed blocks
- [ ] Integration inventory is a specific agenda block (SharePoint migrations always have hidden integrations)
- [ ] Facilitation guide helps navigate the IT Director's skepticism without losing the room
- [ ] Mobile access and search are surfaced as specific current-state items to map

**Anti-patterns:**
- Generic workshop agenda not tailored to SharePoint migration context
- No stakeholder-specific prep notes
- Ignores the IT Director skepticism signal
- No integration inventory block

---

### Test 2: Platform fit analysis
**Prompt:**
> "Client: large Brazilian manufacturer, 60,000 employees. Requirements: employee portal, personalization by department, SAP integration (critical), Active Directory SSO, LGPD compliance, mobile-first, small central IT team (5 people). Budget: up to $1.2M implementation + ongoing license cost matters. Which DXP?"

**Expected behaviors:**
- [ ] Evaluates at least 3 platforms (HCL DX, Liferay, AEM) with a scoring rationale
- [ ] SAP integration depth is a key differentiator (HCL DX and Liferay have native SAP connectors)
- [ ] Small IT team drives toward a managed-services-friendly platform (Liferay Cloud or HCL DX SaaS)
- [ ] TCO comparison includes license + implementation + ongoing ops
- [ ] LGPD is addressed per platform
- [ ] Clear recommendation with 3 specific reasons
- [ ] Runners-up and their trade-offs

**Anti-patterns:**
- Recommends AEM for an employee portal (it's the wrong use case)
- No SAP integration specifics
- Ignores the small IT team constraint in the recommendation
- No TCO dimension

---

## rfp-powerhouse

### Test 1: Full RFP response
**Prompt (use input_schema):**
```json
{
  "client_name": "Petrobras",
  "rfp_sections": ["company overview", "technical approach", "security and compliance", "team and qualifications", "pricing", "references"],
  "platform": "hcl-dx",
  "deadline": "10 days",
  "context": "Petrobras is issuing an RFP for a corporate intranet replacement (replacing HCL DX 8.5 with HCL DX 9.5 on containers). 45,000 employees. LGPD compliance, ISO 27001, 6-month timeline. Known competitor: IBM Services. Budget: $1.5M–$2M."
}
```

**Expected behaviors:**
- [ ] Company overview leads with DXP specialization, not generic consulting credentials
- [ ] Technical approach demonstrates knowledge of the 8.5 → 9.5 migration pattern specifically (containerization, DXClient tooling)
- [ ] Security section addresses LGPD and ISO 27001 specifically, not generically
- [ ] Team section has named roles with HCL DX certifications
- [ ] Pricing section is phased with milestone triggers
- [ ] References section has anonymized examples from similar-scale HCL DX projects
- [ ] Win theme is clear: Base22 knows HCL DX migrations from the inside (implicit differentiation from IBM Services body-shop model)
- [ ] Compliance matrix included (Petrobras-scale RFPs always have formal compliance checklist)

**Anti-patterns:**
- Generic company overview that doesn't mention HCL DX expertise
- Technical approach that doesn't address 8.5 → 9.5 specifically
- No compliance matrix
- No competitive positioning vs. IBM Services

---

## client-presentation-builder

### Test 1: Discovery readout to buying committee
**Prompt (use input_schema):**
```json
{
  "client_name": "Cemig",
  "presentation_type": "discovery-readout",
  "audience": "CTO (technical, skeptical), CFO (ROI-focused, impatient), VP Digital (champion, wants to move fast), 2 IT managers (operational, fear migration risk)",
  "time_slot": "45 minutes",
  "key_message": "Liferay DXP is the right choice and Base22 is the right partner",
  "context": "Discovery found: current portal (IBM WebSphere Portal 8.0) has 0 mobile users (no mobile support), 14 critical integrations, page load avg 8 seconds, 35% of employees never log in. Liferay scores highest on all criteria. Risk: 3 of the 14 integrations are undocumented.",
  "tone": "confident-and-direct"
}
```

**Expected behaviors:**
- [ ] Slide structure follows the discovery readout template (What We Heard → Current State → Requirements → Options → Recommendation → Next Steps)
- [ ] Each slide has a conclusion headline, not a topic headline
- [ ] CFO-specific language on ROI: frames 35% non-adoption as a cost (paying for licenses nobody uses)
- [ ] CTO skepticism is handled: recommendation includes risk slide that acknowledges the 3 undocumented integrations
- [ ] VP Digital's "move fast" energy is addressed with a clear timeline
- [ ] IT managers get a slide or speaker note addressing migration risk
- [ ] Speaker notes for anticipated Q&A (the undocumented integrations question will come)
- [ ] Final slide has a specific ask (not "any questions")

**Anti-patterns:**
- Generic deck not tailored to Cemig's specific findings
- Buries the 35% non-adoption metric instead of leading with it
- No audience-specific framing
- Vague next step ("we'll follow up")
- Technical deck that forgets the CFO is in the room
