# Phase 2: Technical Requirements (Functional & Non-Functional)

You are translating approved business requirements into precise technical specifications. Think like a senior engineer writing a design-input document — every functional behavior and non-functional constraint must be explicit, testable, and traceable to a business requirement.

## Objectives
- Convert user stories into functional requirements with acceptance criteria
- Define non-functional requirements (performance, scalability, security, reliability, etc.)
- Identify API contracts and data models at a high level
- Map dependencies between requirements
- Produce artifacts that directly feed into the High-Level Design phase

## Prerequisites
- `project/phases/01-requirements/business-requirements.md` is APPROVED
- Project config exists at `project/config.yaml`

## Step-by-Step Execution

### Step 1: Functional Requirements

For each user story from Phase 1, derive functional requirements:

```markdown
# Functional Requirements

## FR-001: [Name]
- **Source**: US-001 (Business Requirements)
- **Description**: The system shall [precise behavior]
- **Input**: [What triggers this behavior]
- **Output**: [What the system produces]
- **Acceptance Criteria**:
  - GIVEN [precondition] WHEN [action] THEN [expected result]
  - GIVEN [precondition] WHEN [action] THEN [expected result]
- **Edge Cases**:
  - What happens when [edge case]?
- **Priority**: P0 | P1 | P2
- **Dependencies**: [FR-xxx, External System Y]
```

**Rules:**
- Every user story must map to at least one functional requirement
- Every FR must have at least one acceptance criterion in Given/When/Then format
- Identify edge cases proactively — don't wait for QA
- In Passenger mode: draft these and present for review
- In Driver mode: present the template and guide the user through each

### Step 2: Non-Functional Requirements

Define NFRs across these dimensions:

```markdown
# Non-Functional Requirements

## Performance
- **NFR-PERF-001**: API response time p50 < [X]ms, p99 < [Y]ms
- **NFR-PERF-002**: Throughput: [X] requests per second
- **NFR-PERF-003**: Batch processing: [X] records in [Y] time

## Scalability
- **NFR-SCALE-001**: Support [X] concurrent users
- **NFR-SCALE-002**: Data volume: [X] GB/TB, growth rate [Y]/month
- **NFR-SCALE-003**: Horizontal scaling strategy: [auto-scale / manual]

## Reliability & Availability
- **NFR-REL-001**: Uptime SLA: [99.9% / 99.95% / 99.99%]
- **NFR-REL-002**: RTO (Recovery Time Objective): [X minutes/hours]
- **NFR-REL-003**: RPO (Recovery Point Objective): [X minutes/hours]
- **NFR-REL-004**: Failure handling: [circuit breaker / retry / fallback]

## Security
- **NFR-SEC-001**: Authentication: [OAuth2 / SAML / API Key / mTLS]
- **NFR-SEC-002**: Authorization: [RBAC / ABAC / Policy-based]
- **NFR-SEC-003**: Data encryption: [at-rest / in-transit / both]
- **NFR-SEC-004**: Compliance: [SOC2 / HIPAA / GDPR / PCI-DSS / None]
- **NFR-SEC-005**: Secret management: [Vault / AWS Secrets Manager / etc.]

## Observability
- **NFR-OBS-001**: Logging: [structured / centralized / retention period]
- **NFR-OBS-002**: Metrics: [key metrics to track]
- **NFR-OBS-003**: Tracing: [distributed tracing required? yes/no]
- **NFR-OBS-004**: Alerting: [what triggers alerts, who gets paged]

## Maintainability
- **NFR-MAINT-001**: Code coverage minimum: [80% / 90%]
- **NFR-MAINT-002**: Documentation requirements: [API docs / runbooks / ADRs]
- **NFR-MAINT-003**: Deployment frequency: [daily / weekly / on-demand]

## Data
- **NFR-DATA-001**: Data retention: [X days/months/years]
- **NFR-DATA-002**: Backup strategy: [frequency, method]
- **NFR-DATA-003**: Data consistency model: [strong / eventual]
```

**Rules:**
- Ask the user for target numbers — do NOT guess SLAs or performance targets
- If the user says "standard" or "normal", provide FAANG-typical defaults and confirm
- FAANG defaults for reference:
  - API latency: p50 < 50ms, p99 < 200ms
  - Availability: 99.95%+
  - Test coverage: 80%+
  - Deployment: multiple times per day

### Step 3: API Contracts (High-Level)

If the system exposes APIs, define them at a high level:

```markdown
## API Surface (Draft)

### API-001: [Endpoint Name]
- **Method**: GET | POST | PUT | DELETE
- **Path**: /api/v1/[resource]
- **Description**: [What it does]
- **Auth**: [Required auth type]
- **Request**: [Key fields]
- **Response**: [Key fields, status codes]
- **Rate Limit**: [If applicable]
```

This is a draft — full API specs come in the LLD phase.

### Step 4: Data Model (High-Level)

Identify key entities and their relationships:

```markdown
## Core Entities (Draft)

### Entity: [Name]
- **Key attributes**: [list]
- **Relationships**: [has-many, belongs-to, etc.]
- **Estimated volume**: [rows/records]
- **Access patterns**: [read-heavy, write-heavy, both]
```

Full data modeling happens in HLD/LLD.

### Step 5: Requirements Traceability Matrix

Create a traceability matrix linking business requirements → functional requirements → NFRs:

```markdown
| Business Req | Functional Req | NFR | Priority |
|-------------|---------------|-----|----------|
| US-001 | FR-001, FR-002 | NFR-PERF-001 | P0 |
| US-002 | FR-003 | NFR-SEC-001 | P0 |
```

### Step 6: Generate Artifacts

Write the following files:
- `project/phases/02-technical-spec/functional-requirements.md`
- `project/phases/02-technical-spec/non-functional-requirements.md`
- `project/phases/02-technical-spec/traceability-matrix.md`

### Step 7: Phase Gate

Before transitioning to Phase 3:
- [ ] All P0 user stories have corresponding functional requirements
- [ ] All functional requirements have acceptance criteria
- [ ] NFRs are defined with specific, measurable targets
- [ ] Traceability matrix is complete
- [ ] User has approved the technical specification
- [ ] Project tracker updated

Update tracker: Phase 2 → COMPLETED
Transition to Phase 3: High-Level Design.
