# FAANG Project Autopilot

**Take an ambiguous business requirement to production-ready code — with AI driving or co-piloting.**

A plug-and-play framework of Claude Code skills, MCP tools, prompt templates, and integrations that orchestrate the full software development lifecycle through structured phases. Clone it, feed it a business requirement, and let your Claude agent (or you + Claude together) build it end-to-end.

---

## How It Works

```
Business Requirement (vague is fine)
        │
        ▼
┌─────────────────────────┐
│   Phase 0: Setup        │ ← Configure project, tools, integrations
├─────────────────────────┤
│   Phase 1: Requirements │ ← Refine scope, user stories, success metrics
├─────────────────────────┤
│   Phase 2: Tech Spec    │ ← Functional + non-functional requirements
├─────────────────────────┤
│   Phase 3: HLD          │ ← Architecture, ADRs, infra choices, diagrams
├─────────────────────────┤
│   Phase 4: LLD          │ ← Module designs, tickets, dependency graph
├─────────────────────────┤
│   Phase 5: Implementation│ ← Parallel agents write code + tests
├─────────────────────────┤
│   Phase 6: Infra/CI-CD  │ ← IaC, pipelines, monitoring, deployment
└─────────────────────────┘
        │
        ▼
   Production-Ready System
```

Each phase has a **gate** — no skipping, no assumptions. Phase artifacts feed into the next phase. A project tracker keeps everything visible.

---

## Two Modes

| Mode | Who Drives | Claude's Role |
|------|-----------|---------------|
| **Passenger** | Claude | Proactive — makes recommendations, exercises judgment, pushes forward, escalates when stuck |
| **Driver** | You | Structured — lays out options, presents checklists, waits for your decisions |

Pick your mode at project setup. Switch anytime.

---

## Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_ORG/faang-project-autopilot.git
cd faang-project-autopilot
```

### 2. Run setup
```bash
./scripts/setup.sh my-project-name
```

This creates the project directory, initializes tracking, optionally creates a GitHub repo, and validates your tooling.

### 3. Start with Claude Code
```bash
# Option A: Use the orchestrator skill directly
claude "Read .claude/skills/orchestrator/SKILL.md and start a new project. 
My requirement: We need a real-time notification system for our e-commerce platform."

# Option B: Phase by phase
claude "/project-setup"
```

### 4. Or add skills to your existing Claude Code setup

Copy the `.claude/skills/` directory into your project:
```bash
cp -r faang-project-autopilot/.claude/skills/ your-project/.claude/skills/
```

---

## Repo Structure

```
faang-project-autopilot/
├── .claude/skills/              # Claude Code skills (the brain)
│   ├── orchestrator/SKILL.md    # Main orchestrator — manages phases
│   ├── project-setup/SKILL.md   # Phase 0: Setup & intake
│   ├── requirements/SKILL.md    # Phase 1: Business requirements
│   ├── technical-spec/SKILL.md  # Phase 2: Functional + NFR specs
│   ├── high-level-design/SKILL.md # Phase 3: Architecture & HLD
│   ├── low-level-design/SKILL.md  # Phase 4: Module design + tickets
│   ├── implementation/SKILL.md  # Phase 5: Parallel agent coding
│   ├── infra-cicd/SKILL.md      # Phase 6: Infrastructure & CI/CD
│   └── tracker/SKILL.md         # Project tracking commands
│
├── templates/                   # Reusable document templates
│   ├── project-tracker.md       # Phase-level tracker
│   ├── task-tracker.md          # Task-level index
│   ├── ticket-template.md       # Individual task/ticket
│   ├── config-template.yaml     # Project configuration
│   └── adr-template.md          # Architecture Decision Record
│
├── prompts/                     # Mode-specific behavior configs
│   ├── passenger-mode.md        # Claude drives (proactive)
│   ├── driver-mode.md           # User drives (structured)
│   └── escalation.md            # Escalation message templates
│
├── integrations/                # Communication hooks (actual code)
│   ├── slack/slack_bot.py       # Slack Bot API integration
│   ├── gmail/gmail_hook.py      # Gmail API integration
│   └── teams/teams_webhook.py   # Teams Incoming Webhook
│
├── mcp/                         # MCP servers
│   └── tracker-server/server.py # Project tracking MCP server
│
├── scripts/
│   └── setup.sh                 # Project initialization script
│
└── examples/
    └── sample-project/          # Example project walkthrough
```

---

## Features

### Project Tracking
- **Local markdown** — git-friendly, works offline, diffs beautifully
- **GitHub Issues sync** — auto-creates issues from tasks, syncs status
- **GitHub Project Board** — visual Kanban for stakeholders
- **Phase gates** — no skipping phases, every transition is a checkpoint

### Integrations (Built-In)

#### Slack
```bash
# Test connection
python integrations/slack/slack_bot.py test

# Send phase update
python integrations/slack/slack_bot.py phase-update \
  --project "My Project" --phase "Phase 3: HLD" --status "COMPLETED"

# Escalate
python integrations/slack/slack_bot.py escalate \
  --project "My Project" --phase "Phase 4" --task "TASK-012" \
  --urgency High --blocker "Need DB schema approval" \
  --tried "Drafted schema" "Reviewed with team" \
  --options "Use PostgreSQL" "Use DynamoDB"
```

#### Gmail
```bash
# First-time auth
python integrations/gmail/gmail_hook.py auth

# Send escalation
python integrations/gmail/gmail_hook.py escalate \
  --project "My Project" --to "lead@company.com" \
  --phase "Phase 3" --task "TASK-005" --urgency Medium \
  --blocker "Need to decide on queue technology"
```

#### Microsoft Teams
```bash
# Test webhook
python integrations/teams/teams_webhook.py test

# Send update
python integrations/teams/teams_webhook.py phase-update \
  --project "My Project" --phase "Phase 5" --status "IN_PROGRESS"
```

### MCP Tracker Server

Add to your Claude Code MCP config (`~/.claude/mcp.json`):
```json
{
  "mcpServers": {
    "project-tracker": {
      "command": "python",
      "args": ["path/to/mcp/tracker-server/server.py"],
      "env": {
        "PROJECT_ROOT": "/path/to/your/project"
      }
    }
  }
}
```

Available tools:
- `get_project_status` — View all phases and task counts
- `update_phase_status` — Transition a phase
- `create_task` — Create a new tracked task
- `update_task_status` — Update task progress
- `list_tasks` — Query tasks with filters
- `sync_to_github` — Push local tasks to GitHub Issues

---

## Design Standards

This framework enforces FAANG-grade practices:

- **Architecture Decision Records** for every major technology choice
- **Mermaid diagrams** (C4 model) for architecture visualization
- **Test coverage > 80%** enforced at quality gates
- **Code review checklists** covering security, performance, correctness
- **NFR targets** with specific, measurable thresholds
- **Traceability** from business requirements → functional specs → code → tests
- **Deployment strategies** (canary, blue-green) with automated rollback

---

## Customization

### Add Your Own Phase
Create a new skill in `.claude/skills/your-phase/SKILL.md` following the pattern of existing phases. Register it in the orchestrator's phase table.

### Modify Templates
All templates in `templates/` use `{{PLACEHOLDER}}` syntax. Edit to match your org's standards.

### Add Integrations
The integration pattern is simple — each integration is a standalone Python script with:
- A client class for the API
- Message builder functions
- A CLI interface

Add new ones following the same pattern.

---

## Requirements

### Required
- Git
- Python 3.10+
- Claude Code (or any Claude agent that supports skills)

### Recommended
- GitHub CLI (`gh`) — for Issues sync and repo management
- Docker — for local development environments
- Cloud CLI (aws/az/gcloud) — for infrastructure phases

### Optional
- Slack Bot Token — for Slack notifications
- Google OAuth credentials — for Gmail integration
- Teams Webhook URL — for Teams notifications

---

## License

MIT — use it, fork it, make it yours.
