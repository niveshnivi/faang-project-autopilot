# Example: Real-Time Notification System

This walkthrough shows how the FAANG Project Autopilot handles a typical ambiguous requirement end-to-end.

## The Input

> "We need a notification system for our e-commerce platform. Customers should get notified about their orders."

That's it. Vague. Exactly what the framework is built for.

## What Happens

### Phase 0: Setup
The orchestrator asks:
- Mode? → **Passenger** (Claude drives)
- Cloud? → **AWS**
- Language? → **Java (Spring Boot)**
- Existing infra? → **Partial** (have CI/CD, no IaC)
- Integrations? → **Slack**

Creates project structure, initializes tracker.

### Phase 1: Requirements
Claude asks clarifying questions:
- Who gets notified? → End customers
- What events trigger notifications? → Order placed, shipped, delivered, returned
- What channels? → Email (MVP), Push (Phase 2), SMS (Phase 3)
- Volume? → 10K orders/day, 3-4 notifications per order

Produces: `business-requirements.md` with 8 user stories, scope boundaries, risk register.

### Phase 2: Technical Spec
Derives 15 functional requirements from user stories. Defines NFRs:
- Latency: email sent within 30s of event
- Throughput: 500 notifications/minute
- Availability: 99.95%
- Retry policy: 3 attempts with exponential backoff

### Phase 3: HLD
Architecture: Event-driven microservice

```
Order Service → SQS → Notification Service → SES (email)
                                           → SNS (push, future)
```

ADRs created for:
- ADR-001: Event-driven over synchronous (decoupling)
- ADR-002: SQS over Kinesis (simpler, sufficient throughput)
- ADR-003: SES over SendGrid (AWS-native, cost)

### Phase 4: LLD
7 modules identified:
1. Event Consumer (SQS listener)
2. Template Engine (email templates)
3. Notification Router (channel selection)
4. Email Sender (SES integration)
5. Retry Handler (DLQ processing)
6. Preference Service (user opt-in/out)
7. Notification Log (audit trail)

14 tickets generated, organized into 3 implementation waves.

### Phase 5: Implementation
Wave 1 (parallel): Modules 2, 6, 7 (no dependencies)
Wave 2 (parallel): Modules 1, 3 (depend on templates)
Wave 3 (sequential): Modules 4, 5 (integration)

Each module gets: source code, unit tests (>80%), integration tests, docs.

### Phase 6: Infra
- CDK stacks for SQS, SES, DynamoDB, ECS
- GitHub Actions CI/CD (lint → test → build → deploy)
- CloudWatch dashboards + alarms
- Canary deployment to production

## Result
From one vague sentence → production-ready notification service in ~40 tracked tasks across 7 modules, with full documentation, tests, and automated deployment.
