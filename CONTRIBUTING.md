# Contributing to FAANG Project Autopilot

Thanks for your interest in contributing! This project thrives on community input — whether it's new skills, better templates, additional integrations, or bug fixes.

## Getting Started

1. Fork the repo
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/faang-project-autopilot.git`
3. Create a branch: `git checkout -b feature/your-feature`
4. Make your changes
5. Test your changes (see below)
6. Push and open a PR

## What to Contribute

### Skills (`.claude/skills/`)
The heart of the framework. Each skill is a `SKILL.md` file that instructs a Claude agent how to execute a specific phase or task.

**When writing a skill:**
- Be explicit — Claude follows instructions literally. Ambiguity leads to inconsistency.
- Include step-by-step execution flow with numbered steps.
- Define a **phase gate** at the end with a checklist of required artifacts.
- Support both Driver and Passenger modes where applicable.
- Use structured templates (markdown tables, code blocks) for artifacts.

### Templates (`templates/`)
Document templates that get populated during project execution.

**When adding a template:**
- Use `{{PLACEHOLDER}}` syntax for dynamic values.
- Keep templates language/cloud-agnostic unless they're in a provider-specific directory.
- Include comments explaining what each section is for.

### Integrations (`integrations/`)
Communication hooks for Slack, Gmail, Teams, or new platforms.

**When adding an integration:**
- Use only Python stdlib where possible (urllib, json, email). Minimize dependencies.
- Include a CLI interface (`argparse`) so it works standalone.
- Provide both a client class and message builder functions.
- Support loading config from both environment variables and `project/config.yaml`.
- Always include a `test` command for connection verification.

### MCP Servers (`mcp/`)
MCP protocol servers that expose tools to Claude agents.

**When adding an MCP server:**
- Follow the MCP JSON-RPC protocol (stdio transport).
- Register tools with clear descriptions and JSON Schema input definitions.
- Include error handling — agents need clear error messages.

## Code Standards

- **Python**: Python 3.10+, type hints, docstrings on public functions.
- **Markdown**: Use ATX-style headers (`#`), fenced code blocks, and standard table syntax.
- **YAML**: 2-space indent, no tabs.
- **Shell**: Use `set -euo pipefail`, quote variables, use `shellcheck` if available.

## Testing Your Changes

### Skills
The best test is to actually use the skill with Claude Code:
```bash
claude "Read .claude/skills/your-skill/SKILL.md and execute it for a test scenario"
```

Verify that:
- The skill produces the expected artifacts
- Phase gates work (all checklist items are checkable)
- Both Driver and Passenger mode instructions are clear

### Integrations
```bash
# Slack
python integrations/slack/slack_bot.py test

# Gmail
python integrations/gmail/gmail_hook.py auth  # then test

# Teams
python integrations/teams/teams_webhook.py test
```

### MCP Server
```bash
# Start the server and verify it responds to initialize
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python mcp/tracker-server/server.py
```

## Pull Request Guidelines

- **Keep PRs focused** — one feature or fix per PR.
- **Describe what and why** — not just what you changed, but why it matters.
- **Update the README** if you're adding new skills, integrations, or features.
- **Test with Claude** — if you changed a skill, show that it works.

## Commit Messages

Use conventional commits:
```
feat: add PagerDuty integration for on-call escalation
fix: tracker sync creates duplicate GitHub issues
docs: add example for multi-cloud HLD
refactor: extract common message builder interface
```

## Questions?

Open an issue with the `question` label. We're happy to help.
