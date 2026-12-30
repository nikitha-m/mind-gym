import json
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from tools import TOOLS, read_file

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-120b"
MAX_CALLS = 10
MAX_SECONDS = 5 * 60


def get_api_key():
    # Get the API key
    for line in ENV_FILE.read_text().splitlines():
        if line.startswith("GROQ_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("GROQ_API_KEY is not in .env")


def call_llm(messages):
    body = {"model": MODEL, "messages": messages, "tools": TOOLS}
    headers = {
        "Authorization": f"Bearer {get_api_key()}",
        "Content-Type": "application/json",
        "User-Agent": "python-client",
    }
    request = Request(URL, data=json.dumps(body).encode(), headers=headers)
    with urlopen(request, timeout=60) as response:
        reply = json.load(response)
    return reply["choices"][0]["message"]


# Make decisions
# use tools 
def run_tool(call):
    inputs = json.loads(call["function"]["arguments"])
    try:
        return read_file(**inputs)
    except FileNotFoundError:
        return f"Error: {inputs['path']} does not exist"
    except OSError as error:
        return f"Error: {error}"


def run_agent(messages):
    end_time = time.monotonic() + MAX_SECONDS
    for _ in range(MAX_CALLS):
        if time.monotonic() > end_time:
            return "Timeout: 5 minutes passed, no answer found"
        try:
            reply = call_llm(messages)
        except HTTPError as error:
            return f"Error {error.code}: {error.read().decode(errors='replace')}"
        messages.append(reply)
        if not reply.get("tool_calls"):
            return reply["content"]
        for call in reply["tool_calls"]:
            print("Tool call:", call["function"]["name"], call["function"]["arguments"])
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": run_tool(call)})
    return f"Timeout: {MAX_CALLS} LLM calls used, no answer found"


# Form output
# return output to user

if __name__ == "__main__":
    messages = []
    while True:
        question = input("You: ").strip()
        if question == "exit":
            break
        if not question:
            continue
        messages.append({"role": "user", "content": question})
        print("LLM:", run_agent(messages))
