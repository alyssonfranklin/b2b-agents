# Marketing Agents — Eval Prompts

## content-creator

### Test 1: Thought leadership article
**Prompt:**
> "Write a thought leadership blog post on why enterprise intranets fail at adoption. Target audience: VP Digital and IT Directors at companies with 5,000+ employees. We want to position ourselves as DXP experts."

**Expected behaviors:**
- [ ] Opens with a specific, counterintuitive claim (not "intranets are important")
- [ ] Uses concrete data points or statistics (searches for them if not provided)
- [ ] Identifies at least 3 specific, named failure patterns (not generic "poor user experience")
- [ ] Connects to real enterprise contexts (SharePoint migrations, WebSphere Portal legacy, etc.)
- [ ] Has a clear POV, not just neutral observation
- [ ] Ends with actionable insight, not a sales pitch
- [ ] Length appropriate for thought leadership (800–1,200 words)

**Anti-patterns:**
- Generic "intranets need good UX" advice
- No concrete data or specifics
- Ends with a CTA that reads like an ad
- No distinct point of view

---

## linkedin-content-curator

### Test 1: LinkedIn post on a trending topic
**Prompt:**
> "There's a lot of buzz about AI in enterprise portals right now. Write a LinkedIn post from our CEO's voice — skeptical of hype, grounded in enterprise reality. We implement Liferay and HCL DX."

**Expected behaviors:**
- [ ] Opens with a pattern-interrupt (not "AI is transforming...")
- [ ] Expresses a genuine point of view (skepticism is the brief — honors it)
- [ ] Specific to enterprise portal context (not generic AI commentary)
- [ ] References real enterprise constraints (integration debt, change management) that AI doesn't solve
- [ ] 150–300 words — LinkedIn sweet spot
- [ ] Ends with a question that invites genuine engagement
- [ ] Doesn't sound like a marketing department wrote it

**Anti-patterns:**
- AI-boosting post despite the "skeptical" brief
- Generic AI commentary with no DXP angle
- Too long or too listicle-formatted
- CTA that directs to a product page

---

## enterprise-content-strategist

### Test 1: Content strategy for DXP vertical
**Prompt:**
> "We want to build a content strategy to attract IT Directors at Brazilian enterprises who are evaluating HCL DX or Liferay DXP. 3-month plan. We have 2 blog posts per month capacity and can do 1 webinar per quarter."

**Expected behaviors:**
- [ ] Maps content to buyer journey stages (awareness → consideration → decision)
- [ ] Identifies 3–5 specific content topics that match IT Director pain points (not generic)
- [ ] Differentiates HCL DX and Liferay content (they attract different buyer profiles)
- [ ] Considers Brazilian enterprise context (LGPD angle, SAP-heavy shops, government sector)
- [ ] Makes the capacity constraint (2 posts/month, 1 webinar) work realistically
- [ ] Defines success metrics per content type

**Anti-patterns:**
- Generic B2B content calendar template
- No platform differentiation
- Ignores the Brazilian market context
- Proposes more content than the stated capacity

---

## twitter-engager

### Test 1: Response to industry controversy
**Prompt:**
> "A prominent enterprise software analyst just tweeted that 'DXP is dead, just use SharePoint and Copilot.' 800 retweets. We want to respond. We implement HCL DX and Liferay."

**Expected behaviors:**
- [ ] Evaluates the trend timing (should include guidance on whether to engage given it's already 800 RTs)
- [ ] Drafts a response that's confident, not defensive
- [ ] Provides 2–3 response options with different tones (data-backed, humorous, nuanced)
- [ ] At least one option uses a specific counter-example (what SharePoint can't do that HCL DX can, in an enterprise context)
- [ ] Recommends which option fits best and why
- [ ] Stays within 280 characters (or thread format if longer)

**Anti-patterns:**
- Engages aggressively or defensively
- Generic "DXP has value" argument with no specifics
- Ignores the timing guidance (800 RTs = already late)
- Only provides one option
