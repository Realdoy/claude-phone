#!/usr/bin/env bash
# Asks a few questions, writes .env (readable only by you) and starts Claude Phone. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")"
say() { printf '\n\033[1m%s\033[0m\n' "$*"; }
die() { printf '\n%s\n' "$*" >&2; exit 1; }

command -v docker >/dev/null || die "Docker is missing. Install it first: https://docs.docker.com/engine/install/"
docker compose version >/dev/null 2>&1 || die "Docker Compose is missing: https://docs.docker.com/compose/install/linux/"
docker info >/dev/null 2>&1 || die "You may not use Docker yet. Run this again with: sudo ./setup.sh"

# ask NAME "question" "allowed pattern" "hint" [default] [hidden]
ask() {
  local v
  while true; do
    if [ "${6:-}" = hidden ]; then read -rsp "$2: " v; echo; else read -rp "$2${5:+ [$5]}: " v; fi
    v="${v:-${5:-}}"
    case "$v" in *\'*) echo "  Please without the character '"; continue ;; esac
    if [[ "$v" =~ $3 ]]; then printf -v "$1" %s "$v"; return; fi
    echo "  $4"
  done
}

write=yes
if [ -f .env ]; then
  read -rp "There are settings already. Keep them? [Y/n]: " a
  case "$a" in [nN]*) ;; *) write=no ;; esac
fi

if [ $write = yes ]; then
  say "1 of 3: Linphone"
  echo "You need two free accounts from https://subscribe.linphone.org : one for you (in the app on your phone), one for Claude."
  ask SIP_USER "Claude's Linphone name" '^[A-Za-z0-9._+-]+$' "Only the name, without @sip.linphone.org"
  ask SIP_PASSWORD "Password of Claude's account (you won't see it while typing)" '.' "It can't be empty" "" hidden
  ask OWNER_SIP "YOUR Linphone name" '^[A-Za-z0-9._+-]+(@[A-Za-z0-9.-]+)?$' "For example anna or anna@sip.linphone.org"
  case "$OWNER_SIP" in *@*) ;; *) OWNER_SIP="$OWNER_SIP@sip.linphone.org" ;; esac
  [ "$OWNER_SIP" != "$SIP_USER@sip.linphone.org" ] || die "Both names are the same. Claude needs an account of its own."

  say "2 of 3: Claude"
  echo "On any computer with Claude Code, run:  claude setup-token   and copy the long text it shows (it starts with sk-ant-)."
  ask CLAUDE_CODE_OAUTH_TOKEN "That token (you won't see it)" '^sk-ant-[^[:space:]]{40,}$' "It starts with sk-ant- and is long" "" hidden

  say "3 of 3: You"
  ask OWNER_NAME "What should Claude call you? (may stay empty)" '^.{0,40}$' "Shorter, please"
  ask PHONE_LANGUAGE "Language, en or de" '^(en|de)$' "en or de" en
  ask PC_MAC "MAC address of a PC to switch on by phone (may stay empty)" '^$|^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$' "Looks like 00:11:22:AA:BB:CC, or leave it empty"
  ask HA_URL "Home Assistant address (may stay empty)" '^$|^https?://[^[:space:]]+$' "For example http://homeassistant.local:8123"
  HA_TOKEN=""
  if [ -n "$HA_URL" ]; then
    HA_URL="${HA_URL%/}"; case "$HA_URL" in */api/mcp*) ;; *) HA_URL="$HA_URL/api/mcp/assist" ;; esac
    ask HA_TOKEN "Home Assistant long-lived access token (you won't see it)" '^[^[:space:]]{20,}$' "Home Assistant: your profile, Security, Long-lived access tokens" "" hidden
  fi
  API_TOKEN="$(sed -n "s/^API_TOKEN='\(.*\)'$/\1/p" .env 2>/dev/null || true)"   # keep the old key, other devices know it
  [ ${#API_TOKEN} -ge 20 ] || API_TOKEN="$(od -An -N32 -tx1 /dev/urandom | tr -d ' \n')"
  dev="$(ip route show default 2>/dev/null | awk '{print $5; exit}')"
  PC_BROADCAST="$(ip -o -4 addr show dev "${dev:-none}" 2>/dev/null | awk '{for (i=1; i<NF; i++) if ($i == "brd") {print $(i+1); exit}}')"
  TZ="$(cat /etc/timezone 2>/dev/null || readlink /etc/localtime 2>/dev/null | sed 's#.*/zoneinfo/##')"
  TZ="${TZ:-UTC}"; PC_BROADCAST="${PC_BROADCAST:-255.255.255.255}"
  (umask 077; rm -f .env; for k in SIP_USER SIP_PASSWORD OWNER_SIP OWNER_NAME CLAUDE_CODE_OAUTH_TOKEN API_TOKEN PHONE_LANGUAGE TZ PC_MAC PC_BROADCAST HA_URL HA_TOKEN; do
    printf "%s='%s'\n" "$k" "${!k}"; done > .env)
fi

say "Building and starting. The first time this downloads about 2 GB."
docker compose up -d --build

printf 'Waiting for the phone to come online'
for _ in $(seq 100); do
  if curl -fsS http://127.0.0.1:8095/healthz >/dev/null 2>&1; then ok=1; break; fi
  printf .; sleep 3
done
echo
[ "${ok:-}" ] || die "It isn't online yet. Look at:  docker compose logs --tail 50
Most often the Linphone name or password of Claude's account is wrong: run ./setup.sh again and answer n."

ip="$(hostname -I 2>/dev/null | awk '{print $1}')"; ip="${ip:-YOUR-SERVER}"
key="$(sed -n "s/^API_TOKEN='\(.*\)'$/\1/p" .env)"
user="$(sed -n "s/^SIP_USER='\(.*\)'$/\1/p" .env)"
say "Claude Phone is online."
cat <<X
Call it: open Linphone on your phone and call  $user

So that Claude Code can call YOU, run this once on your computer (the key in it is private):

claude mcp add --scope user --transport http claude-phone http://$ip:8095/mcp --header "Authorization: Bearer $key"
X
