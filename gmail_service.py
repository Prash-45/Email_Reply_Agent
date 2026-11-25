import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config import CREDENTIALS_FILE, TOKEN_FILE, SCOPES

from email.mime.text import MIMEText
import base64

def authenticate_gmail():
    """Authenticate the user and return a Gmail API service."""

    creds = None

    # Step 1: Loading previously saved credentials
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(
            TOKEN_FILE, SCOPES
        )

    # Step 2: Check whether credentials are valid
    if not creds or not creds.valid:

        # Refresh expired access token if possible
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing access token...")
            creds.refresh(Request())

        else:
            # Start the OAuth browser flow
            print("Starting Google OAuth authentication...")

            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE,
                SCOPES
            )

            creds = flow.run_local_server(port=0)

        # Step 3: Save credentials for future use
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

        print("OAuth token saved successfully.")

    # Step 4: Build Gmail API service
    service = build("gmail", "v1", credentials=creds)

    return service


def fetch_latest_unread(max_results=5):
    """
    Fetch the latest unread emails from Gmail.
    Returns raw Gmail API message objects.
    """

    service = authenticate_gmail()

    response = service.users().messages().list(
        userId="me",
        q="is:unread",
        maxResults=max_results
    ).execute()

    messages = response.get("messages", [])

    email_details = []

    for message in messages:
        message_id = message["id"]

        full_message = service.users().messages().get(
            userId="me",
            id=message_id,
            format="full"
        ).execute()

        email_details.append(full_message)

    return email_details


def verify_gmail_connection():
    """Verify authenticated access to Gmail."""

    service = authenticate_gmail()


    profile = service.users().getProfile(
        userId="me"
    ).execute()

    print("\nGmail connection successful!")
    print("Connected account:", profile["emailAddress"])
    print("Total messages:", profile["messagesTotal"])
    print("Total threads:", profile["threadsTotal"])

    return service


if __name__ == "__main__":
    verify_gmail_connection()


def create_gmail_draft(service, email, reply_text):
    thread_id = email["thread_id"]

    # Build the reply message
    message = MIMEText(reply_text)

    message["to"] = email["sender"]
    message["subject"] = email["subject"]

    # Add reply headers if available from email processing
    message_id = email.get("message_id")
    references = email.get("references")

    if message_id:
        message["In-Reply-To"] = message_id

    if references:
        if isinstance(references, list):
            references = " ".join(references)

        message["References"] = references
    elif message_id:
        message["References"] = message_id

    raw_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    draft_body = {
        "message": {
            "raw": raw_message,
            "threadId": thread_id
        }
    }

    # Search existing drafts for this thread
    page_token = None
    existing_draft_id = None

    while True:
        response = service.users().drafts().list(
            userId="me",
            maxResults=100,
            pageToken=page_token
        ).execute()

        drafts = response.get("drafts", [])

        for draft in drafts:
            draft_message = draft.get("message", {})
            draft_thread_id = draft_message.get("threadId")

            # If threadId wasn't returned, fetch the full draft
            if not draft_thread_id:
                full_draft = service.users().drafts().get(
                    userId="me",
                    id=draft["id"],
                    format="full"
                ).execute()

                draft_thread_id = full_draft.get(
                    "message", {}
                ).get("threadId")

            if draft_thread_id == thread_id:
                existing_draft_id = draft["id"]
                break

        if existing_draft_id:
            break

        page_token = response.get("nextPageToken")

        if not page_token:
            break

    # Update existing draft or create a new one
    if existing_draft_id:
        draft = service.users().drafts().update(
            userId="me",
            id=existing_draft_id,
            body=draft_body
        ).execute()

        print("Existing Gmail draft updated!")
        print("Draft ID:", draft["id"])

    else:
        draft = service.users().drafts().create(
            userId="me",
            body=draft_body
        ).execute()

        print("New Gmail draft created!")
        print("Draft ID:", draft["id"])

    return draft
