# Company Template Folder

This folder contains generic, placeholder-based versions of the four business development agents. They are the source templates that `company-builder` fills in to generate your company-specific folder.

## How to use

**Option A — Run the builder (recommended):**
```
Use the company-builder agent in Claude Code.
It will ask you questions and generate a fully configured [your-company]/ folder.
```

**Option B — Fill in manually:**
1. Copy this folder: `cp -r company/ [your-company-name]/`
2. Find and replace all placeholders (listed below) with your actual values
3. Install: `cp -r [your-company-name]/ ~/.claude/agents/`

## Placeholders

| Placeholder | What to replace with |
|-------------|---------------------|
| `[COMPANY_NAME]` | Your company's full name (e.g., "Acme Corp") |
| `[COMPANY_SLUG]` | Kebab-case identifier (e.g., "acme-corp") |
| `[COMPANY_TYPE]` | What kind of firm (e.g., "digital consulting firm", "SaaS company", "systems integrator") |
| `[CORE_SPECIALIZATION]` | Your primary domain (e.g., "enterprise CRM implementations", "cloud migrations") |
| `[INDUSTRY_CONTEXT]` | Industries you serve and their typical requirements |
| `[PLATFORM_EXPERTISE]` | Technologies/platforms you implement or build on |
| `[DEAL_SIZE]` | Typical engagement size (e.g., "$100K–$500K") |
| `[ENGAGEMENT_MODEL]` | How you sell (fixed-price, T&M, retainer, SaaS, etc.) |
| `[SALES_PROCESS]` | How you win deals (RFP, inbound, outbound, partnerships) |
| `[DELIVERABLE_STANDARDS]` | What your documents look like and how they're structured |

## Reference example

`space-industries/` shows what this folder looks like when fully configured for a DXP consulting firm. Use it as a reference when filling in your own.

## Files in this folder

- `proposal-writer.md` — writes proposals, SOWs, and retainer agreements
- `discovery-facilitator.md` — runs discovery workshops and produces findings reports
- `rfp-powerhouse.md` — assembles and writes responses to client RFPs
- `client-presentation-builder.md` — builds client-facing decks and presentations
