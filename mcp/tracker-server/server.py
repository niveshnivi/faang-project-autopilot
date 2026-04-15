"""
MCP Server for FAANG Project Autopilot — Project Tracker

Exposes project tracking as MCP tools so Claude agents can read/update
project status, manage tasks, and sync with GitHub Issues.

Run: python server.py
Or add to Claude Code MCP config.
"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

# ---------------------------------------------------------------------------
# Tracker State
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "."))
TRACKER_PATH = PROJECT_ROOT / "project" / "tracker.md"
TASK_INDEX_PATH = PROJECT_ROOT / "project" / "tasks" / "task-index.md"
TASKS_DIR = PROJECT_ROOT / "project" / "tasks"
CONFIG_PATH = PROJECT_ROOT / "project" / "config.yaml"

PHASES = [
    "0. Project Setup",
    "1. Business Requirements",
    "2. Technical Spec",
    "3. High-Level Design",
    "4. Low-Level Design",
    "5. Implementation",
    "6. Infra & CI/CD",
]

VALID_PHASE_STATUSES = ["NOT_STARTED", "IN_PROGRESS", "BLOCKED", "REVIEW", "COMPLETED"]
VALID_TASK_STATUSES = ["OPEN", "IN_PROGRESS", "IN_REVIEW", "BLOCKED", "COMPLETED"]


# ---------------------------------------------------------------------------
# MCP Protocol (stdio JSON-RPC)
# ---------------------------------------------------------------------------

def send_response(id: Any, result: Any):
    """Send a JSON-RPC response."""
    response = {"jsonrpc": "2.0", "id": id, "result": result}
    msg = json.dumps(response)
    sys.stdout.write(f"Content-Length: {len(msg)}\r\n\r\n{msg}")
    sys.stdout.flush()


def send_error(id: Any, code: int, message: str):
    """Send a JSON-RPC error."""
    response = {
        "jsonrpc": "2.0",
        "id": id,
        "error": {"code": code, "message": message}
    }
    msg = json.dumps(response)
    sys.stdout.write(f"Content-Length: {len(msg)}\r\n\r\n{msg}")
    sys.stdout.flush()


# ---------------------------------------------------------------------------
# Tool Implementations
# ---------------------------------------------------------------------------

def get_project_status() -> dict:
    """Get current project status from tracker.md"""
    if not TRACKER_PATH.exists():
        return {"error": "Tracker not initialized. Run project setup first."}

    content = TRACKER_PATH.read_text()
    phases = {}
    for line in content.split("\n"):
        for phase in PHASES:
            if phase in line:
                parts = [p.strip() for p in line.split("|") if p.strip()]
                if len(parts) >= 5:
                    phases[phase] = {
                        "status": parts[1] if len(parts) > 1 else "UNKNOWN",
                        "started": parts[2] if len(parts) > 2 else "—",
                        "completed": parts[3] if len(parts) > 3 else "—",
                    }

    # Count tasks
    task_counts = {"OPEN": 0, "IN_PROGRESS": 0, "IN_REVIEW": 0, "BLOCKED": 0, "COMPLETED": 0}
    if TASKS_DIR.exists():
        for task_file in TASKS_DIR.glob("TASK-*.md"):
            content = task_file.read_text()
            for status in VALID_TASK_STATUSES:
                if f"**Status**: {status}" in content:
                    task_counts[status] = task_counts.get(status, 0) + 1
                    break

    return {"phases": phases, "task_counts": task_counts, "tracker_path": str(TRACKER_PATH)}


def update_phase_status(phase_number: int, status: str) -> dict:
    """Update a phase's status in tracker.md"""
    if status not in VALID_PHASE_STATUSES:
        return {"error": f"Invalid status: {status}. Must be one of: {VALID_PHASE_STATUSES}"}

    if not TRACKER_PATH.exists():
        return {"error": "Tracker not initialized."}

    content = TRACKER_PATH.read_text()
    phase_name = PHASES[phase_number] if phase_number < len(PHASES) else None
    if not phase_name:
        return {"error": f"Invalid phase number: {phase_number}"}

    # Update the phase line in the markdown table
    lines = content.split("\n")
    updated = False
    now = datetime.now().strftime("%Y-%m-%d")

    for i, line in enumerate(lines):
        if phase_name in line and "|" in line:
            parts = [p.strip() for p in line.split("|")]
            # Find the status column and update it
            for j, part in enumerate(parts):
                if part in VALID_PHASE_STATUSES or part == "NOT_STARTED":
                    parts[j] = status
                    if status == "IN_PROGRESS" and "—" in parts[j+1] if j+1 < len(parts) else True:
                        # Set start date
                        if j + 1 < len(parts) and parts[j+1] == "—":
                            parts[j+1] = now
                    if status == "COMPLETED" and j + 2 < len(parts):
                        parts[j+2] = now
                    break
            lines[i] = " | ".join(parts)
            updated = True
            break

    if updated:
        # Add to activity log
        activity_line = f"| {now} | Phase {phase_number} ({phase_name}) → {status} |"
        for i, line in enumerate(lines):
            if "Recent Activity" in line:
                # Find the table after this header and append
                for j in range(i+1, len(lines)):
                    if lines[j].startswith("|") and "—" not in lines[j]:
                        continue
                    lines.insert(j, activity_line)
                    break
                break

        TRACKER_PATH.write_text("\n".join(lines))
        return {"success": True, "phase": phase_name, "status": status}

    return {"error": "Could not find phase in tracker"}


def create_task(
    task_id: str,
    title: str,
    phase: str,
    module: str = "",
    priority: str = "P1",
    size: str = "M",
    description: str = "",
    acceptance_criteria: list = None,
    dependencies: dict = None,
) -> dict:
    """Create a new task/ticket."""
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    task_path = TASKS_DIR / f"{task_id}.md"

    if task_path.exists():
        return {"error": f"Task {task_id} already exists"}

    now = datetime.now().strftime("%Y-%m-%d")
    ac_text = "\n".join(f"- [ ] {c}" for c in (acceptance_criteria or []))
    deps = dependencies or {}

    content = f"""# {task_id}: {title}

## Metadata
- **Phase**: {phase}
- **Module**: {module}
- **Priority**: {priority}
- **Size**: {size}
- **Status**: OPEN
- **Assignee**: —
- **GitHub Issue**: —
- **Created**: {now}
- **Updated**: {now}

## Description
{description}

## Acceptance Criteria
{ac_text}
- [ ] Unit tests written and passing (coverage > 80%)
- [ ] Code reviewed and approved

## Dependencies
- **Blocked by**: {deps.get('blocked_by', '—')}
- **Blocks**: {deps.get('blocks', '—')}
"""

    task_path.write_text(content)
    return {"success": True, "task_id": task_id, "path": str(task_path)}


def update_task_status(task_id: str, status: str, notes: str = "") -> dict:
    """Update a task's status."""
    if status not in VALID_TASK_STATUSES:
        return {"error": f"Invalid status. Must be one of: {VALID_TASK_STATUSES}"}

    task_path = TASKS_DIR / f"{task_id}.md"
    if not task_path.exists():
        return {"error": f"Task {task_id} not found"}

    content = task_path.read_text()
    content = re.sub(r"\*\*Status\*\*: \w+", f"**Status**: {status}", content)
    content = re.sub(
        r"\*\*Updated\*\*: [\d-]+",
        f"**Updated**: {datetime.now().strftime('%Y-%m-%d')}",
        content
    )
    task_path.write_text(content)

    return {"success": True, "task_id": task_id, "status": status}


def list_tasks(filter_status: Optional[str] = None) -> dict:
    """List all tasks, optionally filtered by status."""
    if not TASKS_DIR.exists():
        return {"tasks": [], "count": 0}

    tasks = []
    for task_file in sorted(TASKS_DIR.glob("TASK-*.md")):
        content = task_file.read_text()
        task = {"id": task_file.stem, "file": str(task_file)}

        # Parse metadata
        for line in content.split("\n"):
            if line.startswith("# TASK-"):
                task["title"] = line.split(": ", 1)[1] if ": " in line else ""
            for field in ["Phase", "Module", "Priority", "Size", "Status", "Assignee"]:
                if f"**{field}**:" in line:
                    task[field.lower()] = line.split(f"**{field}**: ")[1].strip()

        if filter_status and task.get("status") != filter_status:
            continue

        tasks.append(task)

    return {"tasks": tasks, "count": len(tasks)}


def sync_to_github() -> dict:
    """Sync local tasks to GitHub Issues."""
    result = {"created": [], "updated": [], "errors": []}

    tasks = list_tasks()
    for task in tasks.get("tasks", []):
        task_path = TASKS_DIR / f"{task['id']}.md"
        content = task_path.read_text()

        # Check if already has a GitHub Issue
        gh_issue_match = re.search(r"\*\*GitHub Issue\*\*: (#\d+|—)", content)
        has_issue = gh_issue_match and gh_issue_match.group(1) != "—"

        if not has_issue:
            # Create new issue
            try:
                cmd = [
                    "gh", "issue", "create",
                    "--title", f"{task['id']}: {task.get('title', '')}",
                    "--body", content,
                    "--label", f"priority:{task.get('priority', 'P1')},size:{task.get('size', 'M')}",
                ]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if proc.returncode == 0:
                    issue_url = proc.stdout.strip()
                    issue_num = issue_url.split("/")[-1]
                    # Update local file with issue number
                    content = content.replace("**GitHub Issue**: —", f"**GitHub Issue**: #{issue_num}")
                    task_path.write_text(content)
                    result["created"].append({"task": task["id"], "issue": f"#{issue_num}"})
                else:
                    result["errors"].append({"task": task["id"], "error": proc.stderr})
            except Exception as e:
                result["errors"].append({"task": task["id"], "error": str(e)})
        else:
            # Update existing issue status
            issue_num = gh_issue_match.group(1).lstrip("#")
            status = task.get("status", "")
            if status == "COMPLETED":
                try:
                    subprocess.run(
                        ["gh", "issue", "close", issue_num, "--comment", "Completed"],
                        capture_output=True, timeout=30
                    )
                    result["updated"].append({"task": task["id"], "issue": f"#{issue_num}", "action": "closed"})
                except Exception as e:
                    result["errors"].append({"task": task["id"], "error": str(e)})

    return result


# ---------------------------------------------------------------------------
# MCP Tool Registry
# ---------------------------------------------------------------------------

TOOLS = {
    "get_project_status": {
        "description": "Get the current status of all project phases and task counts",
        "inputSchema": {"type": "object", "properties": {}},
        "handler": lambda params: get_project_status(),
    },
    "update_phase_status": {
        "description": "Update a project phase's status",
        "inputSchema": {
            "type": "object",
            "properties": {
                "phase_number": {"type": "integer", "description": "Phase number (0-6)"},
                "status": {"type": "string", "enum": VALID_PHASE_STATUSES},
            },
            "required": ["phase_number", "status"],
        },
        "handler": lambda params: update_phase_status(params["phase_number"], params["status"]),
    },
    "create_task": {
        "description": "Create a new task/ticket",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {"type": "string", "description": "Task ID (e.g., TASK-001)"},
                "title": {"type": "string"},
                "phase": {"type": "string"},
                "module": {"type": "string"},
                "priority": {"type": "string", "enum": ["P0", "P1", "P2"]},
                "size": {"type": "string", "enum": ["S", "M", "L"]},
                "description": {"type": "string"},
                "acceptance_criteria": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["task_id", "title", "phase"],
        },
        "handler": lambda params: create_task(**params),
    },
    "update_task_status": {
        "description": "Update a task's status",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {"type": "string"},
                "status": {"type": "string", "enum": VALID_TASK_STATUSES},
                "notes": {"type": "string"},
            },
            "required": ["task_id", "status"],
        },
        "handler": lambda params: update_task_status(**params),
    },
    "list_tasks": {
        "description": "List all tasks, optionally filtered by status",
        "inputSchema": {
            "type": "object",
            "properties": {
                "filter_status": {"type": "string", "enum": VALID_TASK_STATUSES},
            },
        },
        "handler": lambda params: list_tasks(params.get("filter_status")),
    },
    "sync_to_github": {
        "description": "Sync local tasks to GitHub Issues (creates new issues, updates existing)",
        "inputSchema": {"type": "object", "properties": {}},
        "handler": lambda params: sync_to_github(),
    },
}


# ---------------------------------------------------------------------------
# MCP Server Main Loop
# ---------------------------------------------------------------------------

def handle_request(request: dict) -> Any:
    """Handle an MCP JSON-RPC request."""
    method = request.get("method", "")
    params = request.get("params", {})
    req_id = request.get("id")

    if method == "initialize":
        return send_response(req_id, {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {
                "name": "faang-project-tracker",
                "version": "1.0.0",
            },
        })

    elif method == "tools/list":
        tools = []
        for name, tool in TOOLS.items():
            tools.append({
                "name": name,
                "description": tool["description"],
                "inputSchema": tool["inputSchema"],
            })
        return send_response(req_id, {"tools": tools})

    elif method == "tools/call":
        tool_name = params.get("name", "")
        arguments = params.get("arguments", {})
        if tool_name in TOOLS:
            try:
                result = TOOLS[tool_name]["handler"](arguments)
                return send_response(req_id, {
                    "content": [{"type": "text", "text": json.dumps(result, indent=2)}]
                })
            except Exception as e:
                return send_error(req_id, -32000, str(e))
        else:
            return send_error(req_id, -32601, f"Unknown tool: {tool_name}")

    elif method == "notifications/initialized":
        pass  # No response needed

    else:
        return send_error(req_id, -32601, f"Unknown method: {method}")


def main():
    """Run the MCP server on stdio."""
    print("FAANG Project Tracker MCP Server starting...", file=sys.stderr)

    buffer = ""
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break

            buffer += line

            # Look for Content-Length header
            if "Content-Length:" in buffer:
                match = re.search(r"Content-Length: (\d+)\r?\n\r?\n", buffer)
                if match:
                    content_length = int(match.group(1))
                    header_end = match.end()
                    body = buffer[header_end:]

                    # Read remaining body if needed
                    while len(body) < content_length:
                        body += sys.stdin.read(content_length - len(body))

                    request = json.loads(body[:content_length])
                    handle_request(request)
                    buffer = body[content_length:]

        except json.JSONDecodeError:
            continue
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            continue


if __name__ == "__main__":
    main()
