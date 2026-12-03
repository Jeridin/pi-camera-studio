"""Single-camera, six-viewer MJPEG dashboard. Run with system Python on the Pi."""
import atexit
import os
from pathlib import Path
import subprocess
import threading
import time
from flask import Flask, Response, jsonify, render_template, request
from speech import speech
from trash_detection import create_trash_blueprint

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 8192
app.register_blueprint(speech)
MAX_VIEWERS = 6
DEVICE = os.environ.get('CAMERA_DEVICE', '/dev/video0')
WIDTH, HEIGHT, FPS = 1920, 1080, 30


def multipart_frames(pipe):
    """Read JPEG packets, skipping empty/malformed packets without restarting capture."""
    while True:
        line = pipe.readline()
        if not line:
            return
        if not line.startswith(b'--'):
            continue
        headers = {}
        while True:
            line = pipe.readline()
            if not line:
                return
            if line in (b'\r\n', b'\n'):
                break
            name, _, value = line.partition(b':')
            headers[name.strip().lower()] = value.strip()
        try:
            length = int(headers.get(b'content-length', b'0'))
        except ValueError:
            continue
        if not 0 < length < 32 * 1024 * 1024:
            continue
        frame = pipe.read(length)
        if len(frame) != length:
            return
        end = frame.rfind(b'\xff\xd9')
        if frame.startswith(b'\xff\xd8') and end >= 2:
            yield frame[:end + 2]


class Camera:
    def __init__(self):
        self.condition = threading.Condition()
        self.stop = threading.Event()
        self.frame = None
        self.sequence = 0
        self.updated = 0
        self.fps = 0
        self.viewers = 0
        self.process = None
        self.started = time.monotonic()
        self.message = 'Connecting to camera'

    def capture(self):
        while not self.stop.is_set():
            try:
                self.process = subprocess.Popen([
                    'ffmpeg', '-hide_banner', '-loglevel', 'warning',
                    '-f', 'v4l2', '-input_format', 'mjpeg',
                    '-video_size', f'{WIDTH}x{HEIGHT}', '-framerate', str(FPS),
                    '-i', DEVICE, '-an', '-c:v', 'copy',
                    '-f', 'mpjpeg', 'pipe:1'
                ], stdout=subprocess.PIPE)
                count, start = 0, time.monotonic()
                for frame in multipart_frames(self.process.stdout):
                    if self.stop.is_set():
                        break
                    now = time.monotonic()
                    count += 1
                    with self.condition:
                        self.frame = frame
                        self.sequence += 1
                        self.updated = now
                        self.message = 'Camera connected'
                        if now - start >= 1:
                            self.fps = round(count / (now - start), 1)
                            start, count = now, 0
                        self.condition.notify_all()
            except (OSError, ValueError) as exc:
                print(f'Camera: {exc}', flush=True)
            finally:
                process = self.process
                if process:
                    if process.poll() is None:
                        process.terminate()
                    try:
                        process.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
                    if process.stdout:
                        process.stdout.close()
                with self.condition:
                    self.message = 'Camera unavailable. Check USB connection or terminal logs.'
                    self.condition.notify_all()
            self.stop.wait(3)

    def close(self):
        self.stop.set()
        with self.condition:
            self.condition.notify_all()
        process = self.process
        if process and process.poll() is None:
            process.terminate()


camera = Camera()
atexit.register(camera.close)


@app.after_request
def no_cache(response):
    response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response


@app.get('/')
def home():
    return render_template('index.html')


@app.get('/status')
def status():
    try:
        temperature = round(float(Path('/sys/class/thermal/thermal_zone0/temp').read_text()) / 1000, 1)
    except (OSError, ValueError):
        temperature = None
    with camera.condition:
        online = time.monotonic() - camera.updated < 3
        return jsonify(online=online, viewers=camera.viewers, limit=MAX_VIEWERS,
                       fps=camera.fps if online else 0, width=WIDTH, height=HEIGHT,
                       target_fps=FPS, temperature=temperature,
                       uptime=int(time.monotonic() - camera.started),
                       message=camera.message)


@app.get('/snapshot')
def snapshot():
    with camera.condition:
        if camera.frame is None or time.monotonic() - camera.updated > 3:
            return 'Camera unavailable', 503
        return Response(camera.frame, mimetype='image/jpeg')


@app.get('/stream')
def stream():
    mode = request.args.get('mode', 'full')
    if mode not in ('full', 'saver'):
        return 'Unknown stream mode', 400
    with camera.condition:
        if time.monotonic() - camera.updated > 3:
            return 'Camera unavailable. Retrying automatically.', 503
        if camera.viewers >= MAX_VIEWERS:
            return 'All six viewing spots are occupied.', 429
        camera.viewers += 1

    def frames():
        previous, last_sent = 0, 0
        while not camera.stop.is_set():
            with camera.condition:
                ready = camera.condition.wait_for(
                    lambda: camera.sequence != previous or camera.stop.is_set(), timeout=5)
                if not ready or camera.stop.is_set():
                    return
                previous = camera.sequence
                frame = camera.frame
            now = time.monotonic()
            if mode == 'saver' and now - last_sent < .1:
                continue
            last_sent = now
            yield b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + frame + b'\r\n'

    released = False

    def release():
        nonlocal released
        with camera.condition:
            if not released:
                camera.viewers -= 1
                released = True

    response = Response(frames(), mimetype='multipart/x-mixed-replace; boundary=frame')
    response.call_on_close(release)
    return response


def get_analysis_frame():
    with camera.condition:
        if camera.frame is None or time.monotonic() - camera.updated > 3:
            return None
        return camera.frame


app.register_blueprint(create_trash_blueprint(get_analysis_frame))


if __name__ == '__main__':
    threading.Thread(target=camera.capture, daemon=True).start()
    try:
        app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '8080')),
                threaded=True, debug=False)
    finally:
        camera.close()
