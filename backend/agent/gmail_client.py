
import base64
import json
import os
from email.mime.text import MIMEText
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.send",
]
TOKEN_PATH = os.path.join(os.path.dirname(__file__), "token.json")
CREDENTIALS_PATH = os.path.join(os.path.dirname(__file__), "credentials.json")


class OAuthConfigurationError(RuntimeError):
    pass


def _create_local_oauth_flow():
    with open(CREDENTIALS_PATH, encoding="utf-8") as credentials_file:
        client_config = json.load(credentials_file)
    if not isinstance(client_config, dict) or not isinstance(
        client_config.get("installed"), dict
    ):
        raise OAuthConfigurationError(
            "Gmail sign-in requires a Google OAuth client of type 'Desktop app'. "
            "Create and download a Desktop app client in Google Cloud Console, "
            "then replace credentials.json. Web clients cannot use this local callback."
        )
    return InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)


def get_gmail_service():
    creds = None
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    elif os.getenv("GMAIL_TOKEN_B64"):
        token_json = base64.b64decode(os.environ["GMAIL_TOKEN_B64"]).decode("utf-8")
        with open(TOKEN_PATH, "w") as f:
            f.write(token_json)
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = _create_local_oauth_flow()
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, "w") as f:
            f.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)


def _decode_part(data: str) -> str:
    return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")


def _extract_body(payload: dict) -> str:
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return _decode_part(payload["body"]["data"])
    for part in payload.get("parts", []) or []:
        if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
            return _decode_part(part["body"]["data"])
    for part in payload.get("parts", []) or []:
        text = _extract_body(part)
        if text:
            return text
    return ""


def _header(headers: list, name: str) -> str:
    return next((h["value"] for h in headers if h["name"].lower() == name.lower()), "")


def fetch_unread_emails(service, max_results: int = 10) -> list[dict]:
    result = service.users().messages().list(
        userId="me", labelIds=["INBOX", "UNREAD"], maxResults=max_results
    ).execute()
    messages = result.get("messages", [])

    emails = []
    for msg_ref in messages:
        msg = service.users().messages().get(
            userId="me", id=msg_ref["id"], format="full"
        ).execute()
        headers = msg["payload"].get("headers", [])
        emails.append({
            "gmail_id": msg["id"],
            "thread_id": msg["threadId"],
            "sender": _header(headers, "From"),
            "subject": _header(headers, "Subject"),
            "body": _extract_body(msg["payload"]).strip(),
            "date": _header(headers, "Date"),
        })
    return emails

def send_reply(service, thread_id: str, to: str, subject: str, body: str, in_reply_to_message_id: str) -> None:
    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject if subject.lower().startswith("re:") else f"Re: {subject}"
    message["In-Reply-To"] = in_reply_to_message_id
    message["References"] = in_reply_to_message_id

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    service.users().messages().send(
        userId="me", body={"raw": raw, "threadId": thread_id}
    ).execute()