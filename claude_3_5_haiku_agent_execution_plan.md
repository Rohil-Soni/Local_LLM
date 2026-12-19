# Execution Plan: Termux + Claude 3.5 Haiku Phone Agent

A phased, actionable checklist to take your automated phone agent from initial setup to reliable background execution—built to pair directly with `research.md`.

---

## Phase 1: Environment & Credentials Setup
- [ ] **Install Termux & Termux:API** from **F-Droid** (do not use the Google Play Store build).
- [ ] **Update packages & install dependencies:**
  ```bash
  pkg update && pkg upgrade -y
  pkg install python -y
  pip install requests
  ```
- [ ] **Generate an Anthropic API key** in the [Anthropic Console](https://console.anthropic.com/) and set a conservative monthly spend limit.
- [ ] **Store the key securely** as an environment variable:
  ```bash
  echo 'export ANTHROPIC_API_KEY="sk-ant-your-key-here"' >> ~/.bashrc
  source ~/.bashrc
  ```
- [ ] **Verify environment variable** (`echo $ANTHROPIC_API_KEY`) prints your key without errors.

---

## Phase 2: Baseline Connectivity Test
- [ ] **Create `agent.py`** using the starter script from `research.md`.
- [ ] **Run a CLI test:**
  ```bash
  python agent.py "Reply with OK if you can read this."
  ```
- [ ] **Confirm error handling:** Temporarily test with an unset/invalid key to verify the script exits cleanly with a readable error instead of crashing silently.

---

## Phase 3: Upgrade from Chat Script to Agent (Structured Actions)
- [ ] **Update the `system` prompt** to enforce strict JSON output (e.g., `{"action": "notify", "title": "...", "message": "..."}`).
- [ ] **Add JSON parsing & validation** using Python's `json.loads()` inside a `try/except` block.
- [ ] **Implement an allowlist dispatcher:** Map approved action names (`notify`, `clipboard_set`, `log_only`) to safe `subprocess.run()` calls using `Termux:API`—never execute raw LLM strings in a shell.
- [ ] **Test each action manually** from Termux before connecting any automatic triggers.

---

## Phase 4: Reliability, Logging & Safety
- [ ] **Add local logging:** Write timestamped prompts, actions chosen, and HTTP error codes to `~/agent.log` for easy debugging.
- [ ] **Handle HTTP `429` & transient network errors:** Add a simple retry loop with exponential backoff and request timeouts (`timeout=30`).
- [ ] **Configure Android power settings:**
  - Exempt **Termux** and **Termux:API** from battery optimization.
  - Use `termux-wake-lock` only when running continuous background loops.

---

## Phase 5: Automation Triggers (Go Hands-Free)
- [ ] **Choose a trigger mechanism:**
  - *Scheduled checks:* Use `cron` (`pkg install cronie`) for periodic tasks.
  - *Event-driven triggers:* Pair with **Tasker** or **MacroDroid** to invoke `python agent.py "<event>"` on notifications, Wi-Fi changes, or time rules.
- [ ] **Run a 24-hour dry run** using `log_only` actions first to confirm stability, latency, and API token usage.

---

## Phase 6: Future Migration Path (Optional)
- [ ] **Keep the LLM call abstracted** inside `ask_claude()` so you can later swap the endpoint to a home-hosted **Ollama / `llama.cpp`** server over **Tailscale + Caddy** without rewriting your phone automation logic.