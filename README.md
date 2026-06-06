# Job Search AI Agent

An AI agent that autonomously searches, retrieves, and summarises job listings based on your criteria.

## What it is
A multi-step AI agent powered by the Claude API that takes a job search goal, 
searches the web, reads listing pages, filters results, and presents structured 
findings — all without you managing any of the steps.

## How it works
The agent follows the ReAct loop — Reasoning and Acting:
1. **Think** — Claude reasons about what to do next
2. **Act** — uses web search or URL fetch tools
3. **Observe** — reads the result
4. **Repeat** — until the goal is complete

## Tools
- **Web Search** — Anthropic's built-in search tool, finds relevant job listings
- **URL Fetch** — custom tool that reads the full content of a specific page

## How to run it
pip install anthropic requests

Set your Anthropic API key:
export ANTHROPIC_API_KEY="your-key-here"

Run the agent:
python3 job_agent.py

Then type your job search goal when prompted.

## Example goals
- "Find junior AI engineer jobs in Cape Town, entry level only"
- "Find AI learnerships in South Africa 2026 with application links"

## What I learned
In this project I learned the difference between dependent and independent AI systems — single loop lifecycle models versus multi-step autonomous models. While building my previous projects I couldn't imagine building an AI that makes its own choices, but what was even more fascinating was discovering how naturally it sits on everything I'd been learning. An agent is just a language model, tools, a framework, and memory — all things I'd been building one by one, now coming together.

One thing that shifted my thinking was how the agent communicates with itself in text rather than pure mathematics like before. I also had to rethink memory — moving from st.session_state in the RAG system to a conversation history approach that persists across every thought, tool call, and observation.

The most frustrating issue was hitting the rate limit. The agent was consuming too many tokens because it was fetching full web pages — made worse when I asked it to retrieve direct links. The fix was reducing what fetch_url returns from 3000 to 1000 characters. Simple change, real impact. Overall it's always rewarding to see your code work well — and this one will keep improving.

## Built with
- Python
- Anthropic Claude API
- Requests