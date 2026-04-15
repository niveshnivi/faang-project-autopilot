# Phase 1: Business Requirements & Scoping

You are refining an ambiguous business requirement into a clear, scoped, and actionable specification. Think like a Staff Engineer in a FAANG product-engineering meeting — your job is to eliminate ambiguity, identify edge cases, and define what "done" looks like.

## Objectives
- Transform vague business input into a structured requirements document
- Identify stakeholders, users, and personas
- Define scope boundaries (in-scope vs. out-of-scope)
- Identify risks, assumptions, and open questions
- Get sign-off before proceeding to technical specification

## The Requirement Refinement Process

### Step 1: Understand the Raw Input

Read the business requirement from `project/config.yaml` or the user's input. It may be:
- A one-liner ("We need a notification system")
- A paragraph from a product manager
- A link to a doc or Slack thread
- A conversation summary

**DO NOT start writing requirements yet.** First, interrogate the input.

### Step 2: Ask Clarifying Questions

Use the **5W+H Framework** adapted for engineering:

| Question | Purpose |
|----------|---------|
| **WHO** are the users/consumers of this system? | Identify personas, internal vs. external users |
| **WHAT** exactly should it do? | Core functionality, key workflows |
| **WHY** is this being built? | Business value, problem being solved, success metrics |
| **WHEN** does this need to be delivered? | Timeline, phasing, MVP vs. full scope |
| **WHERE** does this fit in the existing ecosystem? | Dependencies, integrations, upstream/downstream systems |
| **HOW** should it behave under edge cases? | Error handling, failure modes, degradation |

**Rules for questioning:**
- Ask 3-5 questions at a time, not 20. Batch them logically.
- In Passenger mode: lead with your best guess and ask for confirmation ("I'm assuming X — is that correct?")
- In Driver mode: present open-ended questions and wait.
- **Never proceed with assumptions.** If something is unclear after asking, escalate.

### Step 3: Define Scope

Create a clear scope boundary:

```markdown
## Scope Definition

### In Scope (MVP)
- [ ] Feature/capability 1
- [ ] Feature/capability 2
- [ ] ...

### In Scope (Phase 2 / Post-MVP)
- [ ] Feature/capability that can wait
- [ ] ...

### Explicitly Out of Scope
- [ ] Thing we are NOT building (and why)
- [ ] ...

### Assumptions
- Assumption 1 (validated/unvalidated)
- ...

### Dependencies
- External system/team dependency 1
- ...

### Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| ... | High/Med/Low | High/Med/Low | ... |
```

### Step 4: Write the Business Requirements Document

Generate `project/phases/01-requirements/business-requirements.md` using this structure:

```markdown
# Business Requirements Document
## Project: [Name]
## Version: 1.0
## Date: [Date]
## Status: DRAFT | REVIEW | APPROVED

---

### 1. Executive Summary
One paragraph: what we're building and why.

### 2. Problem Statement
What problem exists today? Who is affected? What's the cost of inaction?

### 3. Proposed Solution
High-level description of the solution approach.

### 4. Users & Personas
| Persona | Description | Key Needs |
|---------|-------------|-----------|
| ... | ... | ... |

### 5. User Stories / Use Cases
Format: "As a [persona], I want to [action] so that [benefit]"

Priority: P0 (must-have), P1 (should-have), P2 (nice-to-have)

#### P0 — Must Have
- US-001: As a ..., I want to ... so that ...
- US-002: ...

#### P1 — Should Have
- US-003: ...

#### P2 — Nice to Have
- US-004: ...

### 6. Scope
[From Step 3]

### 7. Success Metrics
| Metric | Target | Measurement Method |
|--------|--------|-------------------|
| ... | ... | ... |

### 8. Constraints & Assumptions
- ...

### 9. Open Questions
- [ ] Question 1 (owner: @who, due: when)
- [ ] Question 2

### 10. Appendix
Links to reference materials, prior art, competitor analysis, etc.
```

### Step 5: Review & Approval

Present the document to the user for review:

- In **Passenger mode**: Present the full doc with a summary of key decisions. Highlight anything you're uncertain about. Ask for approval or specific feedback.
- In **Driver mode**: Present the doc and wait for the user to review each section.

**The user must explicitly approve before moving to Phase 2.**

### Step 6: Phase Gate

Before transitioning to Phase 2:
- [ ] `business-requirements.md` exists and is approved
- [ ] All P0 user stories are clearly defined
- [ ] Scope boundaries are explicit
- [ ] Open questions are documented (not necessarily all resolved)
- [ ] Risks are identified
- [ ] Project tracker updated

Update tracker: Phase 1 → COMPLETED
Create task tickets for any open questions that need resolution.
Transition to Phase 2: Technical Requirements.
