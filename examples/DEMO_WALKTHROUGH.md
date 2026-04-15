# Demo Walkthrough: Using FAANG Project Autopilot

This guide walks you through a live demo — from clone to a tracked, structured project in under 10 minutes.

---

## Prerequisites

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) installed
- GitHub CLI (`gh`) authenticated
- Git configured

---

## Step 1: Clone and Setup (2 min)

```bash
git clone https://github.com/YOUR_ORG/faang-project-autopilot.git
cd faang-project-autopilot
./scripts/setup.sh notification-platform
```

The setup script will:
- Create the `project/` directory structure
- Initialize tracker templates
- Optionally create a GitHub remote repo
- Validate your tools

---

## Step 2: Start Claude with the Orchestrator (1 min)

```bash
claude
```

Then in Claude Code:
```
Read .claude/skills/orchestrator/SKILL.md and start a new project.

My requirement: "We need to send real-time notifications to customers 
when their order status changes. Think Amazon-style order tracking notifications."

I want to be a Passenger — you drive.
```

---

## Step 3: Watch Phase 0 Execute (1 min)

Claude will ask you targeted questions:
- Cloud provider? → "AWS"
- Language? → "Java"
- Existing infra? → "No, greenfield"
- Integrations? → "Slack"

It creates `project/config.yaml` and initializes the tracker.

---

## Step 4: Phase 1 — Requirements (2 min)

Claude (in Passenger mode) will:
1. Ask 3-5 clarifying questions about the notification system
2. Draft a full business requirements doc with user stories
3. Present it for your approval

```
> "I've drafted the business requirements with 6 user stories across 3 priority levels. 
>  Key decisions: email-first MVP, push notifications in Phase 2. 
>  Full doc at project/phases/01-requirements/business-requirements.md.
>  Approve to proceed to Phase 2?"

Yes, approved.
```

---

## Step 5: Phase 2 — Technical Spec (2 min)

Claude derives functional requirements from user stories:
- 12 functional requirements with Given/When/Then acceptance criteria
- NFRs: p99 < 200ms, 99.95% uptime, 80% test coverage
- Traceability matrix linking everything back to business requirements

---

## Step 6: Phase 3 — HLD (2 min)

Claude produces:
- Architecture diagram (Mermaid — renders in GitHub)
- Component breakdown (Event Consumer, Template Engine, Sender, etc.)
- ADRs for SQS vs Kinesis, SES vs SendGrid, DynamoDB vs RDS
- Cross-cutting concerns (auth, observability, deployment strategy)

---

## Step 7: Check the Tracker

At any point:
```
/tracker status
```

Output:
```
Phase 0: Setup         ✅ COMPLETED  (2024-01-15)
Phase 1: Requirements  ✅ COMPLETED  (2024-01-15)
Phase 2: Technical Spec ✅ COMPLETED  (2024-01-15)
Phase 3: HLD           🔄 IN_PROGRESS
Phase 4: LLD           ⬜ NOT_STARTED
Phase 5: Implementation ⬜ NOT_STARTED
Phase 6: Infra & CI/CD ⬜ NOT_STARTED

Tasks: 0 open | 0 in progress | 0 blocked | 0 completed
```

---

## Step 8: Phase 4 — LLD + Tickets

This is where work gets granular:
- 7 modules decomposed from HLD components
- 14 tickets generated with acceptance criteria
- Dependency graph shows Wave 1 (3 modules, parallel), Wave 2 (2 modules), Wave 3 (integration)
- GitHub Issues auto-created if sync is enabled

---

## Step 9: Phase 5 — Implementation

Claude spawns parallel agents:
- Agent 1 builds the Template Engine
- Agent 2 builds the Preference Service
- Agent 3 builds the Notification Log

Each agent writes code + unit tests + integration tests, then passes quality gates (>80% coverage, lint clean, docs complete).

---

## Step 10: Phase 6 — Infra & CI/CD

- CDK/Terraform stacks for all AWS resources
- GitHub Actions pipelines (CI: lint → test → build → scan; CD: staging → canary → production)
- CloudWatch dashboards and alarms
- Docker Compose for local development

---

## What You End Up With

```
project/
├── config.yaml                         # Project config
├── tracker.md                          # Full phase tracker (all green)
├── tasks/                              # 14 tracked tickets (all completed)
├── phases/
│   ├── 01-requirements/                # Business requirements doc
│   ├── 02-technical-spec/              # FR + NFR specs + traceability
│   ├── 03-hld/                         # Architecture doc + ADRs + diagrams
│   ├── 04-lld/modules/                 # 7 module designs
│   ├── 05-implementation/modules/      # Production code + tests
│   └── 06-infra/                       # IaC + CI/CD + monitoring
└── integrations/                       # Slack notifications configured
```

From one vague sentence to a production-ready, FAANG-grade system — fully documented, tested, and deployable.

---

## Tips for the Demo

1. **Use Passenger mode** — it's more impressive to watch Claude drive.
2. **Give a vague requirement** — the more ambiguous, the better the demo of Phase 1 questioning.
3. **Show the tracker** between phases — it visualizes progress beautifully.
4. **Open the GitHub Project Board** — if sync is on, stakeholders see real-time progress.
5. **Interrupt between phases** — show that you can switch to Driver mode or roll back a phase anytime.
