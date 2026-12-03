#!/usr/bin/env bash
set -euo pipefail
trash_ai_root="${TRASH_AI_ROOT:-$HOME/trash-ai}"
trash_llama_root="${LLAMA_CPP_ROOT:-$HOME/llama.cpp}"
if [[ "$(uname -m)" != aarch64 ]]; then
  printf 'This setup targets a Raspberry Pi running a 64-bit ARM OS.\n' >&2
  exit 1
fi
if [[ ! -x "$trash_llama_root/build/bin/llama-server" ]]; then
  sudo apt update
  sudo apt install -y git cmake build-essential libcurl4-openssl-dev
  if [[ ! -d "$trash_llama_root" ]]; then
    git clone https://github.com/ggml-org/llama.cpp.git "$trash_llama_root"
  fi
  cmake -S "$trash_llama_root" -B "$trash_llama_root/build" -DCMAKE_BUILD_TYPE=Release
  cmake --build "$trash_llama_root/build" --config Release --target llama-server -j 2
fi
mkdir -p "$trash_ai_root/models"
python3 - "$trash_ai_root/models" <<'PY'
from pathlib import Path
import sys
import urllib.request
root = Path(sys.argv[1])
for name in ('LFM2.5-VL-450M-Q4_K_M.gguf', 'mmproj-LFM2.5-VL-450m-Q8_0.gguf'):
    target = root / name
    if target.is_file() and target.stat().st_size:
        print(f'Reusing {target}', flush=True)
        continue
    print(f'Downloading {name} from LiquidAI on Hugging Face…', flush=True)
    partial = target.with_name(name + '.part')
    urllib.request.urlretrieve('https://huggingface.co/LiquidAI/LFM2.5-VL-450M-GGUF/resolve/main/' + name, partial)
    partial.replace(target)
print('Ready. Run bash start-trash-ai.sh in a separate Pi terminal.')
PY
