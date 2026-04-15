"""
Microsoft Teams Integration for FAANG Project Autopilot

Sends structured notifications via Teams Incoming Webhook.

Setup:
  1. In Teams, go to the channel → Connectors → Incoming Webhook
  2. Create a webhook and copy the URL
  3. Set TEAMS_WEBHOOK_URL env var or add to project config
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

def load_config() -> dict:
    """Load Teams config from project config or environment."""
    config = {
        "webhook_url": os.environ.get("TEAMS_WEBHOOK_URL", ""),
        "channel_name": os.environ.get("TEAMS_CHANNEL_NAME", ""),
    }

    config_path = Path("project/config.yaml")
    if config_path.exists():
        try:
            import yaml
            with open(config_path) as f:
                project_config = yaml.safe_load(f)
            teams_config = project_config.get("integrations", {}).get("teams", {})
            if teams_config.get("webhook_url"):
                config["webhook_url"] = teams_config["webhook_url"]
            if teams_config.get("channel_name"):
                config["channel_name"] = teams_config["channel_name"]
        except ImportError:
            pass

    return config


# ---------------------------------------------------------------------------
# Teams Webhook Client
# ---------------------------------------------------------------------------

class TeamsClient:
    """Minimal Teams Incoming Webhook client."""

    def __init__(self, webhook_url: str):
        if not webhook_url:
            raise ValueError(
                "Teams webhook URL required. Set TEAMS_WEBHOOK_URL env var "
                "or configure in project/config.yaml"
            )
        self.webhook_url = webhook_url

    def send_card(self, card: dict) -> bool:
        """Send an Adaptive Card via webhook."""
        payload = {
            "type": "message",
            "attachments": [{
                "contentType": "application/vnd.microsoft.card.adaptive",
                "contentUrl": None,
                "content": card,
            }]
        }

        data = json.dumps(payload).encode("utf-8")
        req = Request(self.webhook_url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")

        try:
            with urlopen(req) as resp:
                return resp.status == 200
        except HTTPError as e:
            print(f"Teams webhook error: {e.code} {e.reason}", file=sys.stderr)
            return False

    def test_connection(self) -> bool:
        """Send a test message."""
        card = build_test_card()
        return self.send_card(card)


# ---------------------------------------------------------------------------
# Adaptive Card Builders
# ---------------------------------------------------------------------------

def build_test_card() -> dict:
    """Build a test message card."""
    return {
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "type": "AdaptiveCard",
        "version": "1.4",
        "body": [
            {
                "type": "TextBlock",
                "text": "FAANG Project Autopilot — Connected!",
                "weight": "Bolder",
                "size": "Medium",
            },
            {
                "type": "TextBlock",
                "text": f"Test message sent at {datetime.now().isoformat()}",
                "wrap": True,
            },
        ],
    }


def build_phase_card(project_name: str, phase: str, status: str, details: str = "") -> dict:
    """Build a phase transition Adaptive Card."""
    status_color = {
        "COMPLETED": "Good", "IN_PROGRESS": "Warning",
        "BLOCKED": "Attention", "NOT_STARTED": "Default"
    }.get(status, "Default")

    body = [
        {
            "type": "TextBlock",
            "text": f"{project_name} — Phase Update",
            "weight": "Bolder",
            "size": "Medium",
        },
        {
            "type": "FactSet",
            "facts": [
                {"title": "Phase", "value": phase},
                {"title": "Status", "value": status},
                {"title": "Time", "value": datetime.now().strftime("%Y-%m-%d %H:%M")},
            ],
        },
    ]

    if details:
        body.append({
            "type": "TextBlock",
            "text": details,
            "wrap": True,
        })

    return {
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "type": "AdaptiveCard",
        "version": "1.4",
        "body": body,
    }


def build_escalation_card(
    project_name: str,
    phase: str,
    task: str,
    urgency: str,
    blocker: str,
    tried: list[str],
    options: list[str],
) -> dict:
    """Build an escalation Adaptive Card."""
    urgency_style = {
        "Low": "Default", "Medium": "Warning",
        "High": "Warning", "Critical": "Attention"
    }.get(urgency, "Default")

    body = [
        {
            "type": "TextBlock",
            "text": f"🚨 {project_name} — Input Needed",
            "weight": "Bolder",
            "size": "Medium",
            "color": urgency_style,
        },
        {
            "type": "FactSet",
            "facts": [
                {"title": "Phase", "value": phase},
                {"title": "Task", "value": task},
                {"title": "Urgency", "value": urgency},
            ],
        },
        {
            "type": "TextBlock",
            "text": "**Blocker**",
            "weight": "Bolder",
        },
        {
            "type": "TextBlock",
            "text": blocker,
            "wrap": True,
        },
        {
            "type": "TextBlock",
            "text": "**What I've Tried**",
            "weight": "Bolder",
        },
        {
            "type": "TextBlock",
            "text": "\n".join(f"- {t}" for t in tried),
            "wrap": True,
        },
        {
            "type": "TextBlock",
            "text": "**Options**",
            "weight": "Bolder",
        },
        {
            "type": "TextBlock",
            "text": "\n".join(f"{i+1}. {o}" for i, o in enumerate(options)),
            "wrap": True,
        },
        {
            "type": "TextBlock",
            "text": f"_FAANG Project Autopilot | {datetime.now().isoformat()}_",
            "size": "Small",
            "isSubtle": True,
        },
    ]

    return {
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "type": "AdaptiveCard",
        "version": "1.4",
        "body": body,
    }


def build_daily_report_card(
    project_name: str,
    completed: list[str],
    in_progress: list[str],
    blocked: list[str],
) -> dict:
    """Build a daily report Adaptive Card."""
    body = [
        {
            "type": "TextBlock",
            "text": f"📋 {project_name} — Daily Report",
            "weight": "Bolder",
            "size": "Medium",
        },
        {
            "type": "TextBlock",
            "text": "**Completed**",
            "weight": "Bolder",
        },
        {
            "type": "TextBlock",
            "text": "\n".join(f"✅ {t}" for t in completed) or "_None_",
            "wrap": True,
        },
        {
            "type": "TextBlock",
            "text": "**In Progress**",
            "weight": "Bolder",
        },
        {
            "type": "TextBlock",
            "text": "\n".join(f"🔄 {t}" for t in in_progress) or "_None_",
            "wrap": True,
        },
        {
            "type": "TextBlock",
            "text": "**Blocked**",
            "weight": "Bolder",
        },
        {
            "type": "TextBlock",
            "text": "\n".join(f"🛑 {t}" for t in blocked) or "_None_",
            "wrap": True,
        },
    ]

    return {
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "type": "AdaptiveCard",
        "version": "1.4",
        "body": body,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    import argparse

    parser = argparse.ArgumentParser(description="FAANG Project Autopilot — Teams Integration")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("test", help="Test Teams webhook connection")

    phase_parser = subparsers.add_parser("phase-update", help="Send phase update")
    phase_parser.add_argument("--project", required=True)
    phase_parser.add_argument("--phase", required=True)
    phase_parser.add_argument("--status", required=True)
    phase_parser.add_argument("--details", default="")

    esc_parser = subparsers.add_parser("escalate", help="Send escalation")
    esc_parser.add_argument("--project", required=True)
    esc_parser.add_argument("--phase", required=True)
    esc_parser.add_argument("--task", required=True)
    esc_parser.add_argument("--urgency", choices=["Low", "Medium", "High", "Critical"], required=True)
    esc_parser.add_argument("--blocker", required=True)
    esc_parser.add_argument("--tried", nargs="+", default=[])
    esc_parser.add_argument("--options", nargs="+", default=[])

    args = parser.parse_args()
    config = load_config()
    client = TeamsClient(config["webhook_url"])

    if args.command == "test":
        success = client.test_connection()
        print("Connected!" if success else "Connection failed!")
        sys.exit(0 if success else 1)

    elif args.command == "phase-update":
        card = build_phase_card(args.project, args.phase, args.status, args.details)
        success = client.send_card(card)
        print("Sent!" if success else "Failed!")

    elif args.command == "escalate":
        card = build_escalation_card(
            args.project, args.phase, args.task, args.urgency,
            args.blocker, args.tried, args.options
        )
        success = client.send_card(card)
        print("Sent!" if success else "Failed!")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
