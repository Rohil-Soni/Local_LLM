# Termux Phone Agent: LOGBOOK

Append only. One entry per completed step. Never rewrite past entries.

---

### [Phase 1 / Step 1] Install Termux and Termux:API from F-Droid — done
- What changed: Installed Termux and Termux:API from F-Droid (not the Play Store build). Ran `pkg update && pkg upgrade -y`, `pkg install python -y`, and `pip install requests`.
- Concept learned (in the user's words, from the check answer): `pkg` is Termux's package manager. It downloads and installs software from a trusted server. Termux comes from F-Droid because the Play Store build is outdated and its packages no longer work with current Android. The user first described `pkg` as a file format; this was corrected to "a command that downloads and installs packages."
- Decisions locked in: F-Droid builds only. Python and tools installed through `pkg`.
- Deviations from the plan: None.
- Open questions / follow-ups: None.
- Verified by: `python --version` returned 3.14.10. `python -c "import requests; print(requests.__version__)"` returned 2.34.2.

---

### [Phase 1 / Step 2] Create ~/agent and the key file — done
- What changed: Created `~/agent/`. Wrote `~/agent/.agent_env` containing one `export ANTHROPIC_API_KEY="..."` line, set to chmod 600. Appended `source ~/agent/.agent_env` to `~/.bashrc`. The key was entered through a hidden prompt (`read -s`), never typed into chat or shell history.
- Concept learned: Pending. The check question ("why is the key stored in .agent_env instead of agent.py?") has not been answered yet.
- Decisions locked in: The key is entered only locally on the phone. It is never pasted into chat, a file in the repo, or a screenshot.
- Deviations from the plan: The first attempt wrote an empty key (file size 28 bytes, meaning the paste never reached the variable). It was redone successfully. During the redo, a key appeared on screen. The user was told to revoke that key in the Anthropic console and create a new one. Cleanup confirmation is still open.
- Open questions / follow-ups: Confirm the exposed key was deleted in the console. Answer the Step 2 check question.
- Verified by: `ls -l ~/agent/.agent_env` shows `-rw-------` with a size of roughly 100 bytes or more. `bash -ic` test printed `key loaded: yes`.

---

### [Phase 1 / Step 3] Add constants and ask_claude to agent.py — done
- What changed: Created `~/agent/agent.py` with imports (os, sys, requests), the constants `BASE_URL`, `MODEL`, and `TIMEOUT_SECONDS = 30`, and the `ask_claude(prompt, system_prompt)` function. The function reads the key from `os.environ["ANTHROPIC_API_KEY"]`, sends a POST to `BASE_URL` with the required headers and `max_tokens`, uses `timeout=TIMEOUT_SECONDS`, and returns the raw `response.text`.
- Concept learned (in the user's words): `timeout` limits how long the program waits for a reply. If no reply arrives within 30 seconds, the connection closes on the program's side and the program stops waiting.
- Decisions locked in: The API key is read only from the environment, never written into `agent.py`. `MODEL` is `claude-haiku-5-5`, confirmed on the Anthropic models page (Claude API ID row, Haiku 5.5 column). The OpenRouter and AWS Bedrock formats are not used.
- Deviations from the plan: None.
- Open questions / follow-ups: The Step 3 test cases are not run yet. They belong to Step 4. Step 5 will add `.gitignore` and push `LOGBOOK.md` to GitHub.
- Verified by: `python -c "import ast; ast.parse(open('agent.py').read()); print('syntax ok')"` printed `syntax ok`. `grep -n "def ask_claude"` returned line 9. `grep -n "MODEL ="` returned `MODEL = "claude-haiku-5-5"`. `grep -n "timeout=TIMEOUT_SECONDS"` returned line 25, inside `requests.post(`.