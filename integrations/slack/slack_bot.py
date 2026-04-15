"""
Slack Integration for FAANG Project Autopilot

Sends structured notifications and escalations to a Slack channel.
Supports: status updates, phase transitions, escalation requests, daily reports.

Setup:
  1. Create a Slack App at https://api.slack.com/apps
  2. Add Bot Token Scopes: chat:write, chat:write.public
  3. Install to workspace and copy Bot User OAuth Token
  4. Set SLACK_BOT_TOKEN env var or add to project config
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib.request import Request, urlopen
from urllib.error import HTTPError

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

def load_config() -> dict:
    """Load Slack config from project config or environment."""
    config = {
        "bot_token": os.environ.get("SLACK_BOT_TOKEN", ""),
        "channel_id": os.environ.get("SLACK_CHANNEL_ID", ""),
        "channel_name": os.environ.get("SLACK_CHANNEL_NAME", ""),
    }

    # Try loading from project config
    config_path = Path("project/config.yaml")
    if config_path.exists():
        try:
            import yaml
            with open(config_path) as f:
                project_config = yaml.safe_load(f)
            slack_config = project_config.get("integrations", {}).get("slack", {})
            if slack_config.get("bot_token"):
                config["bot_token"] = slack_config["bot_token"]
            if slack_config.get("channel_id"):
                config["channel_id"] = slack_config["channel_id"]
            if slack_config.get("channel_name"):
                config["channel_name"] = slack_config["channel_name"]
        except ImportError:
            pass  # yaml not available, use env vars

    return config

# ---------------------------------------------------------------------------
# Slack API Client
# ---------------------------------------------------------------------------

class SlackClient:
    """Minimal Slack client using urllib (no external dependencies)."""

    BASE_URL = "https://slack.com/api"

    def __init__(self, bot_token: str):
        if not bot_token:
            raise ValueError(
                "Slack bot token is required. Set SLACK_BOT_TOKEN env var "
                "or configure in project/config.yaml"
            )
        self.bot_token = bot_token

    def _request(self, method: str, payload: dict) -> dict:
        url = f"{self.BASE_URL}/{method}"
        data = json.dumps(payload).encode("utf-8")
        req = Request(url, data=data, method="POST")
        req.add_header("Authorization", f"Bearer {self.bot_token}")
        req.add_header("Content-Type", "application/json; charset=utf-8")

        try:
            with urlopen(req) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                if not result.get("ok"):
                    print(f"Slack API error: {result.get('error', 'unknown')}", file=sys.stderr)
                return result
        except HTTPError as e:
            print(f"HTTP error: {e.code} {e.reason}", file=sys.stderr)
            return {"ok": False, "error": str(e)}

    def post_message(self, channel: str, text: str, blocks: Optional[list] = None) -> dict:
        payload = {"channel": channel, "text": text}
        if blocks:
            payload["blocks"] = blocks
        return self._request("chat.postMessage", payload)

    def test_connection(self) -> dict:
        return self._request("auth.test", {})

# ---------------------------------------------------------------------------
# Message Builders
# ---------------------------------------------------------------------------

def build_phase_update(project_name: str, phase: str, status: str, details: str = "") -> dict:
    """Build a phase transition notification."""
    color_map = {
        "COMPLETED": "#2EB67D",
        "IN_PROGRESS": "#ECB22E",
        "BLOCKED": "#E01E5A",
        "NOT_STARTED": "#808080",
    }
    color = color_map.get(status, "#36C5F0")
    emoji = {"COMPLETED": "white_check_mark", "IN_PROGRESS": "arrows_counterclockwise",
             "BLOCKED": "octagonal_sign"}.get(status, "information_source")

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": f":{emoji}: {project_name} — Phase Update"}
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Phase:*\n{phase}"},
                {"type": "mrkdwn", "text": f"*Status:*\n{status}"},
            ]
        },
    ]
    if details:
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*Details:*\n{details}"}
        })
    blocks.append({
        "type": "context",
        "elements": [{"type": "mrkdwn", "text": f"FAANG Project Autopilot | {datetime.now().isoformat()}"}]
    })

    return {"text": f"{project_name}: {phase} is now {status}", "blocks": blocks}


def build_escalation(
    project_name: str,
    phase: str,
    task: str,
    urgency: str,
    blocker: str,
    tried: list[str],
    options: list[str],
    mentions: list[str] = None,
) -> dict:
    """Build an escalation message requesting input."""
    urgency_emoji = {
        "Low": "large_blue_circle",
        "Medium": "large_yellow_circle",
        "High": "large_orange_circle",
        "Critical": "red_circle",
    }.get(urgency, "white_circle")

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": f":rotating_light: {project_name} — Input Needed"}
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Phase:*\n{phase}"},
                {"type": "mrkdwn", "text": f"*Task:*\n{task}"},
                {"type": "mrkdwn", "text": f"*Urgency:*\n:{urgency_emoji}: {urgency}"},
            ]
        },
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*Blocker:*\n{blocker}"}
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*What I've Tried:*\n" + "\n".join(f"• {t}" for t in tried)
            }
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*Options:*\n" + "\n".join(f"{i+1}. {o}" for i, o in enumerate(options))
            }
        },
    ]

    if mentions:
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"cc: {' '.join(mentions)}"}
        })

    blocks.append({
        "type": "context",
        "elements": [{"type": "mrkdwn", "text": f"FAANG Project Autopilot | {datetime.now().isoformat()}"}]
    })

    return {
        "text": f"{project_name}: Input needed for {task} (Urgency: {urgency})",
        "blocks": blocks
    }


def build_daily_report(project_name: str, completed: list, in_progress: list, blocked: list) -> dict:
    """Build a daily standup-style report."""
    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": f":clipboard: {project_name} — Daily Report"}
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*Completed:*\n" + ("\n".join(f"• {t}" for t in completed) or "_None_")
            }
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*In Progress:*\n" + ("\n".join(f"• {t}" for t in in_progress) or "_None_")
            }
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*Blocked:*\n" + ("\n".join(f"• :octagonal_sign: {t}" for t in blocked) or "_None_")
            }
        },
        {
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": f"FAANG Project Autopilot | {datetime.now().isoformat()}"}]
        },
    ]

    return {"text": f"{project_name}: Daily Report", "blocks": blocks}


# ---------------------------------------------------------------------------
# CLI Interface
# ---------------------------------------------------------------------------

def main():
    """CLI entry point for Slack integration."""
    import argparse

    parser = argparse.ArgumentParser(description="FAANG Project Autopilot — Slack Integration")
    subparsers = parser.add_subparsers(dest="command")

    # Test connection
    subparsers.add_parser("test", help="Test Slack connection")

    # Send phase update
    phase_parser = subparsers.add_parser("phase-update", help="Send phase transition notification")
    phase_parser.add_argument("--project", required=True)
    phase_parser.add_argument("--phase", required=True)
    phase_parser.add_argument("--status", required=True)
    phase_parser.add_argument("--details", default="")

    # Send escalation
    esc_parser = subparsers.add_parser("escalate", help="Send escalation message")
    esc_parser.add_argument("--project", required=True)
    esc_parser.add_argument("--phase", required=True)
    esc_parser.add_argument("--task", required=True)
    esc_parser.add_argument("--urgency", choices=["Low", "Medium", "High", "Critical"], required=True)
    esc_parser.add_argument("--blocker", required=True)
    esc_parser.add_argument("--tried", nargs="+", default=[])
    esc_parser.add_argument("--options", nargs="+", default=[])

    args = parser.parse_args()
    config = load_config()
    client = SlackClient(config["bot_token"])

    if args.command == "test":
        result = client.test_connection()
        if result.get("ok"):
            print(f"Connected as: {result.get('user', 'unknown')} in team {result.get('team', 'unknown')}")
        else:
            print(f"Connection failed: {result.get('error', 'unknown')}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "phase-update":
        msg = build_phase_update(args.project, args.phase, args.status, args.details)
        result = client.post_message(config["channel_id"], **msg)
        print("Sent!" if result.get("ok") else f"Failed: {result.get('error')}")

    elif args.command == "escalate":
        msg = build_escalation(
            args.project, args.phase, args.task, args.urgency,
            args.blocker, args.tried, args.options
        )
        result = client.post_message(config["channel_id"], **msg)
        print("Sent!" if result.get("ok") else f"Failed: {result.get('error')}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
