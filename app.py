from gmail_service import (authenticate_gmail,fetch_latest_unread,create_gmail_draft)
from email_processor import process_email
from reply_generator import generate_reply

def test_email_retrieval():
    service = authenticate_gmail()   
    raw_emails = fetch_latest_unread(max_results=5)

    print(f"\nRetrieved {len(raw_emails)} unread emails\n")

    for raw_email in raw_emails:
        email = process_email(raw_email)
        reply = generate_reply(email)

        print("\nGenerated Reply:")
        print(reply)

        approval = input(
            "\nCreate Gmail draft? (y/n): "
        ).strip().lower()

        if approval == "y":
            create_gmail_draft(
                service,
                email,
                reply
            )
            print("Draft saved in Gmail.")

        else:
            print("Draft creation cancelled.")

if __name__ == "__main__":
    test_email_retrieval()

