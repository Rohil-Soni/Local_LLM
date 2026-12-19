# Handoff: Termux Phone Agent

Paste this file and LOGBOOK.md into a new chat, then say: "Continue from the Handoff. Next step is Phase 1 / Step 3."

## 1. What we are building

A hands-free Android agent that runs in Termux on the user's phone.

- Triggers (CLI now; cron and Tasker events later) send a prompt to Claude's cloud API.
- The model reply must be strict JSON.
- The agent runs only allowlisted actions on the phone: `notify`, `clipboard_set`, `log_only`.
- The API key comes from an environment variable.
- The LLM call is isolated in `ask_claude(prompt, system_prompt)`, so the endpoint can later be swapped for a self-hosted model over Tailscale without changing triggers or actions.

MVP = working cloud call + 3 actions + 1 trigger type + a 24-hour dry run.

## 2. Learning goal (binding)

The user is learning while building. Each step succeeds only when the user can explain and debug it alone, not just when the code runs.

Teaching loop for every step:
1. Explain the one new concept in 3–5 plain sentences, with an analogy if it helps.
2. The user types the code and commands. Give them in code blocks and explain non-obvious lines.
3. For errors: ask what the user thinks the message means first, then confirm or correct.
4. Checkpoint: one short check question. Wait for the answer.
5. Name mistake patterns when they happen.
6. Keep explanations short.
7. Work one step at a time. Do not start the next step unprompted. End with "ready to continue?" and stop.

## 3. Hard rules (apply throughout)

Must-haves:
- The API key is read only from `ANTHROPIC_API_KEY`. Never hardcoded, printed, logged, or pasted in chat.
- LLM calls go only through `ask_claude(prompt, system_prompt)`.
- `BASE_URL` and `MODEL` are named constants at the top of `agent.py`.
- `timeout=30` on every HTTP request.
- Model output is parsed with `json.loads()` inside try/except. Anything else is rejected, logged, and not executed.
- Action allowlist is exactly `notify`, `clipboard_set`, `log_only`. Each maps to a fixed subprocess call with an argument list.
- Logs go to `~/agent.log`: timestamp, action name, status, HTTP code. Prompt text truncated to 80 characters.

Avoid-list:
- No `os.system()`, no `shell=True`, no `eval`/`exec` on model output, no shell strings built from model text.
- No API key in any committed file or in shell history.
- No Google Play build of Termux. F-Droid only.
- No Python dependencies beyond `requests`.
- No home server, reverse proxy, Tailscale, or SSH server until the deferred phase.
- No actions outside the three in the allowlist.

Repo rules:
- Every edit, command, PR text, and logbook entry goes in its own code block.
- Never give PR merge commands. The user merges PRs manually.
- After the user confirms a merge, check the repo to confirm the step landed before giving the next step.
- LOGBOOK.md is pushed to GitHub with each step's commit or PR.

## 4. Environment and layout

- Everything runs on the phone in the Termux app. The laptop is not involved. Typing is easier with a Bluetooth keyboard, or by copying commands from chat into Termux.
- Phone autocorrect can turn straight quotes into curly quotes, which breaks commands. Watch for this.
- Folder layout:

```text
~/agent/
├── agent.py     # ask_claude(), JSON parsing (Phase 2), dispatcher (Phase 2), logging (Phase 3)
├── .agent_env   # export ANTHROPIC_API_KEY="..." (chmod 600, never committed)
├── LOGBOOK.md   # append-only log
└── .gitignore   # added in Step 5 so .agent_env is never committed
```

- Endpoint: `https://api.anthropic.com/v1/messages`, with headers `x-api-key`, `anthropic-version: 2023-06-01`, and `content-type: application/json`.
- Model: `claude-haiku-5-5` is the candidate string. It must be confirmed on the Anthropic models page before use, and the confirmed string goes in the logbook.

## 5. Current status

Phase 1 (setup and baseline call):

| Step | Status | Notes |
|---|---|---|
| 1. Install Termux, Termux:API, Python, requests | Done | Python 3.14.10 and requests 2.34.2 verified. |
| 2. Create ~/agent, key file, bashrc source | Done | `key loaded: yes`. Check question still open. An exposed key was revoked and replaced; confirm the old key is deleted in the console. |
| 3. Write agent.py | Not finished | Constants block drafted (imports, BASE_URL, MODEL, TIMEOUT_SECONDS). Waiting on: the confirmed model string, the syntax-check output, and the next sections (ask_claude, CLI entry point). |
| 4. Test three cases | Not started | (a) valid key returns a reply; (b) key unset exits non-zero with a readable message; (c) invalid key prints a readable 401 and exits non-zero. |
| 5. GitHub repo, .gitignore, logbook commit | Not started | Repo name not yet given. |

Phases 2 to 4 are not started:
- Phase 2: JSON parsing and the three-action dispatcher.
- Phase 3: retry/backoff and file logging to `~/agent.log`.
- Phase 4: triggers (CLI, cron, Tasker events) and the 24-hour dry run.

## 6. Open decisions

1. **Always-on voice listening.** The user wants the agent to listen all day and act only on tasks, such as "call Papa." Our recommendation is staged:
   - Build Phases 1–4 as planned first.
   - Add a voice phase after the dry run. It would use a spoken wake word, so only speech after the wake word is sent to the model.
   - Require confirmation before any call or message action.
   - Record the decision in the logbook before any build starts.

   Concerns to keep in view: privacy for other people's speech sent to the cloud API, cost and battery of per-sentence model calls, false triggers from ordinary conversation, injected commands from TV or other people, and the lack of a call action in the allowlist. Termux:API speech-to-text is one-shot, so always-on listening would need a loop. Verify current Termux:API options before planning.

   Status: not decided. Do not build voice features until the user picks a path.

2. **GitHub repo name.** Needed for Step 5. Ask for it at that step.

## 7. Next step

Phase 1 / Step 3: write `agent.py` section by section.

Already given to the user: the constants block (imports `os`, `sys`, `requests`; `BASE_URL`, `MODEL`, `TIMEOUT_SECONDS`). Still needed:
- Ask the user to confirm the model string on the models page and note it in the logbook.
- Ask for the syntax-check output (`ast.parse` prints `ok`).
- Then give `ask_claude(prompt, system_prompt)`, with the concept explained first (HTTP request/response, headers, status codes, timeouts), and the user types it.
- Then the CLI entry point.

Phase 1 Step 3 concept reminder: HTTP sends a request (address, headers, body) and gets a response (status code and body). 200 means success. 401 means bad key.

## 8. Pitfalls already hit

- An empty key was saved because the paste never reached the variable. Check the key length with `echo ${#KEY}` before writing the file. A 0 means the paste failed.
- A key appeared on screen during a redo. Never run commands that echo the key. Never paste it in chat. If it appears, revoke it immediately.
- Phone autocorrect can change quotes. Type commands in Termux, or copy them from chat.
- The user sometimes struggles with multi-line instructions. Give one command at a time, with the expected output.
