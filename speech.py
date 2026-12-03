"""Bounded, sequential TTS playback through the Pi's USB audio output."""
import os
import queue
import subprocess
import threading
import time
import uuid
from flask import Blueprint, jsonify, request
from neural_voice import synthesize

speech = Blueprint('speech', __name__)
AUDIO_DEVICE = os.environ.get('AUDIO_DEVICE', 'plughw:CARD=U0x19080x1331,DEV=0')
jobs = {}
lock = threading.Lock()
pending = queue.Queue(maxsize=6)
slots = threading.BoundedSemaphore(6)
worker = None


def update(job, state, message):
    with lock:
        jobs[job] = dict(state=state, message=message, updated=time.monotonic())


def play_messages():
    while True:
        job, text = pending.get()
        try:
            update(job, 'synthesizing', 'Preparing speech on the Pi…')
            wav = synthesize(text)
            update(job, 'speaking', 'Playing through the Pi speaker…')
            subprocess.run(['aplay', '-q', '-D', AUDIO_DEVICE], input=wav,
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                           timeout=60, check=True)
            update(job, 'done', 'Playback finished.')
        except FileNotFoundError:
            update(job, 'error', 'Install espeak-ng and alsa-utils on the Pi, then try again.')
        except subprocess.TimeoutExpired:
            update(job, 'error', 'Voice generation or playback timed out. Check the Pi terminal.')
        except subprocess.CalledProcessError as exc:
            print('Speech playback:', exc.stderr.decode('utf-8', errors='replace')[:1000], flush=True)
            update(job, 'error', 'Could not play audio. Check the USB speaker and the Pi terminal.')
        except Exception as exc:
            print(f'Speech playback: {exc}', flush=True)
            update(job, 'error', 'Speech failed. Check the Pi terminal.')
        finally:
            slots.release()
            pending.task_done()


@speech.post('/speak')
def speak():
    global worker
    origin = request.headers.get('Origin')
    if origin and origin != request.host_url.rstrip('/'):
        return jsonify(error='Use the Speak box on this camera page.'), 403
    if not request.is_json:
        return jsonify(error='Send a JSON message.'), 415
    data = request.get_json(silent=True)
    text = data.get('text') if isinstance(data, dict) else None
    if not isinstance(text, str) or not text.strip() or len(text) > 300:
        return jsonify(error='Enter between 1 and 300 characters.'), 400
    text = text.strip()
    if '\x00' in text:
        return jsonify(error='Message contains an invalid character.'), 400
    if not slots.acquire(blocking=False):
        return jsonify(error='The speaker queue is full. Try again shortly.'), 429
    job = uuid.uuid4().hex
    with lock:
        # Keep recent results, never the spoken message text.
        for key in list(jobs):
            if jobs[key]['state'] in ('done', 'error') and (
                time.monotonic() - jobs[key]['updated'] > 600 or len(jobs) >= 64
            ):
                del jobs[key]
        jobs[job] = dict(state='queued', message='Queued for the Pi speaker…', updated=time.monotonic())
        if worker is None or not worker.is_alive():
            worker = threading.Thread(target=play_messages, daemon=True)
            worker.start()
    pending.put_nowait((job, text))
    return jsonify(job=job, state='queued'), 202


@speech.get('/speech-status/<job>')
def speech_status(job):
    with lock:
        result = jobs.get(job)
        if result is None:
            return jsonify(error='Speech status expired. Check the speaker before sending again.'), 404
        return jsonify(state=result['state'], message=result['message'])
