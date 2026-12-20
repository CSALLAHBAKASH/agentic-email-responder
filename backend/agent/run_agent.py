from dotenv import load_dotenv
load_dotenv()

from agent.gmail_client import get_gmail_service, fetch_unread_emails
from agent import run_agent_on_email

VOICE_SAMPLE = (
    "Hey! Thanks for reaching out. I'll take a look and get back to you soon — "
    "appreciate you flagging it."
)


def print_trace(email: dict, result: dict) -> None:
    print(f"\n{'=' * 60}")
    print(f"Subject: {email['subject']}")
    print(f"From:    {email['sender']}")
    print("-" * 60)
    for step in result["trace"]:
        print(f"  [{step['step']}] {step['tool']}({step['input']})")
        print(f"      -> {step['output']}")
    print("-" * 60)
    print(f"Category: {result['category']}")
    print(f"Urgent:   {result['urgent']}")
    print(f"Draft:    {result['draft']['draft_text'] if result['draft'] else '(none — no reply needed)'}")


if __name__ == "__main__":
    service = get_gmail_service()
    emails = fetch_unread_emails(service, max_results=5)
    if not emails:
        print("No unread emails found — leave a couple of test emails unread and rerun.")

    for email in emails:
        result = run_agent_on_email(email["subject"], email["body"], VOICE_SAMPLE)
        print_trace(email, result)