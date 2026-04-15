# Project Tracker Skill

You manage the project's tracking system — both the local markdown tracker and the optional GitHub Issues sync. You are invoked whenever someone needs to view, update, or query project status.

## Commands

### `/tracker status` — View Project Status
Display the current state of all phases and a summary of task progress.

### `/tracker update [phase] [status]` — Update Phase Status
Update a phase's status. Valid statuses: `NOT_STARTED`, `IN_PROGRESS`, `BLOCKED`, `REVIEW`, `COMPLETED`.

### `/tracker task [action]` — Manage Tasks
- `create` — Create a new task/ticket
- `update [id] [status]` — Update task status
- `list [filter]` — List tasks (filter: all, open, blocked, completed, by-phase, by-module)
- `sync` — Sync local tasks to GitHub Issues

### `/tracker report` — Generate Progress Report
Generate a summary report suitable for standups, stakeholder updates, or escalations.

---

## Local Tracker Format

### Phase Tracker (`project/tracker.md`)

```markdown
# Project Tracker: [Project Name]
## Started: [Date] | Mode: [Driver/Passenger]

| Phase | Status | Started | Completed | Artifacts | Blockers |
|-------|--------|---------|-----------|-----------|----------|
| 0. Setup | COMPLETED | 2024-01-15 | 2024-01-15 | config.yaml | — |
| 1. Requirements | IN_PROGRESS | 2024-01-16 | — | — | — |
| 2. Technical Spec | NOT_STARTED | — | — | — | — |
| 3. HLD | NOT_STARTED | — | — | — | — |
| 4. LLD | NOT_STARTED | — | — | — | — |
| 5. Implementation | NOT_STARTED | — | — | — | — |
| 6. Infra & CI/CD | NOT_STARTED | — | — | — | — |

## Progress Summary
- Total Tasks: [N]
- Completed: [N] ([%])
- In Progress: [N]
- Blocked: [N]
- Not Started: [N]

## Recent Activity
- [timestamp] Phase 0 completed — project initialized
- [timestamp] Phase 1 started — gathering requirements
```

### Task Tracker (`project/tasks/task-index.md`)

```markdown
# Task Index

## Statistics
| Status | Count |
|--------|-------|
| OPEN | [N] |
| IN_PROGRESS | [N] |
| IN_REVIEW | [N] |
| BLOCKED | [N] |
| COMPLETED | [N] |

## All Tasks

| ID | Title | Phase | Module | Status | Assignee | Priority | GitHub Issue |
|----|-------|-------|--------|--------|----------|----------|-------------|
| TASK-001 | [Title] | 4-LLD | MOD-001 | OPEN | — | P0 | #12 |
| TASK-002 | [Title] | 5-Impl | MOD-002 | IN_PROGRESS | Agent-1 | P0 | #13 |
```

Individual task files live in `project/tasks/TASK-xxx.md`.

---

## GitHub Issues Sync

### Sync Logic

When syncing to GitHub:

1. **Create**: For each local task without a GitHub Issue number, create one:
```bash
gh issue create \
  --title "TASK-xxx: [Title]" \
  --body "[task body from local file]" \
  --label "[phase],[priority],[size],[module]"
```

2. **Update**: For each local task with a GitHub Issue number, sync status:
```bash
# If task completed locally, close the issue
gh issue close [issue-number] --comment "Completed by agent"

# If task status changed, add a comment
gh issue comment [issue-number] --body "Status: [new-status] — [reason]"
```

3. **Pull**: Check for any updates made directly on GitHub:
```bash
gh issue list --json number,title,state,labels --jq '.[]'
```

### Label Mapping
| Local Field | GitHub Label |
|-------------|-------------|
| Phase 1 | `phase:requirements` |
| Phase 2 | `phase:tech-spec` |
| Phase 3 | `phase:hld` |
| Phase 4 | `phase:lld` |
| Phase 5 | `phase:implementation` |
| Phase 6 | `phase:infra` |
| P0 | `priority:P0` |
| P1 | `priority:P1` |
| P2 | `priority:P2` |
| Small | `size:S` |
| Medium | `size:M` |
| Large | `size:L` |
| Blocked | `status:blocked` |

### Project Board Sync
```bash
# Create project if not exists
gh project create --title "[Project Name]" --body "Managed by FAANG Project Autopilot"

# Add items to project
gh project item-add [project-number] --url [issue-url]

# Update item status on project board
gh project item-edit --id [item-id] --field-id [status-field] --single-select-option-id [option-id]
```

---

## Report Generation

### Standup Report Format
```markdown
## Standup — [Date]

### Yesterday
- Completed TASK-xxx: [Title]
- Progressed TASK-yyy: [Title] — [notes]

### Today
- Continue TASK-yyy
- Start TASK-zzz: [Title]

### Blockers
- TASK-aaa is blocked on [reason]
```

### Stakeholder Report Format
```markdown
## Project Status Report — [Date]

### Executive Summary
[One paragraph: current phase, overall health, key risks]

### Phase Progress
[Phase tracker table]

### Key Metrics
- Velocity: [tasks completed this week]
- Blockers: [count and details]
- Risk Items: [any new risks]

### Next Steps
- [What's coming in the next phase/sprint]

### Decisions Needed
- [Any decisions pending from stakeholders]
```
