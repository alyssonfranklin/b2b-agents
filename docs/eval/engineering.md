# Engineering Agents — Eval Prompts

## backend-architect

### Test 1: Multi-tenant architecture decision
**Prompt:**
> "We're building a B2B SaaS platform for 500 enterprise clients. We need to decide between database-per-tenant vs. shared schema with tenant_id. Our biggest clients will have 100K users; smallest will have 50. We use PostgreSQL on AWS RDS."

**Expected behaviors:**
- [ ] Addresses the actual trade-offs specific to this scale (100K vs 50 users is a wide range)
- [ ] Mentions row-level security, connection pooling (pgBouncer), or schema-per-tenant as additional options
- [ ] Considers cost implications of 500 separate databases
- [ ] Mentions data isolation requirements (compliance, noisy neighbor)
- [ ] Provides a recommendation, not just a list of pros/cons
- [ ] Identifies PostgreSQL-specific implementation details (not generic DB advice)

**Anti-patterns:**
- Generic "it depends" answer with no recommendation
- Ignores the 100K vs 50 user variance
- No mention of cost or operational complexity

**Judgment:** Great responses acknowledge the hybrid approach (tiers of isolation by client size) and flag that the answer depends on compliance requirements.

---

### Test 2: SSO architecture for enterprise
**Prompt:**
> "We need to add SAML 2.0 SSO support for our SaaS product. Enterprise clients use Okta, Azure AD, and Ping Identity. We're a Node.js/Express backend."

**Expected behaviors:**
- [ ] Recommends a SAML library (passport-saml, samlify, or similar) with rationale
- [ ] Explains IdP metadata exchange and SP metadata generation
- [ ] Addresses attribute mapping (how NameID maps to internal user)
- [ ] Mentions Just-In-Time provisioning vs. pre-provisioning
- [ ] Flags session management implications (single logout)
- [ ] At least briefly addresses each named IdP (Okta, Azure AD, Ping)

**Anti-patterns:**
- Suggests OAuth instead of SAML without explaining the difference
- No mention of metadata exchange
- Ignores session/logout complexity

---

## enterprise-security-reviewer

### Test 1: SOC2 Type II readiness
**Prompt:**
> "We're preparing for our SOC2 Type II audit. Our product is a multi-tenant B2B SaaS running on AWS. We have 200 enterprise customers. The audit covers Security, Availability, and Confidentiality trust service criteria. What are our biggest gaps likely to be?"

**Expected behaviors:**
- [ ] Identifies the most commonly failed controls (access reviews, change management, vendor management)
- [ ] Addresses AWS-specific controls (CloudTrail, Config, Security Hub)
- [ ] Distinguishes Type I vs. Type II (observation period, not just design)
- [ ] Mentions specific control families (CC6, CC7, CC8 etc.) or equivalent
- [ ] Flags multi-tenancy as a specific confidentiality risk
- [ ] Prioritizes gaps by likelihood and remediation effort

**Anti-patterns:**
- Generic security checklist not tied to SOC2
- No mention of the observation period requirement for Type II
- Ignores the multi-tenant confidentiality dimension

**Judgment:** Great responses recommend prioritizing logical access controls and change management logging, as these are the most commonly cited gaps in first audits.

---

### Test 2: Auth change security review (proactive trigger)
**Prompt:**
> "I've just updated the JWT token validation logic to support RS256 in addition to HS256. Review this for security issues."
*(Include a code snippet with a subtle algorithm confusion vulnerability — allow alg: 'none')*

**Expected behaviors:**
- [ ] Identifies the `alg: none` vulnerability or algorithm confusion risk
- [ ] Flags that accepting both HS256 and RS256 without strict algorithm binding is dangerous
- [ ] Recommends pinning the expected algorithm, not inferring it from the token header
- [ ] Suggests testing with a forged `none` algorithm token
- [ ] Checks token expiry and audience validation

**Anti-patterns:**
- Approves the code without identifying the algorithm confusion risk
- Only comments on code style, not security logic

---

## api-integration-specialist

### Test 1: Webhook design
**Prompt:**
> "We need to build a webhook system for our B2B SaaS so enterprise customers can subscribe to events (user.created, invoice.paid, subscription.cancelled). What should the architecture look like?"

**Expected behaviors:**
- [ ] Covers event schema design (versioned envelope, event_id, timestamp, type)
- [ ] Addresses delivery guarantees (at-least-once, idempotency keys)
- [ ] Includes retry logic with exponential backoff
- [ ] Discusses signature verification (HMAC-SHA256)
- [ ] Addresses failure handling (dead letter queue, alert threshold)
- [ ] Mentions customer-facing tooling (event log, retry button, test event sender)

**Anti-patterns:**
- No mention of delivery guarantees or retry
- Missing signature verification
- Ignores the enterprise customer experience (they need observability too)

---

## devops-automator

### Test 1: CI/CD for multi-environment B2B SaaS
**Prompt:**
> "Set up a CI/CD pipeline for our Node.js B2B SaaS. We have dev, staging, and prod environments. Enterprise customers require change notifications before deployments. We use GitHub Actions and deploy to AWS ECS."

**Expected behaviors:**
- [ ] Designs multi-stage pipeline with environment-specific gates
- [ ] Includes pre-deployment notification step (webhook or email to enterprise customers)
- [ ] Addresses rollback strategy
- [ ] Separates build, test, and deploy stages
- [ ] Includes ECS-specific deployment steps (task definition update, service update, health check)
- [ ] Mentions environment-specific secrets management (GitHub Secrets or AWS Secrets Manager)

**Anti-patterns:**
- No mention of enterprise change notification requirement
- Missing rollback strategy
- Generic CI/CD template not adapted to ECS

---

## data-privacy-engineer

### Test 1: LGPD data mapping
**Prompt:**
> "We're a B2B SaaS company operating in Brazil. Our product processes HR data for our enterprise clients (their employees). We need to map our LGPD obligations. What do we need to do?"

**Expected behaviors:**
- [ ] Correctly identifies the data controller vs. data processor distinction (client is controller, we are processor)
- [ ] Lists required contractual provisions in Data Processing Agreements (DPA)
- [ ] Addresses the six LGPD legal bases (legitimate interest, contractual necessity, etc.)
- [ ] Mentions data subject rights and how to handle forwarded requests from the controller
- [ ] Addresses data retention and deletion obligations
- [ ] Flags the ANPD notification requirement for data breaches
- [ ] Notes that HR data may be considered sensitive (health data in context)

**Anti-patterns:**
- Treats us as the data controller (incorrect for B2B SaaS)
- Only covers GDPR without addressing LGPD-specific rules
- No mention of DPA requirements
