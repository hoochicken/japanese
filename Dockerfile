# Text-to-speech toolbox: edge-tts (Microsoft neural voices) + ffmpeg
FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends ffmpeg \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir "edge-tts>=6.1"

COPY tts/make_audio.py /opt/tts/make_audio.py

# runs as the host user (see docker-compose.yml) – give it a writable HOME
ENV HOME=/tmp PYTHONUNBUFFERED=1
WORKDIR /work
ENTRYPOINT ["python", "/opt/tts/make_audio.py"]
