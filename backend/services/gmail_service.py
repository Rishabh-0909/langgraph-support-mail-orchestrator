
import os
from pathlib import Path
import base64
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from html.parser import HTMLParser


load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]

CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

REDIRECT_URI = "http://localhost:8000/auth/google/callback"

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
]


def create_oauth_flow():
    if not CREDENTIALS_FILE.exists():
        raise FileNotFoundError("credentials.json not found in backend folder")

    flow = Flow.from_client_secrets_file(
        str(CREDENTIALS_FILE),
        scopes=SCOPES,
    )

    flow.redirect_uri = REDIRECT_URI

    return flow


def save_credentials(credentials):
    TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")


def get_gmail_service():

    if not TOKEN_FILE.exists():
        raise RuntimeError("Gmail is not connected. Authorize Gmail first.")

    credentials = Credentials.from_authorized_user_file(
        str(TOKEN_FILE),
        SCOPES,
    )

    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        save_credentials(credentials)

    if not credentials.valid:
        raise RuntimeError("Gmail credentials are invalid. Reconnect Gmail.")

    return build(
        "gmail",
        "v1",
        credentials=credentials,
    )


def get_gmail_profile():

    service = get_gmail_service()

    return service.users().getProfile(
        userId="me"
    ).execute()

class EmailHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []

    def handle_data(self, data):
        self.text.append(data)

    def get_text(self):
        return " ".join(self.text).strip()


def decode_email_body(payload):
    plain_parts = []
    html_parts = []

    def extract_parts(part):
        mime_type = part.get("mimeType", "")
        data = part.get("body", {}).get("data")

        if data:
            decoded = base64.urlsafe_b64decode(
                data + "=" * (-len(data) % 4)
            ).decode("utf-8", errors="replace")

            if mime_type == "text/plain":
                plain_parts.append(decoded)

            elif mime_type == "text/html":
                html_parts.append(decoded)

        for subpart in part.get("parts", []):
            extract_parts(subpart)

    extract_parts(payload)

    # Prefer plain text
    if plain_parts:
        return "\n".join(plain_parts).strip()

    # Fall back to HTML
    if html_parts:
        parser = EmailHTMLParser()
        parser.feed("\n".join(html_parts))
        return parser.get_text()

    return ""


def fetch_gmail_messages(max_results=20):
    service = get_gmail_service()

    results = service.users().messages().list(
        userId="me",
        maxResults=max_results,
        q="in:anywhere -in:sent"
    ).execute()

    messages = results.get("messages", [])
    emails = []

    for message in messages:
        details = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        payload = details.get("payload", {})
        headers = payload.get("headers", [])

        header_map = {
            header["name"].lower(): header["value"]
            for header in headers
        }

        internal_date = int(details.get("internalDate", 0)) / 1000
        received_at = datetime.fromtimestamp(
            internal_date,
            tz=timezone.utc
        ).replace(tzinfo=None)

        emails.append({
            "gmail_message_id": details["id"],
            "sender": header_map.get("from", ""),
            "recipient": header_map.get("to", ""),
            "subject": header_map.get("subject", "(No subject)"),
            "body": decode_email_body(payload),
            "received_at": received_at,
        })

    return emails

def send_gmail_message(to, subject, body):
    import base64
    from email.mime.text import MIMEText

    service = get_gmail_service()

    message = MIMEText(body, "plain", "utf-8")
    message["to"] = to
    message["subject"] = subject

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    sent_message = service.users().messages().send(
        userId="me",
        body={"raw": encoded_message}
    ).execute()

    return sent_message