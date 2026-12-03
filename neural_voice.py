"""Use local Piper when installed, otherwise retain the original eSpeak voice."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
PYTHON = ROOT / '.piper-venv/bin/python'
MODEL = Path(os.environ.get('PIPER_MODEL', str(ROOT / 'voices/en_US-lessac-medium.onnx')))


def synthesize(text):
    if os.environ.get('TTS_ENGINE', 'auto') != 'espeak' and PYTHON.exists() and MODEL.is_file() and Path(str(MODEL) + '.json').is_file():
        with tempfile.TemporaryDirectory(prefix='pi-speech-') as directory:
            output = Path(directory) / 'speech.wav'
            subprocess.run(
                [str(PYTHON), '-m', 'piper', '-m', str(MODEL), '-f', str(output), '--', text],
                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                timeout=60, check=True
            )
            return output.read_bytes()
    return subprocess.run(
        ['espeak-ng', '--stdin', '--stdout', '-s', '165'],
        input=text.encode('utf-8'), stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, timeout=20, check=True
    ).stdout
