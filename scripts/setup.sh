#!/usr/bin/env bash
#
# FAANG Project Autopilot — Setup Script
# Initializes a new project workspace with all required structure.
#
# Usage:
#   ./scripts/setup.sh [project-name]
#
# This script:
#   1. Creates the project directory structure
#   2. Copies templates
#   3. Initializes local git repo
#   4. Optionally creates remote GitHub repo
#   5. Validates required tools
#   6. Sets up pre-commit hooks

set -euo pipefail

# ---------------------------------------------------------------------------
# Colors
# ---------------------------------------------------------------------------
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

info() { echo -e "${BLUE}[INFO]${NC} $1"; }
ok()   { echo -e "${GREEN}[OK]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
err()  { echo -e "${RED}[ERROR]${NC} $1"; }

# ---------------------------------------------------------------------------
# Parse Args
# ---------------------------------------------------------------------------
PROJECT_NAME="${1:-}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"

if [ -z "$PROJECT_NAME" ]; then
    echo ""
    echo "FAANG Project Autopilot — Setup"
    echo "================================"
    echo ""
    read -p "Enter project name (kebab-case): " PROJECT_NAME
fi

PROJECT_DIR="project"

info "Setting up project: $PROJECT_NAME"

# ---------------------------------------------------------------------------
# Create Directory Structure
# ---------------------------------------------------------------------------
info "Creating directory structure..."

mkdir -p "$PROJECT_DIR"/{phases/{01-requirements,02-technical-spec,03-hld/{diagrams,adr},04-lld/modules,05-implementation/modules,06-infra/{iac,cicd,pipelines}},tasks,integrations}

ok "Directory structure created"

# ---------------------------------------------------------------------------
# Copy Templates
# ---------------------------------------------------------------------------
info "Initializing templates..."

# Project tracker
sed "s/{{PROJECT_NAME}}/$PROJECT_NAME/g; s/{{DATE}}/$(date +%Y-%m-%d)/g; s/{{MODE}}/TBD/g" \
    "$REPO_ROOT/templates/project-tracker.md" > "$PROJECT_DIR/tracker.md"

# Task index
sed "s/{{PROJECT_NAME}}/$PROJECT_NAME/g" \
    "$REPO_ROOT/templates/task-tracker.md" > "$PROJECT_DIR/tasks/task-index.md"

# Config
sed "s/{{PROJECT_NAME}}/$PROJECT_NAME/g" \
    "$REPO_ROOT/templates/config-template.yaml" > "$PROJECT_DIR/config.yaml" 2>/dev/null || \
    cp "$REPO_ROOT/templates/config-template.yaml" "$PROJECT_DIR/config.yaml"

ok "Templates initialized"

# ---------------------------------------------------------------------------
# Initialize Git (Local)
# ---------------------------------------------------------------------------
if [ ! -d ".git" ]; then
    info "Initializing local git repository..."
    git init -b main
    ok "Git initialized (branch: main)"
else
    ok "Git already initialized"
fi

# Create .gitignore if not exists
if [ ! -f ".gitignore" ]; then
    cat > .gitignore << 'EOF'
# Dependencies
node_modules/
venv/
.venv/
__pycache__/
*.pyc

# IDE
.idea/
.vscode/
*.swp
*.swo

# Build
dist/
build/
target/
*.egg-info/

# Environment
.env
.env.local
*.env

# Secrets
credentials.json
token.json
*.pem
*.key

# OS
.DS_Store
Thumbs.db

# Project-specific
project/integrations/config.yaml
EOF
    ok ".gitignore created"
fi

# ---------------------------------------------------------------------------
# Remote Repository (Optional)
# ---------------------------------------------------------------------------
echo ""
read -p "Create a remote GitHub repository? (y/N): " CREATE_REMOTE

if [[ "$CREATE_REMOTE" =~ ^[Yy]$ ]]; then
    if command -v gh &> /dev/null; then
        read -p "GitHub org/username: " GH_ORG
        read -p "Repository visibility (public/private): " VISIBILITY

        gh repo create "$GH_ORG/$PROJECT_NAME" \
            --"$VISIBILITY" \
            --description "Project managed by FAANG Project Autopilot" \
            --source . \
            --push

        # Set up branch protection
        info "Setting up branch protection..."
        gh api "repos/$GH_ORG/$PROJECT_NAME/branches/main/protection" \
            -X PUT \
            -f required_status_checks='{"strict":true,"contexts":[]}' \
            -F enforce_admins=true \
            -f required_pull_request_reviews='{"required_approving_review_count":1}' \
            2>/dev/null || warn "Could not set branch protection (may need admin access)"

        # Create labels
        info "Creating project labels..."
        for label in "phase:requirements:0E8A16" "phase:design:1D76DB" "phase:implementation:5319E7" \
                     "phase:infra:D93F0B" "priority:P0:B60205" "priority:P1:FBCA04" "priority:P2:0E8A16" \
                     "size:S:C5DEF5" "size:M:BFD4F2" "size:L:0075CA" "status:blocked:E01E5A"; do
            IFS=':' read -r name color <<< "${label#*:}"
            full_name="${label%%:*}:${name}"
            gh label create "$full_name" --color "$color" 2>/dev/null || true
        done

        ok "Remote repository created: $GH_ORG/$PROJECT_NAME"

        # Create develop branch
        git checkout -b develop
        git push -u origin develop
        git checkout main
        ok "Branch 'develop' created and pushed"
    else
        warn "gh CLI not installed. Skipping remote setup."
        warn "Install: https://cli.github.com/"
    fi
fi

# ---------------------------------------------------------------------------
# Validate Tools
# ---------------------------------------------------------------------------
echo ""
info "Validating tools..."

check_tool() {
    local name="$1"
    local cmd="$2"
    if command -v "$cmd" &> /dev/null; then
        local version
        version=$($cmd --version 2>&1 | head -1)
        ok "$name: $version"
        return 0
    else
        warn "$name: NOT FOUND"
        return 1
    fi
}

MISSING=0
check_tool "Git" "git" || ((MISSING++))
check_tool "GitHub CLI" "gh" || ((MISSING++))
check_tool "Docker" "docker" || ((MISSING++))
check_tool "Python" "python3" || ((MISSING++))
check_tool "Node.js" "node" || ((MISSING++))

# Cloud CLIs (optional)
echo ""
info "Cloud CLIs (at least one recommended):"
check_tool "AWS CLI" "aws" || true
check_tool "Azure CLI" "az" || true
check_tool "Google Cloud CLI" "gcloud" || true

if [ "$MISSING" -gt 0 ]; then
    warn "$MISSING required tool(s) missing. Some features may not work."
else
    ok "All required tools found!"
fi

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
echo ""
echo "========================================"
echo -e "${GREEN}Setup Complete!${NC}"
echo "========================================"
echo ""
echo "Project: $PROJECT_NAME"
echo "Location: $(pwd)/$PROJECT_DIR"
echo ""
echo "Next steps:"
echo "  1. Edit project/config.yaml with your project settings"
echo "  2. Configure integrations (Slack/Gmail/Teams) if desired"
echo "  3. Start Phase 0 with: /project-setup"
echo ""
echo "Or in Claude Code:"
echo "  claude 'Read the orchestrator skill and start a new project'"
echo ""
