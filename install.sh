#!/usr/bin/env bash
set -euo pipefail
sudo apt update
sudo apt install -y python3-flask ffmpeg espeak-ng alsa-utils
printf '\nReady. Stop your old stream with Ctrl+C, then run:\n  cd ~/pi-camera-studio\n  python3 app.py\n\n'
