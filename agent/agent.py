import os
import sys
import requests

BASE_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-haiku-5-5"
TIMEOUT_SECONDS = 30

def ask_claude(prompt, system_prompt):
    headers = {
        "x-api-key": os.environ["ANTHROPIC_API_KEY"],
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": MODEL,
        "max_tokens": 512,
        "system": system_prompt,
        "messages": [{"role": "user", "content": prompt}],
    }
    response = requests.post(
        BASE_URL,
        headers=headers,
        json=body,
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.text

def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY is not set. Run: source ~/agent/.agent_env")
        sys.exit(1)
    if len(sys.argv) < 2:
        print('Usage: python agent.py "your prompt"')
        sys.exit(1)
    prompt = sys.argv[1]
    try:
        reply = ask_claude(prompt, "You are a helpful assistant.")
    except requests.HTTPError as error:
        print(f"Request failed with HTTP {error.response.status_code}. Check your API key.")
        sys.exit(1)
    except requests.Timeout:
        print("Request timed out. Try again.")
        sys.exit(1)
    print(reply)


if __name__ == "__main__":
    main()
