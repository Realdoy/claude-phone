<p align="center"><img src="site/og.jpg" alt="Seek Phone: a phone call with Claude" width="720"></p>

# Seek Phone

Claude calls you when it's done. You call Claude when you need something. Real calls on your phone, running on your own server, with no phone company and no per-minute price.

By **[Seek](https://realdoy.github.io/seek/)**, who also make the Seek browser.

**[Website](https://realdoy.github.io/seek-phone/)** · **[Auf Deutsch](https://realdoy.github.io/seek-phone/de/)**

## Let Claude set it up

Paste this into [Claude Code](https://code.claude.com) on your computer:

```
Set up https://github.com/Realdoy/seek-phone for me
```

Claude reads the guide in this repo ([CLAUDE.md](CLAUDE.md)) and does the work. You only make two free Linphone accounts and type your passwords yourself. In the normal Claude chat it works too, but there Claude can't reach your server, so it tells you what to type, step by step.

## Or do it yourself

On the server:

```sh
git clone https://github.com/Realdoy/seek-phone
cd seek-phone
./setup.sh
```

It asks a few questions, builds everything and says when the phone is online.

## What you need

| | |
|---|---|
| **A server of your own** | Linux with Docker that stays on: a mini PC, an old PC, a VM. 64-bit Intel or AMD, about 3 GB free memory and 8 GB disk. No graphics card. ARM (Raspberry Pi) is untested. |
| **A paid Claude plan** | Calls use Claude Code with your own plan and count towards its limits. |
| **Two Linphone accounts** | Free, at [subscribe.linphone.org](https://subscribe.linphone.org): one for you, one for Claude. |
| **The Linphone app** | Free, for iPhone and Android. Tested on an iPhone. |

No server of your own? [Tell me if you'd want it without one](https://github.com/Realdoy/seek-phone/issues/1).

## What it can do

- **Call you** from any Claude Code session (`call_user`), tell you what happened, and bring your answer back as a transcript.
- **Answer your calls** and talk in English or German. You can interrupt it. Coughs and rustling don't.
- **Know your voice.** It learns it on your first call, so people talking in the background don't interrupt it or get an answer. Someone else wants to talk? Say "listen to everyone".
- **Look through your camera** when you turn it on in the call.
- **Search the web**, send you links in the chat, remember things, call you back later.
- **Control your home** through Home Assistant (optional). It asks before locks, alarms and heating.
- **Use your Windows PC** (optional): open and close apps, files, music, find and read documents, look something up in Gmail, or do a whole task with Claude Code.
- **Know your Claude chats** (with the Windows PC): "Which chats are open, and what are they working on?" You can also pass something on: "Tell the website chat to make the title bigger."
- **Ring by itself** (with the Windows PC): when a chat is done after five minutes or more, failed, or waits for you, and nobody has touched the PC for two minutes. Between 22:30 and 8:00 it writes instead. Turn it off by saying "don't call me by yourself any more".

## /seek-phone: a chat that always calls you

A plugin for Claude Code. Type `/seek-phone` in a chat, and from then on that chat calls you when a task is done, something fails or it needs a decision, also for short tasks and on a Mac or Linux. In Claude Code, once:

```
/plugin marketplace add Realdoy/seek-phone
/plugin install seek-phone@seek
```

If another command has the same name, its full name is `/seek-phone:seek-phone`. `/seek-phone off` stops it. It needs your Seek Phone server, connected with the `claude mcp add` line that `setup.sh` prints.

## Settings

`setup.sh` asks for the important ones. All of them are in [.env.example](.env.example). After a change: `docker compose up -d`.

**Portainer:** Stacks → Add stack → Repository, this repo's address, Compose path `compose.yml`, and the values from `.env.example` as environment variables.

**Home Assistant:** add the *Model Context Protocol Server* integration, expose only the devices Claude may use, make a long-lived access token, then run `./setup.sh` again.

**Windows PC:** needs Python 3.12 or newer and Claude Code. Get the repo there too and run:

```powershell
powershell -ExecutionPolicy Bypass -File pc\install.ps1
```

For emails, connect Gmail in your Claude account. If you have several, name the connectors in the Windows variable `PC_GMAIL`, separated by commas.

It asks whether the PC may ring you by itself, and adds one hook to `~/.claude/settings.json`, so it notices when a chat waits for a permission. `pc\uninstall.ps1` removes both.

**Update:** `git pull && docker compose up -d --build`. On the Windows PC: `git pull`, then run `pc\install.ps1` again.

## Is it safe?

- **Only you get through.** Calls from any other address are hung up on, and Claude can only ring yours.
- **Speech stays on your server.** Recognition and voice run there. What you said goes to Claude as text, plus a picture if your camera is on.
- **On the PC, a spoken yes is checked in code.** Deleting, installing or sending starts only if your very next sentence after the question is a clear yes. Jobs that only read your files and write new ones into `Documents\Seek Phone` start right away. Passwords, payments and security settings are off limits by phone.
- **Permission prompts stay yours.** Claude can ring because one is waiting, but it can't answer it on the phone.
- **Claude Projects:** threads that work on your PC show up on the phone and can ring. Threads in the cloud can't reach your server, so they can't.
- **The PC opens no port.** It asks the server for work, and both sides sign every message.
- **Emails are read-only.**
- **Keep port 8095 inside your home network.** Don't forward it in your router. Traffic to it is not encrypted.
- To know your voice, it keeps a voice print (a list of numbers, no recording). It stays on your server, in the same volume as the notes: `docker compose exec phone rm /home/phone/data/my-voice.npy` deletes it.
- Notes and call transcripts are stored in the Docker volume `seek-phone_data`. `docker compose down -v` deletes them.

It's still an AI that acts on what it hears, and it can make mistakes. Only connect what you're comfortable with.

## How it works

```
Your phone (Linphone app)
   │  encrypted call over sip.linphone.org
   ▼
Your server, one Docker container
   linphone-daemon ─► Parakeet (speech to text) ─► Claude Code
          ▲                                            │
          └────────── Supertonic (voice) ◄─────────────┤
                                                       ├─► Home Assistant
   MCP server :8095 ◄── your Claude Code sessions      └─► Windows PC
```

## Support

Seek Phone is free. If it helps you, you can [buy us a coffee](https://ko-fi.com/realdoy).

## Thanks

[Linphone](https://www.linphone.org) by Belledonne Communications · [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) · [Parakeet](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) by NVIDIA · [WeSpeaker](https://github.com/wenet-e2e/wespeaker) · [Supertonic](https://github.com/supertone-inc/supertonic) · [Piper](https://github.com/OHF-Voice/piper1-gpl). Each has its own licence; they are downloaded when you build or first start it.

An independent project by Seek (Realdoy). Not made by, connected to or endorsed by Anthropic or Belledonne Communications. Claude is a trademark of Anthropic.

[MIT licence](LICENSE)
