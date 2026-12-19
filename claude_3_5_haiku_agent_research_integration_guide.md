# Research & Implementation Guide: Termux Agent with Claude 3.5 Haiku

This document outlines the technical steps, architecture, and best practices for building a lightweight, automated Python agent script in **Termux (Android)** that connects directly to **Anthropic's Claude 3.5 Haiku** API.

---

## 1. Why Claude 3.5 Haiku for Phone Automation?
* **Low Latency:** Designed for fast responses, making it ideal for interactive CLI prompts and background automation triggers.
* **Strong Instruction Following:** Excels at adhering to strict system prompts and returning structured JSON payloads required for automated script execution.
* **Cost-Effective:** Significantly cheaper per token than larger frontier models, keeping continuous automation affordable.
* **Model Identifier:** `claude-3-5-haiku-20241022` (verify the latest alias in the Anthropic API documentation if needed).

---

## 2. Environment Setup (Termux)

Install **Termux** (and optionally **Termux:API**) from **F-Droid**. Avoid the outdated Google Play Store build.

```bash
# Update package repositories and installed packages
pkg update && pkg upgrade -y

# Install Python
pkg install python -y

# Install the requests library (or the official Anthropic SDK)
pip install requests
```

*(Alternative: To use the official SDK instead of raw HTTP requests, run `pip install anthropic`.)*

---

## 3. Secure API Key Management

Never hardcode your Anthropic API key directly inside your Python script.

1. Obtain your API key from the [Anthropic Console](https://console.anthropic.com/).
2. Store it as an environment variable in your shell configuration:
   ```bash
   echo 'export ANTHROPIC_API_KEY="sk-ant-your-key-here"' >> ~/.bashrc
   source ~/.bashrc
   ```
3. Verify it is loaded:
   ```bash
   echo $ANTHROPIC_API_KEY
   ```

---

## 4. Anthropic Messages API Specification

When calling Claude 3.5 Haiku without an SDK, send a `POST` request to the Messages endpoint.

* **Endpoint:** `https://api.anthropic.com/v1/messages`
* **Required Headers:**
  * `x-api-key`: Your `ANTHROPIC_API_KEY`
  * `anthropic-version`: `2023-06-01`
  * `content-type`: `application/json`
* **Minimal JSON Payload:**
  ```json
  {
    "model": "claude-3-5-haiku-20241022",
    "max_tokens": 512,
    "system": "You are a concise phone automation agent. Respond with clear actions or answers.",
    "messages": [
      {"role": "user", "content": "Summarize my next steps."}
    ]
  }
  ```

---

## 5. Starter Python Agent Script (`agent.py`)

Create `agent.py` in Termux using `nano agent.py` or `cat << 'EOF' > agent.py`:

```python
import os
import sys
import requests

API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-3-5-haiku-20241022"
API_KEY = os.environ.get("ANTHROPIC_API_KEY")

if not API_KEY:
    print("Error: ANTHROPIC_API_KEY environment variable is not set.", file=sys.stderr)
    sys.exit(1)

def ask_claude(prompt: str, system_prompt: str = "You are a concise Android automation agent.") -> str:
    headers = {
        "x-api-key": API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    payload = {
        "model": MODEL,
        "max_tokens": 512,
        "system": system_prompt,
        "messages": [
            {"role": "user", "content": prompt}
        ],
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data["content"][0]["text"]
    except requests.exceptions.RequestException as e:
        return f"Request failed: {e}"
    except (KeyError, IndexError) as e:
        return f"Unexpected API response format: {e}"

if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_input = " ".join(sys.argv[1:])
    else:
        user_input = input("Agent prompt: ").strip()

    if not user_input:
        print("No prompt provided.")
        sys.exit(0)

    print(ask_claude(user_input))
```

### Running the Script
```bash
# Interactive mode
python agent.py

# Direct command-line argument mode
python agent.py "Give me a 3-step checklist to verify my server is reachable."
```

---

## 6. Advancing to Structured Actions & Tool Use

To turn this from a Q&A script into an automated **agent**:
1. **Strict JSON Output:** Instruct Claude in the `system` prompt to return only valid JSON (e.g., `{"action": "notify", "message": "..."}`), then parse it using Python's `json.loads()`.
2. **Termux:API Integration:** Use Python's `subprocess.run()` to execute safe, predefined commands such as:
   * `termux-notification --title "Agent" --content "..."`
   * `termux-clipboard-set "..."`
3. **Safety Guardrails:** Never pass raw LLM text directly into `os.system()` or shell execution. Always validate the action name against an explicit allowlist.

---

## 7. Mobile Reliability & Troubleshooting
* **Battery Optimization:** Exclude Termux from Android's battery optimization settings so background tasks are not terminated.
* **Wake Lock:** Run `termux-wake-lock` before starting long-running loops, and `termux-wake-unlock` when finished.
* **Common HTTP Errors:**
  * `401 Unauthorized` — Missing or invalid `ANTHROPIC_API_KEY`.
  * `400 Bad Request` — Invalid JSON structure or outdated `anthropic-version` / `model` name.
  * `429 Too Many Requests` — Rate limit hit; implement exponential backoff retries.