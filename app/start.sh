#!/bin/sh
# Virtual sound card: "heard" = the user's voice, "say" = Claude's voice.
set -eu
export XDG_RUNTIME_DIR="${RUN_DIR:-/tmp/phone}" HOME="${HOME:-/tmp}"
mkdir -p "$XDG_RUNTIME_DIR"; chmod 700 "$XDG_RUNTIME_DIR"
export PULSE_SERVER="unix:$XDG_RUNTIME_DIR/pulse.sock"
pulseaudio -n --daemonize=no --exit-idle-time=-1 --use-pid-file=no --disable-shm=yes --log-level=error \
  -L "module-native-protocol-unix socket=$XDG_RUNTIME_DIR/pulse.sock auth-anonymous=1" \
  -L "module-null-sink sink_name=heard rate=48000 sink_properties=device.description=heard" -L "module-null-sink sink_name=say rate=48000 sink_properties=device.description=say" \
  -L "module-remap-source master=say.monitor source_name=mic source_properties=device.description=mic" &
for _ in $(seq 50); do pactl info >/dev/null 2>&1 && break; sleep 0.1; done
exec "${PYTHON:-python3}" "$(dirname "$0")/phone.py"
