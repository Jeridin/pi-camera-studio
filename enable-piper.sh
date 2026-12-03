#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
sudo apt update
sudo apt install -y python3-venv alsa-utils
python3 -m venv .piper-venv
.piper-venv/bin/python -m pip install --upgrade pip
.piper-venv/bin/python -m pip install 'piper-tts==1.8.0'
mkdir -p voices
.piper-venv/bin/python -m piper.download_voices --data-dir voices en_US-lessac-medium
printf '\nPiper installed. Start the dashboard normally:\n  python3 app.py\n'
