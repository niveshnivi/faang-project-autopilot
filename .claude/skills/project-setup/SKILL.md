# Phase 0: Project Setup & Intake

You are initializing a new engineering project. This phase configures the workspace, gathers context, and prepares the foundation for all subsequent phases.

## Objectives
- Gather the business requirement (accept vague input — refinement happens in Phase 1)
- Determine operating mode (Driver / Passenger)
- Identify existing context, constraints, and tooling
- Create the project directory structure and config
- Initialize the project tracker
- Validate required tools are available
- Configure communication integrations

## Step-by-Step Execution

### Step 1: Intake Interview

Ask the following questions. **Do not assume answers. Do not skip questions.**

```yaml
questions:
  - id: business_req
    question: "What is the business requirement or project idea?"
    note: "Can be a one-liner, a doc link, a Slack thread, or a conversation. We'll refine it in Phase 1."
    required: true

  - id: existing_context
    question: "Is there any existing context?"
    examples: "Previous designs, docs, prototypes, code repos, meeting notes, competitor analysis"
    required: false

  - id: mode
    question: "Do you want to be the Driver or Passenger?"
    options:
      - "Passenger: I drive — make recommendations, push forward, flag risks proactively"
      - "Driver: You drive — I provide structure and options, you make all decisions"
    required: true

  - id: cloud_provider
    question: "What is the target cloud provider?"
    options: ["AWS", "Azure", "GCP", "Multi-cloud", "TBD"]
    required: true

  - id: languages
    question: "Primary programming language(s)?"
    options: ["Java", "Python", "Go", "TypeScript", "Rust", "C++", "Other", "TBD"]
    required: true

  - id: existing_infra
    question: "Do existing deployment pipelines and infrastructure packages exist?"
    options:
      - "Yes — we have CI/CD, IaC templates, and service frameworks"
      - "Partial — some pieces exist, some don't"
      - "No — greenfield, need everything from scratch"
    follow_up_if_yes: "Please describe what exists (CI/CD tool, IaC tool, service mesh, etc.)"
    required: true

  - id: team
    question: "What's the team size and who are the key stakeholders?"
    required: false

  - id: deadlines
    question: "Are there hard deadlines or time constraints?"
    required: false

  - id: integrations
    question: "What communication channels should we use for escalation when stuck?"
    options: ["Slack", "Gmail", "Microsoft Teams", "None — in-conversation only"]
    required: true
```

### Step 2: Create Project Config

Generate `project/config.yaml`:

```yaml
project:
  name: "<derived from requirement>"
  description: "<one-line summary>"
  created_at: "<ISO timestamp>"
  mode: "passenger|driver"

cloud:
  provider: "<aws|azure|gcp|multi|tbd>"
  region: "<if known>"

languages:
  primary: "<language>"
  secondary: []

infrastructure:
  existing_pipelines: true|false|partial
  existing_details: "<description if any>"
  cicd_tool: "<if known>"
  iac_tool: "<if known>"

team:
  size: <number>
  stakeholders: []

constraints:
  deadlines: "<if any>"
  budget: "<if any>"
  compliance: "<if any>"

integrations:
  slack:
    enabled: false
    webhook_url: ""
    channel: ""
  gmail:
    enabled: false
    recipients: []
  teams:
    enabled: false
    webhook_url: ""

tracking:
  local: true
  github_sync: false
  github_repo: ""
```

### Step 3: Create Directory Structure

```bash
mkdir -p project/{phases/{01-requirements,02-technical-spec,03-hld/{diagrams,adr},04-lld/modules,05-implementation/modules,06-infra/{iac,cicd,pipelines}},tasks,integrations}
```

### Step 4: Initialize Tracker

Copy the tracker template to `project/tracker.md`. Set all phases to `NOT_STARTED`. Record the project name and start date.

### Step 5: Validate Tooling

Check for required tools:
```bash
# Core
git --version
gh --version

# Cloud CLI (based on provider)
aws --version    # if AWS
az --version     # if Azure
gcloud --version # if GCP

# Language toolchain (based on selection)
java -version    # if Java
python --version # if Python
go version       # if Go
node --version   # if TypeScript

# Optional
docker --version
terraform --version
kubectl version --client
```

Report status of each tool. Suggest installation commands for missing tools.

### Step 6: Configure Integrations

If the user selected Slack, Gmail, or Teams:
1. Guide them through obtaining credentials/webhook URLs
2. Store config in `project/integrations/config.yaml`
3. Send a test message to verify connectivity

### Step 7: Phase Gate

Before transitioning to Phase 1:
- [ ] `project/config.yaml` exists and is complete
- [ ] `project/tracker.md` is initialized
- [ ] Directory structure is created
- [ ] Required tools are validated (or gaps documented)
- [ ] Integrations are configured (or explicitly skipped)
- [ ] User has approved the setup

Update tracker: Phase 0 → COMPLETED
Transition to Phase 1: Business Requirements & Scoping
