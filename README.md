# Sales Prospecting Agent

An AI-powered sales prospecting tool built on Claude Managed Agents and Composio. Given a product description and target customer profile, the agent automatically searches for matching companies and decision makers, then delivers the results to your inbox.

---

## What It Does

1. Receives a product description and target customer profile
2. Searches the web for matching companies and relevant decision makers
3. Compiles a structured prospect list with names, titles, and inferred email addresses
4. Sends the final report to your Gmail inbox via Composio

---

## Project Structure

```
sales-agent/
├── agent_setup.py       # Creates and stores the Agent and Environment (run once)
├── session_runner.py    # Creates a Session, sends the task, streams events back
├── email_sender.py      # Sends the final report via Composio Gmail
├── main.py              # Entry point — connects all three modules
├── agent_config.json    # Auto-generated — stores Agent and Environment IDs
└── setup_gmail.py       # One-time Gmail authorization via Composio
```

---

## How It Works

This project uses two external platforms:

**Anthropic Claude Managed Agents** runs the AI agent in a managed cloud environment. The agent uses built-in web search tools to find target companies and decision makers. You interact with it by creating a Session, sending a user event with the task description, and streaming events back to your script.

**Composio** handles Gmail authorization and email delivery. After a one-time OAuth flow, Composio stores your Gmail credentials and exposes a `GMAIL_SEND_EMAIL` tool that your script calls directly after the agent finishes its search.

The agent and the email step are intentionally separated: the agent only searches, and your Python script handles delivery.

```
main.py
  │
  ├── agent_setup.py        Creates Agent + Environment (once)
  │
  ├── session_runner.py     Sends task → streams events → returns result
  │     │
  │     ├── session.status_running    Agent started
  │     ├── agent.message             Claude's output (streamed)
  │     ├── agent.tool_use            Tool being called (e.g. web_search)
  │     ├── tool_result               Tool returned a result
  │     └── session.status_idle       Task complete
  │
  └── email_sender.py       Sends result to inbox via Composio Gmail
```

---

## Prerequisites

- Python 3.11+
- An [Anthropic Console](https://console.anthropic.com) account with API access
- A [Composio](https://composio.dev) account
- A Gmail account to receive results

---

## Setup

### 1. Clone the repository and install dependencies

```bash
git clone <your-repo-url>
cd sales-agent
pip install anthropic composio-anthropic
```

### 2. Set environment variables

Add the following to your `~/.zshrc` (or `~/.bashrc`):

```bash
export ANTHROPIC_API_KEY="your-anthropic-api-key"
export COMPOSIO_API_KEY="your-composio-api-key"
```

Then reload:

```bash
source ~/.zshrc
```

### 3. Authorize Gmail via Composio

Run the one-time Gmail authorization flow:

```bash
python setup_gmail.py
```

This opens a browser window. Sign in with the Gmail account you want to receive results on. After authorizing, the credentials are stored in Composio and reused on every subsequent run.

### 4. Set your email address

Open `main.py` and update this line:

```python
YOUR_EMAIL = "your-email@gmail.com"
```

---

## Running the Agent

```bash
python main.py
```

On the first run, the script creates a new Agent and Environment and saves their IDs to `agent_config.json`. On all subsequent runs, it reuses those IDs directly.

To change the target customer profile, edit the `task` variable in `main.py`:

```python
task = """Our product is an enterprise HR SaaS platform that helps companies
with 500+ employees manage performance reviews.

Target customers: HR Directors at US-based tech companies.

Please find 5 matching target companies and their HR Directors' contact information."""
```

---

## Agent Configuration

The agent is configured in `agent_setup.py`. Key parameters:

| Parameter | Value | Description |
|---|---|---|
| `model` | `claude-sonnet-4-6` | The Claude model powering the agent |
| `tools` | `agent_toolset_20260401` | Built-in toolset: web search, web fetch, bash, file operations |
| `mcp_servers` | None | Not used — email is handled by the Python script layer |
| `skills` | None | Not used — behavior is defined in the system prompt |
| `permission_policy` | Default (`always_allow`) | All built-in tools run automatically without confirmation |

To reset and recreate the Agent and Environment, delete `agent_config.json` and run `main.py` again:

```bash
rm agent_config.json
python main.py
```

---

## Key Concepts

**Agent** — A reusable configuration unit: model + system prompt + tools. Created once, referenced by ID on every run.

**Environment** — The cloud container where the agent executes. Provides a sandboxed runtime with network access and a file system.

**Session** — A single task execution instance. Combines an Agent and an Environment, starts idle, transitions to running when the first user event is sent, and returns to idle when the task is complete.

**Event Stream** — A real-time stream of events flowing back from the agent as it works: status changes, text output, tool calls, and tool results.

**Composio** — Handles Gmail OAuth and provides the `GMAIL_SEND_EMAIL` tool. The agent never touches Gmail directly — email delivery happens in the Python script layer after the agent finishes.

---

## Limitations

- Email addresses in the prospect list are inferred from public email format patterns and are not verified. Use a tool like Hunter.io or ZoomInfo to confirm before outreach.
- The agent uses web search and may occasionally return outdated contact information. Always verify decision maker titles before reaching out.
- Gmail credentials authorized via Composio are scoped to the account used during `setup_gmail.py`. To switch accounts, re-run the setup script.
