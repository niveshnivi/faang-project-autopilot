# Phase 6: Infrastructure & CI/CD

You are setting up production-grade infrastructure and deployment pipelines. This phase can run in parallel with implementation (Wave 1 of Phase 5) if infra is greenfield. Think like a platform engineer at a FAANG company — everything is codified, reproducible, and automated.

## Objectives
- Set up local development workspace and remote repository
- Define Infrastructure as Code (IaC) for all cloud resources
- Build CI/CD pipelines (build, test, deploy)
- Configure environments (dev, staging, production)
- Set up monitoring, alerting, and observability
- Ensure deployment is automated, safe, and rollback-capable

## Prerequisites
- Phase 3 HLD approved (infrastructure choices known)
- `project/config.yaml` has cloud provider and infra details
- Knowledge of whether pipelines already exist (from Phase 0 intake)

## Step-by-Step Execution

### Step 1: Repository & Workspace Setup

#### Local Workspace
```bash
# Initialize the local repo
git init [project-name]
cd [project-name]

# Set up branch strategy
git checkout -b main
git checkout -b develop

# Create .gitignore (language-appropriate)
# Create .editorconfig
# Create pre-commit hooks
```

#### Remote Repository
```bash
# Create remote repo
gh repo create [org/project-name] --private --description "[description]"

# Push initial structure
git remote add origin [repo-url]
git push -u origin main
git push -u origin develop

# Configure branch protection
gh api repos/[org]/[project-name]/branches/main/protection -X PUT \
  -f required_status_checks='{"strict":true,"contexts":["ci/build","ci/test"]}' \
  -f enforce_admins=true \
  -f required_pull_request_reviews='{"required_approving_review_count":1}'

# Set up GitHub labels for tracking
gh label create "phase:requirements" --color "0E8A16"
gh label create "phase:design" --color "1D76DB"
gh label create "phase:implementation" --color "5319E7"
gh label create "phase:infra" --color "D93F0B"
gh label create "priority:P0" --color "B60205"
gh label create "priority:P1" --color "FBCA04"
gh label create "priority:P2" --color "0E8A16"
gh label create "size:S" --color "C5DEF5"
gh label create "size:M" --color "BFD4F2"
gh label create "size:L" --color "0075CA"
```

#### Branch Strategy
```markdown
## Git Branching Strategy

### Branches
- `main` — production-ready code, protected
- `develop` — integration branch for features
- `feature/TICKET-xxx-description` — feature branches from develop
- `hotfix/TICKET-xxx-description` — hotfixes from main
- `release/vX.Y.Z` — release candidates

### Flow
1. Developer creates `feature/TICKET-xxx` from `develop`
2. Implements, tests, pushes
3. Opens PR to `develop` — requires CI pass + 1 review
4. After sprint/wave, `develop` merges to `release/vX.Y.Z`
5. Release branch deployed to staging for validation
6. Release branch merged to `main` and tagged
7. `main` auto-deploys to production
```

### Step 2: Determine Infra Approach

Ask the user (if not already answered in Phase 0):

```yaml
infra_questions:
  - existing_pipelines: "Do CI/CD pipelines already exist?"
  - existing_iac: "Is there existing IaC (CDK/Terraform/CloudFormation/Pulumi)?"
  - existing_service_framework: "Is there a service framework/template to bootstrap from?"
  - container_orchestration: "Kubernetes, ECS, or serverless?"
  - environments: "How many environments? (dev/staging/prod minimum)"
```

### Step 3: Infrastructure as Code

Based on cloud provider from config:

#### AWS (CDK/Terraform)
```
project/phases/06-infra/iac/
├── environments/
│   ├── dev.tfvars
│   ├── staging.tfvars
│   └── prod.tfvars
├── modules/
│   ├── networking/        # VPC, subnets, security groups
│   ├── compute/           # ECS/EKS/Lambda
│   ├── storage/           # RDS, DynamoDB, S3
│   ├── messaging/         # SQS, SNS, EventBridge
│   ├── monitoring/        # CloudWatch, X-Ray
│   └── security/          # IAM, KMS, WAF
├── main.tf
├── variables.tf
├── outputs.tf
└── backend.tf
```

#### Azure (Bicep/Terraform)
```
project/phases/06-infra/iac/
├── environments/
│   ├── dev.parameters.json
│   ├── staging.parameters.json
│   └── prod.parameters.json
├── modules/
│   ├── networking/
│   ├── compute/
│   ├── storage/
│   ├── messaging/
│   └── monitoring/
├── main.bicep
└── parameters.bicep
```

#### GCP (Terraform)
```
[Similar structure adapted for GCP services]
```

### Step 4: CI/CD Pipeline

#### GitHub Actions (Default)

Create `.github/workflows/`:

**ci.yml — Continuous Integration**
```yaml
name: CI
on:
  pull_request:
    branches: [develop, main]
  push:
    branches: [develop]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Lint
        run: [lint-command]

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Unit Tests
        run: [test-command] --coverage
      - name: Coverage Check
        run: [coverage-check >= 80%]

  build:
    runs-on: ubuntu-latest
    needs: [lint, test]
    steps:
      - uses: actions/checkout@v4
      - name: Build
        run: [build-command]
      - name: Build Docker Image
        run: docker build -t [image-name] .

  integration-test:
    runs-on: ubuntu-latest
    needs: [build]
    steps:
      - name: Integration Tests
        run: [integration-test-command]

  security-scan:
    runs-on: ubuntu-latest
    needs: [build]
    steps:
      - name: Dependency Scan
        run: [dependency-scan-command]
      - name: SAST
        run: [sast-command]
```

**cd-staging.yml — Deploy to Staging**
```yaml
name: Deploy Staging
on:
  push:
    branches: [release/*]

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - name: Deploy to Staging
        run: [deploy-command --env staging]
      - name: Smoke Tests
        run: [smoke-test-command]
      - name: Notify
        run: [notification-command "Deployed to staging"]
```

**cd-prod.yml — Deploy to Production**
```yaml
name: Deploy Production
on:
  push:
    branches: [main]
    tags: ['v*']

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: production
    steps:
      - name: Deploy (Canary/Blue-Green)
        run: [deploy-command --env prod --strategy canary]
      - name: Health Check
        run: [health-check-command]
      - name: Progressive Rollout
        run: [rollout-command --percentage 10,25,50,100]
      - name: Notify
        run: [notification-command "Deployed to production"]
```

### Step 5: Local Development Environment

Create a `docker-compose.yml` for local development:

```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8080:8080"
    environment:
      - ENV=local
    depends_on:
      - db
      - cache
      - queue

  db:
    image: postgres:15  # or mysql, etc.
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: [name]
      POSTGRES_USER: local
      POSTGRES_PASSWORD: local

  cache:
    image: redis:7
    ports:
      - "6379:6379"

  queue:
    image: localstack/localstack  # or rabbitmq, kafka, etc.
    ports:
      - "4566:4566"
```

Create a `Makefile` for common operations:

```makefile
.PHONY: setup build test lint run deploy

setup:
	[install dependencies]
	[setup pre-commit hooks]
	docker-compose up -d

build:
	[build-command]

test:
	[test-command] --coverage

test-integration:
	[integration-test-command]

lint:
	[lint-command]

run:
	[run-command]

deploy-%:
	[deploy-command --env $*]
```

### Step 6: Observability Setup

```markdown
## Monitoring & Alerting

### Dashboards
- Service health (request rate, error rate, latency)
- Infrastructure metrics (CPU, memory, disk, network)
- Business metrics (from NFRs)

### Alerts
| Alert | Condition | Severity | Notification |
|-------|-----------|----------|-------------|
| High Error Rate | >1% 5xx in 5min | P1 | PagerDuty + Slack |
| High Latency | p99 > 500ms for 5min | P2 | Slack |
| Low Disk Space | <20% remaining | P2 | Slack |
| Deployment Failed | deploy job failed | P1 | Slack + Email |

### Runbook
For each alert, create a runbook in `docs/runbooks/`:
- What the alert means
- How to investigate
- Common fixes
- Escalation path
```

### Step 7: Phase Gate

Before marking the project as deployment-ready:
- [ ] Local repo initialized with proper branch strategy
- [ ] Remote repo created with branch protection
- [ ] IaC templates created for all environments
- [ ] CI pipeline runs: lint, test, build, security scan
- [ ] CD pipeline deploys to staging and production
- [ ] Local development environment works (docker-compose up)
- [ ] Monitoring and alerting configured
- [ ] Runbooks created for critical alerts
- [ ] Project tracker updated

Update tracker: Phase 6 → COMPLETED
Project status: DEPLOYMENT READY
