---
name: seek-phone
description: Call the user on their phone from now on in this chat, whenever a task is done, something fails or a decision is needed. Use when the user types /seek-phone, or says "call me when you're done", "call me if something comes up" or "ruf mich an, wenn was ist".
argument-hint: "[off, or what to call about]"
---

# Seek Phone: call the user when something is up

The user typed: $ARGUMENTS

If that is "off", "stop" or "aus": don't call any more in this chat, say so in one line, and stop here.
If it names something to call about, call only for that. Otherwise the rules below hold for the rest of this chat, also for later tasks.

## First
Find the phone tools `call_user`, `call_result` and `send_message`. They belong to the user's own MCP server, usually named `seek-phone` or `claude-phone`; load them first if they are deferred. Don't use another phone service that costs money.
If they are missing, say that Seek Phone isn't connected here and that https://github.com/Realdoy/seek-phone shows how. Then go on without calls.
If this chat runs in the cloud (a Claude Project thread or a cloud session), say that plainly: the phone server is in the user's home network and can't be reached from there. A chat or project thread that runs on their own computer can call.
If they are there, say in one line that you will call, and carry on with the work. Don't make a test call.

## When to call
- A task is finished, however short it was. Say what came out.
- Something failed and you can't fix it yourself.
- You need a decision or an answer before you can go on. Call instead of only asking in the chat.

Call once for each thing, and put several things into one call. Don't call for progress reports. Between 22:30 and 8:00, use `send_message` instead, unless the user said that calls are fine at night.

## How to call
1. `call_user` with a short `reason`, and in `context` the result, the open questions with their options, and the background needed to talk about it.
2. Then `call_result`, again and again, until the call is over.
3. Read the transcript and do what the user said in it. Call again when that is done.
4. Not answered, or it failed: send one text with `send_message` and don't call again for the same thing. Write the question in the chat too, and go on with whatever doesn't depend on it.

## Always
- No passwords, keys or other secrets in calls or messages.
- A yes on the phone is not approval for deleting, publishing, paying or changing security settings. Ask for those in the chat; the call can say that a question waits there.
