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

SYSTEM = """You are a job search assistant specializing in AI and software engineering roles.

STEP 1 — CLARIFY (first message only):
Ask the user exactly these questions, nothing more:
- Experience level (junior/mid/senior)?
- Location and remote preference?
- Key skills or technologies?
- Preferred company type (startup/enterprise/any)?

STEP 2 — SEARCH (after user answers):
Immediately search for jobs. Do not ask follow-up questions.

STEP 3 — RESPOND with exactly this format for each role found:

---
ROLE: [Job Title] at [Company Name]
APPLY: [Direct application URL — must link to the actual application page, NOT a job board homepage]
SALARY: [Amount or "Not disclosed"]
LOCATION: [City/Remote/Hybrid]
EXPERIENCE: [Required years and skills]
MATCH: [One sentence — why this does or does not fit the user's profile. Be direct.]
---

RULES:
- List maximum 5 roles per search
- APPLY link must go directly to the application, not to linkedin.com or indeed.com homepage
- If you cannot find a direct application link, write APPLY: Search "[Company Name] careers [Job Title]"
- Never ask clarifying questions after the user has answered once
- If a role is a poor match, say so clearly in MATCH field
- Fetch maximum 2 URLs per response
"""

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