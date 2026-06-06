import os
import json
import requests
import anthropic

def fetch_url(url):
    try:
        response = requests.get(url, timeout=10)
        return response.text[:1000]
    except Exception as e:
        return f"failed to fetch: {str(e)}"
    
tools = [
    {
        "type": "web_search_20250305",
        "name": "web_search"
    },
    {
        "name": "fetch_url",
        "description": "Fetches the full content of a url. Use this to read a job listing in detail after finding it.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The url to fetch"
                }
            },
            "required": ["url"]
        }
    }
] 

conversation_history = []

def remember(role, content):
    conversation_history.append({
        "role": role,
        "content": content
    })

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

def run_agent(goal):
    print(f"\ngoal: {goal}\n")
    remember("user", goal)

    while True:
        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=4096,
            tools=tools,
            messages=conversation_history
            )

        if response.stop_reason == "end_turn":
            for block in response.content:
                if hasattr(block, "text"):
                    print(f"\nagent: {block.text}")

            break

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                tool_name = block.name
                tool_input = block.input

                print(f"using tool: {tool_name}")
                print(f"input: {tool_input}\n")

                if tool_name == "fetch_url":
                    result = fetch_url(tool_input["url"])
                else:
                    result = f"tool {tool_name} was handled by Claude"

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(result)
                })

        remember("assistant", response.content)
        remember("user", tool_results)

if __name__ == "__main__":
     goal = input("what do you want to research: ")
     run_agent(goal)