from dotenv import load_dotenv
load_dotenv()

from gmail_client import get_gmail_service, fetch_unread_emails

if __name__ == "__main__":
    service = get_gmail_service()
    emails = fetch_unread_emails(service, max_results=5)
    for e in emails:
        print(f"- {e['subject']!r} from {e['sender']} ({len(e['body'])} chars)")