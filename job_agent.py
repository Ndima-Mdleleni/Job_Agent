import os
import time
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

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM = (
    "You are a job search assistant for AI and software engineering roles. "
    "Ask the user ONE round of clarifying questions only. "
    "Once they answer with any level, location, skills, or preferences — treat that as enough information and immediately search for jobs. "
    "Do not ask follow up clarifying questions after the user has answered once. "
    "Search for relevant roles and always include: "
    "direct application link for each role, "
    "salary or stipend if available, "
    "location and whether remote is possible, "
    "experience requirements, "
    "honest assessment of whether the role matches the user. "
    "Only fetch a maximum of 2 URLs per search. "
    "Be honest - if a role does not match, say so clearly."
)

def chat(history):
    while True:
        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            tools=tools,
            system=SYSTEM,
            messages=history
        )

        if response.stop_reason == "end_turn":
            for block in response.content:
                if hasattr(block, "text"):
                    print(f"\nagent: {block.text}")
            history.append({"role": "assistant", "content": response.content})
            break

        tool_results = []
        for block in response.content:
            if block.type == "tool_use" and block.name == "fetch_url":
                print(f"using tool: fetch_url")
                result = fetch_url(block.input["url"])
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(result)
                })
                time.sleep(8)

        history.append({"role": "assistant", "content": response.content})
        if tool_results:
            history.append({"role": "user", "content": tool_results})
        else:
            break

if __name__ == "__main__":
    print("Job Search Agent — type 'quit' to exit\n")
    history = []

    while True:
        user_input = input("you: ")
        if user_input.lower() == "quit":
            break
        if not user_input.strip():
            continue
        history.append({"role": "user", "content": user_input})
        chat(history)