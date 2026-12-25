# For Claude: set this up for the user, or change the code

If the user gave you this repository and wants Seek Phone, lead them through it. Do every step you can do yourself, one step at a time, in their language and in simple words. Check each step before the next.

## Rules
- Passwords, tokens and keys are typed by the user, into `setup.sh` or `pc/install.ps1`, which hide them. Never ask for them in the chat, never print `.env` or `pc/.api-token`.
- Don't open port 8095 to the internet and don't forward it in a router. It is for the home network only.
- Ask before you install Docker or change anything else on their server.

## What can you do here?
- **You can run commands** (Claude Code): do the steps below. If the server is another computer, use SSH, if the user has it set up.
- **You can only chat** (claude.ai or the app): you can't reach their server. Say so, then give them one command at a time and wait for what it shows. If they have Claude Code, suggest pasting the same link there, because it can do most steps itself.

## Setup
1. **Check the server.** Linux that stays on, a 64-bit Intel or AMD processor (ARM is untested), Docker with Compose, about 3 GB free memory and 8 GB disk: `uname -m; free -g; df -h .; docker compose version`. Docker Desktop on Windows or Mac won't do, because calls need `network_mode: host`. No server: an old PC with Debian or Ubuntu is enough.
2. **Two Linphone accounts** (user): both free at https://subscribe.linphone.org, one for the user, one for Claude. The user installs the Linphone app on their phone and logs in with their own.
3. **Claude token** (user): `claude setup-token` on a computer with Claude Code. Needs a paid Claude plan. They copy the text for step 5.
4. **Get the code** on the server: `git clone https://github.com/Realdoy/seek-phone && cd seek-phone`
5. **Run the setup** (user, in their own terminal, because it asks for secrets): `./setup.sh`. Over SSH: `ssh -t USER@SERVER "cd seek-phone && ./setup.sh"`. The first build takes several minutes.
6. **Check**: `curl http://SERVER:8095/healthz` answers `{"ok": true}`. If not: `docker compose logs --tail 50`.
7. **First call** (user): call Claude's Linphone name in the app. If the app shows "verify device", they read their two-character code to Claude, which says what to tap.
8. **Let Claude Code call them** (user): the `claude mcp add ...` line that setup.sh printed at the end contains the key, so they run it themselves. Then start a new Claude Code session and test with the `call_user` tool.
9. **When should Claude call?** Offer to add this to `~/.claude/CLAUDE.md`:
   > When a longer task (more than a few minutes) is finished, or you are blocked on a decision only I can make, call me with the seek-phone tools (`call_user`, then `call_result`) and act on the transcript. For small news use `send_message`. If I don't answer, send one message and don't call again. Never put passwords or keys in calls. A call is not approval for destructive, public or paid actions.
10. **A chat that always calls** (user): `/plugin marketplace add Realdoy/seek-phone`, then `/plugin install seek-phone@seek`. After that, `/seek-phone` in a chat makes that chat call whenever something is up.
11. **Optional:** Home Assistant (add its *Model Context Protocol Server* integration, expose only the wanted devices, then run setup.sh again), and the Windows PC: Python 3.12+, clone the repo there too, the user runs `powershell -ExecutionPolicy Bypass -File pc\install.ps1`.

## Portainer instead of a terminal
Stacks → Add stack → Repository → `https://github.com/Realdoy/seek-phone`, Compose path `compose.yml`, and the values from `.env.example` as environment variables (the user types them).

## Code
- `app/phone.py`: calls, speech, Claude, and the MCP server. `app/pc.py`: PC tools and the spoken-yes check. `app/snap.c`: camera add-on for linphone-daemon. `pc/helper.py`: runs on the Windows PC. `pc/chats.py`: the Claude chats there, and calls that come by themselves. `pc/event.py`: the hook that notices a waiting permission. `plugin/`: the `/seek-phone` plugin, listed in `.claude-plugin/marketplace.json`.
- Who is speaking: `Who` in `app/phone.py` tells the user from others by voice and loudness. `tests/test_voices.py` plays both.
- Tests: `tests/`, run by `.github/workflows/test.yml`.
- The safety rules live in code, not only in prompts (owner-only calls, spoken yes, signed messages). Don't move them into a prompt.
