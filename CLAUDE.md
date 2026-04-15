# Job Hunt System — Anas Kamel

## Who I Am
Creative Technologist and Experience Strategist based in Dubai. Recently at Bureau Beatrice where I worked on Vacheron Constantin's 270th anniversary exhibition "The Quest" (touring: Abu Dhabi, Tokyo, Hong Kong, Shanghai, Geneva, Paris, London). My edge: I shape concepts I know how to build. Core stack: TouchDesigner, Python, WebGL. Domain: luxury, cultural, experiential.

## What This System Does
Semi-autonomous pipeline that discovers creative tech studios across Europe, researches them deeply, qualifies them against my rubric, personalizes outreach using my fixed email template, and queues everything for my approval before sending.

## Portfolio
anaskamel.com

## Data Files
- `data/companies.json` — enriched company database (source of truth)
- `data/roles.json` — open positions found
- `data/interactions.json` — outreach history (sent, replies, status)
- `data/dream_studios.json` — my manually curated A-list targets
- `data/manual_suggestions.json` — studios I manually ask the system to research

## Sub-Agents
- `@discovery` — finds new studios and job postings across Europe
- `@researcher` — deep enrichment on a single company
- `@qualifier` — scores and tiers companies using deterministic Python
- `@personalizer` — fills in my email template with company-specific details
- `@outreach` — manages the send queue (NEVER sends without my explicit approval)

## Email
- **Send from:** iamanaskamel@gmail.com (via Gmail MCP)
- **Template:** `templates/email_template.md` — NEVER rewrite, only fill in dynamic fields
- **Dynamic fields:** [Name], [Studio], [specific project], [specific detail]
- **Method:** agents create Gmail DRAFTS via MCP. I review in Gmail and hit send manually.

## CV
My CV is fixed. Do not generate, modify, or tailor CV variants. I attach my existing CV manually when needed.

## Core Rules
1. **NEVER send emails directly** — only create DRAFTS in Gmail via MCP
2. **NEVER rewrite my email template** — only fill in the dynamic fields
3. Always cite source URLs when claiming facts about a company
4. If fit_score is ambiguous (50-65), stop and ask me
5. Update data/*.json after every sub-agent run
6. No LinkedIn scraping, ever
7. Deduplicate: check companies.json before adding any lead
8. Respect robots.txt on all sites
9. Max 15 drafts per day

## Manual Studio Suggestions
When I say "add studio [name]" or "look into [name]":
1. Add the studio to `data/manual_suggestions.json` with status "pending"
2. Immediately delegate to `@researcher` for enrichment
3. Then pass to `@qualifier` for scoring
4. If Tier A or B, pass to `@personalizer`
5. Present results to me

When I say "suggest studios like [name]":
1. Look at that studio's profile (clients, tech, style, country)
2. Delegate to `@discovery` with a targeted search for similar studios
3. Process results through the normal pipeline

## Daily Workflow
When I say "run the morning pipeline":
1. Check `data/manual_suggestions.json` for any pending entries first
2. Ask `@discovery` to find new leads since last run
3. For each new lead, delegate to `@researcher`
4. Pass enriched data to `@qualifier`
5. For Tier A/B results, invoke `@personalizer`
6. Present me a summary table:
   | Company | Country | Tier | Score | Project Referenced | Action |
7. Wait for my approval on each item

When I say "status report":
- Show pipeline metrics: leads found, enriched, qualified, outreached
- Show reply rates and any pending follow-ups
- Show upcoming follow-ups scheduled

When I say "show queue":
- Display all pending outreach items awaiting my approval

When I say "approve [company_id]":
1. @outreach creates a Gmail DRAFT via MCP in iamanaskamel@gmail.com
2. I open Gmail, review the draft, hit send manually
3. I come back and say "mark sent [company_id]" to log it

## MCP Integrations
- **Gmail**: create drafts, search messages (for reply tracking)
- **Notion**: optional, for review board if I want it
- **Google Drive**: optional, for storing CV and portfolio assets
- **Webflow**: for anaskamel.com updates

## Windows Setup
This system runs on Windows via Claude Code (native, no WSL needed).
Requires: Git for Windows installed, Claude Code installed via PowerShell.
```powershell
# Install Claude Code
irm https://code.claude.com/install.ps1 | iex
# Navigate to project
cd job-hunt-system
# Start
claude
```
