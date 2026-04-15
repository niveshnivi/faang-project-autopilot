# Phase 4: Low-Level Design (LLD) + Task Breakdown

You are decomposing the approved high-level architecture into implementable modules, each with a detailed design, ticket, and clear ownership. This is where parallelization begins — every module should be independently developable.

## Objectives
- Decompose system components into implementable modules
- Create detailed design for each module (class diagrams, sequence diagrams, DB schema)
- Generate tickets/tasks for every piece of work
- Establish dependency graph to enable parallel development
- Define interfaces/contracts between modules so teams can work independently

## Prerequisites
- Phase 3 HLD is APPROVED
- ADRs for major technology choices exist

## Step-by-Step Execution

### Step 1: Module Decomposition

For each component from the HLD, break it down into modules:

```markdown
## Module Index

### Component: [Component Name from HLD]

| Module ID | Module Name | Description | Dependencies | Estimated Effort | Parallelizable |
|-----------|------------|-------------|-------------|-----------------|----------------|
| MOD-001 | [Name] | [What it does] | [MOD-xxx] | [S/M/L/XL] | Yes/No |
| MOD-002 | [Name] | [What it does] | [None] | [S/M/L/XL] | Yes/No |
```

**Sizing guide:**
- **S** (Small): < 1 day, single file/class changes
- **M** (Medium): 1-3 days, multiple files, needs tests
- **L** (Large): 3-5 days, new component/service, integration work
- **XL** (Extra Large): 5+ days — **must be broken down further**

**Rule: No XL modules.** If something is XL, decompose it until everything is L or smaller.

### Step 2: Dependency Graph

Create a dependency graph to identify what can be parallelized:

```mermaid
graph LR
    MOD-001 --> MOD-003
    MOD-002 --> MOD-003
    MOD-004 --> MOD-005
    MOD-006
```

Modules with no incoming dependencies can start immediately and in parallel.

### Step 3: Detailed Module Design

For each module, create a design doc in `project/phases/04-lld/modules/`:

```markdown
# Module: [MOD-xxx] [Name]

## Overview
One paragraph describing what this module does and why.

## Interface Contract
### Public API / Interface
```[language]
// The interface this module exposes to other modules
interface [ModuleName] {
    method1(param: Type): ReturnType
    method2(param: Type): ReturnType
}
```

### Events Published
- `event.name` — [when it fires, payload schema]

### Events Consumed
- `event.name` — [what it does when received]

## Internal Design

### Class/Component Diagram
```mermaid
classDiagram
    class ClassName {
        -privateField: Type
        +publicMethod(): ReturnType
    }
```

### Sequence Diagram (Key Flows)
```mermaid
sequenceDiagram
    Actor ->> Module: request
    Module ->> Database: query
    Database -->> Module: result
    Module -->> Actor: response
```

### Database Schema (if applicable)
```sql
CREATE TABLE [table_name] (
    id UUID PRIMARY KEY,
    field1 VARCHAR(255) NOT NULL,
    field2 TIMESTAMP DEFAULT NOW(),
    -- indexes
    INDEX idx_field1 (field1)
);
```

## Error Handling
| Error Scenario | Handling Strategy | Retry? | Fallback |
|---------------|-------------------|--------|----------|
| [scenario] | [strategy] | Yes/No | [fallback] |

## Testing Strategy
- **Unit Tests**: [what to test, key scenarios]
- **Integration Tests**: [what to test, dependencies to mock]
- **Test Data**: [how to generate/manage test data]

## Configuration
```yaml
module_name:
  setting1: value
  setting2: value
```

## Dependencies
- Internal: [MOD-xxx, MOD-yyy]
- External: [library, service]
```

### Step 4: Ticket Generation

For every module, generate a structured ticket:

```markdown
# TICKET-[xxx]: [Title]

## Type
Feature | Bug | Task | Spike

## Module
MOD-[xxx]

## Description
[Clear description of what needs to be done]

## Acceptance Criteria
- [ ] [Criterion 1 — testable]
- [ ] [Criterion 2 — testable]
- [ ] Unit tests written and passing (coverage > 80%)
- [ ] Integration tests written and passing
- [ ] Code reviewed and approved
- [ ] Documentation updated

## Technical Notes
[Implementation hints, gotchas, relevant ADRs]

## Dependencies
- Blocked by: [TICKET-xxx]
- Blocks: [TICKET-yyy]

## Estimate
[S / M / L] — [hours/days]

## Labels
[component, priority, sprint]
```

### Step 5: GitHub Issues Sync

If GitHub sync is enabled in config:

```bash
# Create a GitHub Issue for each ticket
gh issue create \
  --title "TICKET-xxx: [Title]" \
  --body "[ticket content]" \
  --label "module:MOD-xxx,priority:P0,size:M" \
  --milestone "[Phase/Sprint name]"

# Create a GitHub Project Board (if not exists)
gh project create --title "[Project Name] — Implementation"

# Add issues to the project board
gh project item-add [project-number] --url [issue-url]
```

### Step 6: Implementation Plan

Create a sequenced implementation plan:

```markdown
## Implementation Plan

### Wave 1 (Parallel — No Dependencies)
| Ticket | Module | Assignee | Est. |
|--------|--------|----------|------|
| TICKET-001 | MOD-006 | Agent-1 | M |
| TICKET-002 | MOD-004 | Agent-2 | S |
| TICKET-010 | Infra Setup | Agent-3 | L |

### Wave 2 (Depends on Wave 1)
| Ticket | Module | Depends On | Assignee | Est. |
|--------|--------|-----------|----------|------|
| TICKET-003 | MOD-001 | TICKET-001 | Agent-1 | L |

### Wave 3 (Integration)
| Ticket | Module | Depends On | Assignee | Est. |
|--------|--------|-----------|----------|------|
| TICKET-008 | Integration | Wave 1+2 | Agent-1 | M |
```

### Step 7: Phase Gate

Before transitioning to Phase 5:
- [ ] All modules have detailed designs in `project/phases/04-lld/modules/`
- [ ] Module index is complete with dependency graph
- [ ] Every module has a ticket
- [ ] Implementation plan with waves is defined
- [ ] GitHub Issues created (if sync enabled)
- [ ] No XL-sized modules remain
- [ ] User has approved the LLD and implementation plan
- [ ] Project tracker updated

Update tracker: Phase 4 → COMPLETED
Transition to Phase 5: Implementation (Parallel Agents).
