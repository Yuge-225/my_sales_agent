# step 1: Load or create Agent and Environment (We only need to run once, then reuses saved IDs from agent_config.json)

# step 2: Define the prospecting task

# step 3: Run the search task and collect results

# Step 4: Send results to email via Composio Gmail

from agent_setup import load_or_create_agent
from session_runner import run_prospecting_task
from email_sender import send_email

# Your email address to receive the results
YOUR_EMAIL = "yx692@cornell.edu"

if __name__ == "__main__":

    # Step 1: Load or create Agent and Environment
    # Runs once, then reuses saved IDs from agent_config.json
    agent_id, environment_id = load_or_create_agent()

    # Step 2: Define the prospecting task
    task = """Our product is an enterprise HR SaaS platform that helps companies
with 500+ employees manage performance reviews.

Target customers: HR Directors at US-based tech companies.

Please find 5 matching target companies and their HR Directors' contact information."""

    # Step 3: Run the search task and collect results
    result = run_prospecting_task(agent_id, environment_id, task)

    # Step 4: Send results to email via Composio Gmail
    send_email(
        recipient=YOUR_EMAIL,
        subject="Sales Prospecting Results - HR Directors at US Tech Companies",
        body=result
    )