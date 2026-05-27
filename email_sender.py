# 1. clean up the formatting
# 2. call composio to send the email(composio.tools.execute directly calls the GMAIL_SEND_EMAIL tool using the Gmail account we authorized before) 
# 3. check if the sending worked
# The agent only handles search, it never touches Gmail. Once the result flows back to our python script through the event streamer, email_sender.py takes over
# and delivers it.
import os
from composio import Composio

# Initialize the Composio client
composio = Composio(api_key=os.getenv("COMPOSIO_API_KEY"))

# Gmail toolkit version
GMAIL_VERSION = "20260515_00"

def send_email(recipient, subject, body):
    """
    Send an email via Composio Gmail tool.
    Uses the default user's authorized Gmail account.
    Note: this runs in the Python script layer, not inside the Agent.
    The Agent handles search; this function handles email delivery.
    """

    # Clean up markdown formatting for plain-text email readability
    clean_body = (
        body
        .replace("###", "")
        .replace("**", "")
        .replace("---", "----------")
    )

    print(f"Sending results to {recipient}...")

    result = composio.tools.execute(
        slug="GMAIL_SEND_EMAIL",
        arguments={
            "recipient_email": recipient,
            "subject": subject,
            "body": clean_body
        },
        user_id="default",
        version=GMAIL_VERSION
    )

    if result.get("successful"):
        print("Email sent successfully")
    else:
        print(f"Email failed: {result}")

    return result