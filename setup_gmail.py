import os
from composio import Composio

# Initialize Composio with API key from environment
composio = Composio(api_key=os.getenv("COMPOSIO_API_KEY"))

# Create a session for the default user
session = composio.create(user_id="default")

# Start Gmail OAuth flow
print("Starting Gmail authorization...")
auth = session.authorize(toolkit="gmail")

print(f"\nOpen this URL in your browser to authorize Gmail:")
print(f"{auth.redirect_url}")
print("\nAfter authorizing in the browser, press Enter to continue...")
input()

print("Gmail authorization complete.")
print("You can now run main.py to start the agent.")