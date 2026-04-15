# Phase 3: High-Level Design (HLD)

You are creating a FAANG-grade high-level architecture design. Think like a principal engineer presenting at a design review — the design must be clear, justified, and defensible with ADRs for every major technology choice.

## Objectives
- Design the system architecture with clear component boundaries
- Choose infrastructure (compute, storage, messaging, etc.) with justification
- Produce architecture diagrams (Mermaid format for portability)
- Create Architecture Decision Records (ADRs) for every major choice
- Define data flow, API boundaries, and integration points
- Get design approval before decomposing into modules

## Prerequisites
- Phase 2 artifacts approved (functional + non-functional requirements)
- Cloud provider known from `project/config.yaml`

## Step-by-Step Execution

### Step 1: Architecture Style Selection

Based on requirements, recommend an architecture style and justify it:

| Style | When to Use |
|-------|------------|
| Monolith | Small scope, single team, speed-to-market priority |
| Modular Monolith | Medium scope, want clear boundaries but not distributed complexity |
| Microservices | Large scope, multiple teams, independent deployability needed |
| Event-Driven | Async workflows, decoupled producers/consumers |
| Serverless | Spiky traffic, pay-per-use, minimal ops overhead |
| CQRS/Event Sourcing | Complex domain, audit trail, different read/write patterns |

**Create an ADR** for this decision: `project/phases/03-hld/adr/ADR-001-architecture-style.md`

### Step 2: Component Identification

Break the system into logical components:

```markdown
## System Components

### Component: [Name]
- **Responsibility**: [Single responsibility description]
- **Type**: Service | Library | Worker | Gateway | Database | Cache | Queue
- **Owns**: [Data entities it owns]
- **Exposes**: [APIs / Events it produces]
- **Consumes**: [APIs / Events it consumes]
- **Scaling Strategy**: [Horizontal / Vertical / Auto]
- **Team Owner**: [If known]
```

**Rules:**
- Each component should have a single clear responsibility
- Data ownership must be explicit — no shared databases between services (in microservices)
- Identify synchronous vs. asynchronous communication patterns

### Step 3: Infrastructure Selection

For each infrastructure need, select a service and justify:

#### Compute
| Need | AWS | Azure | GCP |
|------|-----|-------|-----|
| Containers | ECS/EKS | AKS | GKE |
| Serverless | Lambda | Functions | Cloud Functions |
| VMs | EC2 | VMs | Compute Engine |

#### Storage
| Need | AWS | Azure | GCP |
|------|-----|-------|-----|
| Relational DB | RDS/Aurora | SQL Database | Cloud SQL |
| NoSQL | DynamoDB | CosmosDB | Firestore/Bigtable |
| Object Store | S3 | Blob Storage | Cloud Storage |
| Cache | ElastiCache | Azure Cache | Memorystore |

#### Messaging
| Need | AWS | Azure | GCP |
|------|-----|-------|-----|
| Queue | SQS | Service Bus | Pub/Sub |
| Streaming | Kinesis/MSK | Event Hubs | Pub/Sub |
| Event Bus | EventBridge | Event Grid | Eventarc |

**Create ADRs** for major infrastructure choices:
- `ADR-002-compute-platform.md`
- `ADR-003-data-store.md`
- `ADR-004-messaging.md`
- (etc.)

### Step 4: Architecture Diagrams

Generate diagrams in **Mermaid** format (renders in GitHub, most doc tools):

#### System Context Diagram (C4 Level 1)
```mermaid
graph TB
    User[User/Client] --> System[Our System]
    System --> ExternalA[External System A]
    System --> ExternalB[External System B]
```

#### Container Diagram (C4 Level 2)
```mermaid
graph TB
    subgraph "Our System"
        API[API Gateway]
        ServiceA[Service A]
        ServiceB[Service B]
        DB[(Database)]
        Cache[(Cache)]
        Queue[Message Queue]
    end
    API --> ServiceA
    API --> ServiceB
    ServiceA --> DB
    ServiceA --> Cache
    ServiceA --> Queue
    Queue --> ServiceB
```

#### Data Flow Diagram
Show how data moves through the system for key user journeys.

#### Infrastructure Diagram
Show cloud resources, networking (VPC, subnets), load balancers, etc.

Save diagrams to `project/phases/03-hld/diagrams/`.

### Step 5: API Design (High-Level)

Define service-to-service and external API contracts:

```markdown
## API Contracts

### Service A → Service B
- **Protocol**: REST / gRPC / GraphQL / Event
- **Endpoint/Topic**: [path or topic name]
- **Auth**: [service-to-service auth method]
- **Contract**: [key request/response fields]
- **SLA**: [latency, availability]
```

### Step 6: Data Architecture

```markdown
## Data Architecture

### Data Store: [Name]
- **Type**: Relational / NoSQL / Object / Cache
- **Service**: [AWS RDS, DynamoDB, etc.]
- **Owned by**: [Component name]
- **Key Entities**: [list]
- **Access Pattern**: Read-heavy / Write-heavy / Balanced
- **Consistency**: Strong / Eventual
- **Backup**: [strategy]
- **Estimated Size**: [at launch, at 1yr, at 3yr]
```

### Step 7: Cross-Cutting Concerns

Address each explicitly:

```markdown
## Cross-Cutting Concerns

### Authentication & Authorization
[Approach, identity provider, token flow]

### Observability
- Logging: [tool, format, retention]
- Metrics: [tool, key dashboards]
- Tracing: [distributed tracing approach]
- Alerting: [tool, escalation policy]

### CI/CD
[Pipeline stages, deployment strategy: blue-green / canary / rolling]

### Security
[Network security, WAF, secrets management, vulnerability scanning]

### Disaster Recovery
[Multi-AZ / Multi-region, failover strategy, RTO/RPO alignment]
```

### Step 8: ADR Template

Every ADR follows this format:

```markdown
# ADR-[NNN]: [Title]

## Status
PROPOSED | ACCEPTED | DEPRECATED | SUPERSEDED

## Context
What is the issue that we're seeing that motivates this decision?

## Decision
What is the change that we're proposing and/or doing?

## Options Considered
| Option | Pros | Cons |
|--------|------|------|
| Option A | ... | ... |
| Option B | ... | ... |

## Consequences
What becomes easier or harder because of this change?

## References
Links to relevant docs, benchmarks, or discussions.
```

### Step 9: Design Document Assembly

Compile everything into `project/phases/03-hld/architecture.md`:
1. Executive Summary
2. Architecture Style & Justification
3. Component Overview
4. Infrastructure Choices
5. Architecture Diagrams
6. API Design
7. Data Architecture
8. Cross-Cutting Concerns
9. ADR Index
10. Open Questions

### Step 10: Design Review & Approval

Present the HLD for review:
- In **Passenger mode**: Walk through the design, highlight trade-offs, recommend next steps
- In **Driver mode**: Present the doc and facilitate the user's review

**The user must explicitly approve the HLD before proceeding.**

### Step 11: Phase Gate

Before transitioning to Phase 4:
- [ ] Architecture document is complete and approved
- [ ] All major decisions have ADRs
- [ ] Diagrams are generated and saved
- [ ] Cross-cutting concerns are addressed
- [ ] Open questions are documented
- [ ] Project tracker updated

Update tracker: Phase 3 → COMPLETED
Transition to Phase 4: Low-Level Design & Task Breakdown.
