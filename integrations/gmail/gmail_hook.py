"""
Gmail Integration for FAANG Project Autopilot

Sends structured email notifications and escalations via Gmail API.

Setup:
  1. Enable Gmail API in Google Cloud Console
  2. Create OAuth2 credentials (Desktop app)
  3. Download credentials.json to this directory
  4. Run: python gmail_hook.py auth  (first time — opens browser for consent)
  5. Set paths in project config or use defaults
"""

import base64
import json
import os
import sys
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Optional
from urllib.request import Request, urlopen
from urllib.error import HTTPError

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

TOKEN_PATH = Path(__file__).parent / "token.json"
CREDENTIALS_PATH = Path(__file__).parent / "credentials.json"
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def load_config() -> dict:
    """Load Gmail config from project config or environment."""
    config = {
        "recipients": os.environ.get("GMAIL_RECIPIENTS", "").split(","),
        "sender_alias": os.environ.get("GMAIL_SENDER_ALIAS", "FAANG Project Autopilot"),
    }

    config_path = Path("project/config.yaml")
    if config_path.exists():
        try:
            import yaml
            with open(config_path) as f:
                project_config = yaml.safe_load(f)
            gmail_config = project_config.get("integrations", {}).get("gmail", {})
            if gmail_config.get("recipients"):
                config["recipients"] = gmail_config["recipients"]
            if gmail_config.get("sender_alias"):
                config["sender_alias"] = gmail_config["sender_alias"]
        except ImportError:
            pass

    return config


# ---------------------------------------------------------------------------
# Gmail API Client (using google-auth + urllib, minimal deps)
# ---------------------------------------------------------------------------

class GmailClient:
    """Gmail client using OAuth2. Requires initial auth flow."""

    BASE_URL = "https://gmail.googleapis.com/gmail/v1"

    def __init__(self):
        self.credentials = self._load_credentials()

    def _load_credentials(self):
        """Load OAuth2 credentials from token file."""
        if not TOKEN_PATH.exists():
            raise FileNotFoundError(
                f"Token file not found at {TOKEN_PATH}. "
                "Run 'python gmail_hook.py auth' first."
            )
        with open(TOKEN_PATH) as f:
            token_data = json.load(f)
        return token_data

    def _get_access_token(self) -> str:
        """Get valid access token, refreshing if needed."""
        # Check if token needs refresh
        token = self.credentials.get("token", "")
        refresh_token = self.credentials.get("refresh_token", "")

        if not token and refresh_token:
            token = self._refresh_token(refresh_token)

        return token

    def _refresh_token(self, refresh_token: str) -> str:
        """Refresh the access token."""
        if not CREDENTIALS_PATH.exists():
            raise FileNotFoundError(f"Credentials file not found: {CREDENTIALS_PATH}")

        with open(CREDENTIALS_PATH) as f:
            creds = json.load(f)

        installed = creds.get("installed", creds.get("web", {}))
        data = {
            "client_id": installed["client_id"],
            "client_secret": installed["client_secret"],
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }

        req = Request(
            "https://oauth2.googleapis.com/token",
            data=json.dumps(data).encode("utf-8"),
            method="POST",
        )
        req.add_header("Content-Type", "application/json")

        with urlopen(req) as resp:
            result = json.loads(resp.read().decode("utf-8"))

        new_token = result["access_token"]
        self.credentials["token"] = new_token

        with open(TOKEN_PATH, "w") as f:
            json.dump(self.credentials, f, indent=2)

        return new_token

    def send_email(self, to: str, subject: str, body_html: str, cc: str = "") -> dict:
        """Send an email via Gmail API."""
        msg = MIMEMultipart("alternative")
        msg["To"] = to
        msg["Subject"] = subject
        if cc:
            msg["Cc"] = cc
        msg.attach(MIMEText(body_html, "html"))

        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")
        payload = {"raw": raw}

        token = self._get_access_token()
        url = f"{self.BASE_URL}/users/me/messages/send"
        req = Request(url, data=json.dumps(payload).encode("utf-8"), method="POST")
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Content-Type", "application/json")

        try:
            with urlopen(req) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except HTTPError as e:
            error_body = e.read().decode("utf-8")
            print(f"Gmail API error: {e.code} — {error_body}", file=sys.stderr)
            return {"error": error_body}


# ---------------------------------------------------------------------------
# Email Builders
# ---------------------------------------------------------------------------

def build_phase_email(project_name: str, phase: str, status: str, details: str = "") -> tuple[str, str]:
    """Build phase transition email. Returns (subject, html_body)."""
    subject = f"[{project_name}] Phase Update: {phase} — {status}"
    body = f"""
    <div style="font-family: -apple-system, sans-serif; max-width: 600px;">
        <h2 style="color: #1a1a1a;">{project_name} — Phase Update</h2>
        <table style="border-collapse: collapse; width: 100%;">
            <tr>
                <td style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">Phase</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{phase}</td>
            </tr>
            <tr>
                <td style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">Status</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{status}</td>
            </tr>
            <tr>
                <td style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">Time</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{datetime.now().isoformat()}</td>
            </tr>
        </table>
        {"<p>" + details + "</p>" if details else ""}
        <hr style="margin-top: 20px;">
        <p style="color: #666; font-size: 12px;">Sent by FAANG Project Autopilot</p>
    </div>
    """
    return subject, body


def build_escalation_email(
    project_name: str,
    phase: str,
    task: str,
    urgency: str,
    blocker: str,
    tried: list[str],
    options: list[str],
) -> tuple[str, str]:
    """Build escalation email. Returns (subject, html_body)."""
    urgency_color = {
        "Low": "#0066cc", "Medium": "#cc9900",
        "High": "#cc6600", "Critical": "#cc0000"
    }.get(urgency, "#333")

    subject = f"[{project_name}] Input Needed: {task} [{urgency}]"
    tried_html = "".join(f"<li>{t}</li>" for t in tried)
    options_html = "".join(f"<li>{o}</li>" for o in options)

    body = f"""
    <div style="font-family: -apple-system, sans-serif; max-width: 600px;">
        <h2 style="color: #1a1a1a;">{project_name} — Input Needed</h2>
        <p style="color: {urgency_color}; font-weight: bold;">Urgency: {urgency}</p>
        <table style="border-collapse: collapse; width: 100%;">
            <tr>
                <td style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">Phase</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{phase}</td>
            </tr>
            <tr>
                <td style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">Task</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{task}</td>
            </tr>
        </table>

        <h3>Blocker</h3>
        <p>{blocker}</p>

        <h3>What I've Tried</h3>
        <ul>{tried_html}</ul>

        <h3>Options</h3>
        <ol>{options_html}</ol>

        <p><em>Please reply with your decision or additional guidance.</em></p>

        <hr style="margin-top: 20px;">
        <p style="color: #666; font-size: 12px;">
            Sent by FAANG Project Autopilot | {datetime.now().isoformat()}
        </p>
    </div>
    """
    return subject, body


# ---------------------------------------------------------------------------
# Auth Flow
# ---------------------------------------------------------------------------

def run_auth_flow():
    """Run OAuth2 authorization flow (first-time setup)."""
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        print("Install google-auth-oauthlib: pip install google-auth-oauthlib")
        sys.exit(1)

    if not CREDENTIALS_PATH.exists():
        print(f"Place your credentials.json at: {CREDENTIALS_PATH}")
        sys.exit(1)

    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
    creds = flow.run_local_server(port=0)

    token_data = {
        "token": creds.token,
        "refresh_token": creds.refresh_token,
        "token_uri": creds.token_uri,
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "scopes": creds.scopes,
    }

    with open(TOKEN_PATH, "w") as f:
        json.dump(token_data, f, indent=2)

    print(f"Authenticated! Token saved to {TOKEN_PATH}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    import argparse

    parser = argparse.ArgumentParser(description="FAANG Project Autopilot — Gmail Integration")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("auth", help="Run OAuth2 authorization flow")

    phase_parser = subparsers.add_parser("phase-update", help="Send phase update email")
    phase_parser.add_argument("--project", required=True)
    phase_parser.add_argument("--phase", required=True)
    phase_parser.add_argument("--status", required=True)
    phase_parser.add_argument("--details", default="")
    phase_parser.add_argument("--to", required=True)

    esc_parser = subparsers.add_parser("escalate", help="Send escalation email")
    esc_parser.add_argument("--project", required=True)
    esc_parser.add_argument("--phase", required=True)
    esc_parser.add_argument("--task", required=True)
    esc_parser.add_argument("--urgency", choices=["Low", "Medium", "High", "Critical"], required=True)
    esc_parser.add_argument("--blocker", required=True)
    esc_parser.add_argument("--tried", nargs="+", default=[])
    esc_parser.add_argument("--options", nargs="+", default=[])
    esc_parser.add_argument("--to", required=True)

    args = parser.parse_args()

    if args.command == "auth":
        run_auth_flow()

    elif args.command == "phase-update":
        client = GmailClient()
        subject, body = build_phase_email(args.project, args.phase, args.status, args.details)
        result = client.send_email(args.to, subject, body)
        print("Sent!" if "id" in result else f"Failed: {result}")

    elif args.command == "escalate":
        client = GmailClient()
        subject, body = build_escalation_email(
            args.project, args.phase, args.task, args.urgency,
            args.blocker, args.tried, args.options
        )
        result = client.send_email(args.to, subject, body)
        print("Sent!" if "id" in result else f"Failed: {result}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
