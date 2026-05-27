# 1.Intialize the Anthropic Client

# 2. Agent Setup: define who the agent is and what it can do (System Prompt defines the agent's role and behavior)

# 3. Save IDs to cinfig file for reuse on subsequent runs

import os
import json
import anthropic

# Initialize the Anthropic client
client = anthropic.Anthropic()

CONFIG_FILE = "agent_config.json"

def load_or_create_agent():
    """
    Load existing Agent and Environment IDs from config file.
    If config does not exist, create a new Agent and Environment.
    Only needs to run once — IDs are reused on subsequent runs.
    """

    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            config = json.load(f)
        print(f"Reusing existing Agent: {config['agent_id']}")
        print(f"Reusing existing Environment: {config['environment_id']}")
        return config["agent_id"], config["environment_id"]

    print("First run: creating Agent and Environment...")

    # Agent Setup: define who the agent is and what it can do
    agent = client.beta.agents.create(
        name="Sales Prospecting Assistant",
        model={"id": "claude-sonnet-4-6"},

        # System Prompt: defines the agent's role and behavior
        system="""You are a B2B sales assistant specializing in finding potential customers.

When given a product description and target customer profile, you will:
1. Search for at least 5 companies that match the target profile
2. For each company, find the relevant decision maker and their contact information
3. Organize the results into a clear, structured list

Search specifically and thoroughly. Avoid vague or generic results.
Always include: company name, decision maker name, title, and email if available.

Formatting rules:
- Do not use any emoji in your output
- Use plain text and markdown only
- Keep the tone professional
- Always start the final report with ---""",

        # Tools: built-in toolset includes web_search, web_fetch, bash, file operations
        # Permission policy defaults to always_allow for all built-in tools
        tools=[
            {"type": "agent_toolset_20260401"}
        ]

        # MCP Connector: not used in this version
        # Email sending is handled directly by email_sender.py via Composio SDK

        # Skills: not used in this version
        # All behavior is defined in the system prompt above
    )

    # Environment: cloud container where the agent runs
    environment = client.beta.environments.create(
        name="sales-assistant-env",
        config={"type": "cloud"}
    )

    # Save IDs to config file for reuse on subsequent runs
    config = {
        "agent_id": agent.id,
        "environment_id": environment.id
    }
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)

    print(f"Agent created: {agent.id}")
    print(f"Environment created: {environment.id}")
    print(f"IDs saved to {CONFIG_FILE}\n")

    return agent.id, environment.id