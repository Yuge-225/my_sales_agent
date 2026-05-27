# 0. Initialize the Anthropic client

# 1. create a session = combines Agent + Environment into a running instance
    # 1.1 status started as idle, waiting for the first user event
    # 1.2 send the first user event to trigger the agent (idle -> running)
    # 1.3 stream events back from the agent (each event represents one thing that happened during execution)
        # if event.type == session.status_running, print("Agent started working")
        # elif event.type == "agent.message": we print the final contents from Claude Code
        # elif event.type == "agent.tool_use": agent decides to call tools, print what tools and what actions the Agent is working
        # elif event.type == "tool_result": agent finish using tools, display the results returned from tools
        # elif event.type == "session.status_idle": Agent is done with the task / wait for user's feedback
        # elif event.type == "session.error": show error message
import anthropic

# Initialize the Anthropic client
client = anthropic.Anthropic()

def run_prospecting_task(agent_id, environment_id, task_description):
    """
    Create a Session, send the task as a user event,
    and stream events back until the task is complete.
    Returns the final report text.
    """

    # Create a Session: combines Agent + Environment into a running instance
    # Status starts as idle, waiting for the first user event
    print("Creating session...")
    session = client.beta.sessions.create(
        agent=agent_id,
        environment_id=environment_id,
        title="Sales Prospecting Task"
    )
    print(f"Session created: {session.id}")
    print(f"Status: idle, waiting for first message...\n")

    # Send the first user event to trigger the agent
    # This transitions the session from idle -> running
    client.beta.sessions.events.send(
        session.id,
        events=[
            {
                "type": "user.message",
                "content": [{"type": "text", "text": task_description}]
            }
        ]
    )

    # Stream events back from the agent
    # Each event represents one thing that happened during execution
    print("=" * 50)
    full_result = []
    current_message = []

    with client.beta.sessions.events.stream(session.id) as stream:
        for event in stream:

            # Session transitioned from idle -> running
            if event.type == "session.status_running":
                print("Agent started working\n")

            # Claude's text output, streamed as it arrives
            elif event.type == "agent.message":
                if hasattr(event, 'content') and event.content:
                    for block in event.content:
                        if hasattr(block, 'text'):
                            print(block.text, end="", flush=True)
                            current_message.append(block.text)

                # Only keep messages that contain the final report
                message_text = "".join(current_message)
                if "---" in message_text:
                    full_result = [message_text]
                current_message = []

            # Agent is calling a built-in tool (web_search, web_fetch, etc.)
            elif event.type == "agent.tool_use":
                tool_name = getattr(event, 'name', 'unknown tool')
                print(f"\n[Tool] {tool_name}")
                if hasattr(event, 'input') and event.input:
                    print(f"[Input] {event.input}")

            # Tool returned a result back to the agent
            elif event.type == "tool_result":
                print(f"[Tool result received]\n")

            # Session transitioned back to idle -> task complete
            elif event.type == "session.status_idle":
                stop = getattr(event, 'stop_reason', None)
                if stop and stop.type == "end_turn":
                    print("\nSearch complete")
                    break
                elif stop and stop.type == "requires_action":
                    print("\nSession paused, waiting for action")
                    break

            # Something went wrong
            elif event.type == "session.error":
                print(f"\nError: {event}")
                break

    print("=" * 50)
    print(f"Session ID: {session.id}\n")

    return "".join(full_result)