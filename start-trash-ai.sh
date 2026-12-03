#!/usr/bin/env bash
set -euo pipefail
trash_ai_root="${TRASH_AI_ROOT:-$HOME/trash-ai}"
trash_llama_root="${LLAMA_CPP_ROOT:-$HOME/llama.cpp}"
trash_model="$trash_ai_root/models/LFM2.5-VL-450M-Q4_K_M.gguf"
trash_projector="$trash_ai_root/models/mmproj-LFM2.5-VL-450m-Q8_0.gguf"
if [[ ! -x "$trash_llama_root/build/bin/llama-server" || ! -s "$trash_model" || ! -s "$trash_projector" ]]; then
  printf 'AI files are missing. Run bash setup-trash-ai.sh first.\n' >&2
  exit 1
fi
exec "$trash_llama_root/build/bin/llama-server" \
  -m "$trash_model" --mmproj "$trash_projector" \
  -c 4096 -t 2 --parallel 1 --alias trash-vision \
  --host 127.0.0.1 --port 8081
