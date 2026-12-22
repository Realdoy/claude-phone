# The small camera add-on for linphone-daemon
FROM debian:trixie-slim AS snap
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev
COPY app/snap.c /
RUN gcc -shared -fPIC -Os -s -Wall -o /snap.so /snap.c

FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends linphone-cli pulseaudio pulseaudio-utils ca-certificates python3-venv nodejs npm curl bzip2 tini \
 && npm install -g @anthropic-ai/claude-code && apt-get clean && rm -rf /var/lib/apt/lists/* /root/.npm
RUN python3 -m venv /opt/v && /opt/v/bin/pip install --no-cache-dir sherpa-onnx piper-tts==1.9.2 webrtcvad-wheels==2.0.14.post1 numpy \
 && mkdir /opt/voices && cd /opt/voices && /opt/v/bin/python -m piper.download_voices de_DE-thorsten-medium en_US-lessac-medium
RUN mkdir /opt/parakeet && curl -fsSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2 \
  | tar xj -C /opt/parakeet --strip-components=1 && rm -rf /opt/parakeet/test_wavs
COPY --from=snap /snap.so /opt/snap.so
COPY app/phone.py app/pc.py app/start.sh /app/
RUN useradd -m phone && mkdir -m 700 /home/phone/data && chown phone:phone /home/phone/data
USER phone
ENV PYTHON=/opt/v/bin/python RUN_DIR=/tmp/phone DATA_DIR=/home/phone/data PYTHONWARNINGS=ignore PYTHONDONTWRITEBYTECODE=1
HEALTHCHECK --start-period=120s CMD ["curl", "-fsS", "http://127.0.0.1:8095/healthz"]
ENTRYPOINT ["tini", "-g", "--", "sh", "/app/start.sh"]
