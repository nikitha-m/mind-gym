import json
from pathlib import Path
from urllib.request import Request, urlopen

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-120b"


def get_api_key():
    # Get the API key
    for line in ENV_FILE.read_text().splitlines():
        if line.startswith("GROQ_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("GROQ_API_KEY is not in .env")


def call_llm(prompt):
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}]}
    headers = {
        "Authorization": f"Bearer {get_api_key()}",
        "Content-Type": "application/json",
        "User-Agent": "python-client",
    }
    request = Request(URL, data=json.dumps(body).encode(), headers=headers)
    with urlopen(request, timeout=60) as response:
        reply = json.load(response)
    return reply["choices"][0]["message"]["content"]


# Make decisions
# use tools 
# Form output
# return output to user

if __name__ == "__main__":
    print(call_llm("Why does this build fail? Error: module 'requests' not found. Answer in 2 sentences."))
