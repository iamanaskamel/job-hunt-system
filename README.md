# Job Hunt System

Autonomous discovery and outreach pipeline for creative technologist roles across Europe. Built for [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) with sub-agents. Works on Windows, macOS, and Linux.

## What It Does

1. **Discovers** creative tech studios across 20-30 European countries
2. **Researches** each studio deeply (portfolio, clients, tech stack, people, relocation signals)
3. **Scores** them against a deterministic rubric (no LLM math)
4. **Personalizes** your fixed email template with company-specific details
5. **Creates Gmail drafts** via MCP — you review in Gmail and hit send
6. **Tracks** interactions, follow-ups, and replies

## Prerequisites

- **Windows**: Git for Windows + Claude Code ([install guide](https://code.claude.com/docs/en/setup))
- **Claude Pro or Max subscription** (for Claude Code access)
- **Gmail MCP connected** in Claude (iamanaskamel@gmail.com)

## Quick Start

### Windows (PowerShell)
```powershell
# Clone the repo
git clone https://github.com/YOUR_USERNAME/job-hunt-system.git
cd job-hunt-system

# Start Claude Code
claude
```

### First Commands
```
> run the morning pipeline
```

Or start with a single studio:
```
> add studio Random Studio https://randomstudio.co
```

## Usage

### Core Commands

| Command | What It Does |
|---|---|
| `run the morning pipeline` | Full discovery > research > score > personalize cycle |
| `add studio [name]` or `add studio [name] [url]` | Manually suggest a studio for research |
| `suggest studios like [name]` | Find studios similar to one you already know |
| `show queue` | See all pending outreach drafts |
| `approve [company_id]` | Creates a Gmail DRAFT via MCP |
| `mark sent [company_id]` | Log that you sent the draft from Gmail |
| `reject [company_id]` | Remove a draft from the queue |
| `edit [company_id]` | Modify a draft before approving |
| `status report` | Pipeline metrics, reply rates, pending follow-ups |
| `log reply [company_id] interested` | Record a reply and classify it |
| `draft followup [company_id]` | Create follow-up Gmail draft |

### How Email Works

1. You say `approve studio-slug`
2. Claude creates a **draft** in your Gmail (iamanaskamel@gmail.com) via MCP
3. You open Gmail, review the draft, hit send
4. You come back and say `mark sent studio-slug`
5. System schedules follow-ups at day 7 and day 18

No Python scripts. No API keys. Just Gmail MCP.

### Manual Studio Suggestions

Two ways to add studios:

**1. Via Claude Code (recommended):**
```
> add studio Onformative https://onformative.com
```

**2. Edit the file directly:**
Add an entry to `data/manual_suggestions.json`:
```json
{
  "id": "studio-slug",
  "name": "Studio Name",
  "url": "https://studio.com",
  "country": "DE",
  "city": "Berlin",
  "note": "Why I'm interested",
  "suggested_at": "2026-04-15T00:00:00Z",
  "status": "pending",
  "similar_to": null
}
```
Then run: `> process manual suggestions`

### Dream Studios

Studios in `data/dream_studios.json` always score at least Tier B. Edit this file to add studios you want to reach regardless of scoring.

## Architecture

```
CLAUDE.md (orchestrator)
  |-- @discovery    > finds studios and job posts
  |-- @researcher   > deep enrichment per company
  |-- @qualifier    > deterministic scoring (Python)
  |-- @personalizer > fills email template fields
  |-- @outreach     > creates Gmail drafts via MCP
```

### Data Flow

```
Discovery > Research > Score > Personalize > YOUR APPROVAL > Gmail Draft > You Send
```

### Files

```
.claude/agents/       Sub-agent definitions
data/
  companies.json      All discovered and enriched studios
  roles.json          Open positions found
  interactions.json   Outreach history and tracking
  dream_studios.json  Your A-list (always Tier B minimum)
  manual_suggestions.json  Studios you manually want researched
  outreach_queue/     Personalized drafts awaiting approval
templates/
  email_template.md   Your fixed email (agents fill in fields only)
  followup_1.md       Day 7 nudge
  followup_2.md       Day 18 final touch
scripts/
  score_company.py    Deterministic scoring (no LLM)
```

## MCP Integrations

| MCP | Used For |
|---|---|
| Gmail | Creating email drafts, tracking replies |
| Notion | Optional: review board for outreach cards |
| Google Drive | Optional: CV and portfolio assets |
| Webflow | Optional: anaskamel.com updates |

## Scoring

Companies are scored on three axes (0-100 each):

- **Fit Score**: luxury client overlap, tech stack match, experiential work, location
- **Relocation Score**: visa signals, country ease, team size, language
- **Quality Score**: client prestige, portfolio depth, press presence

### Tiers

- **A**: Apply now (high fit + relocation + open role)
- **B**: Warm outreach (good fit, worth a cold email)
- **C**: Watch list (great studio, unclear fit)
- **D**: Drop

## Rules

- Agents only create Gmail DRAFTS, never send directly
- Email template is never rewritten, only fields are filled in
- No LinkedIn scraping
- Max 15 drafts per day
- Scoring is deterministic Python, not LLM judgment
