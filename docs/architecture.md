# Runtime architecture and API

Two programs run in separate foreground terminals on the Raspberry Pi:

1. `python3 app.py`: Flask dashboard, one camera capture process, snapshot jobs,
   and speaker queue. Default network port: 8080.
2. `bash start-trash-ai.sh`: llama.cpp model server with the Liquid AI model and
   its vision projector. It binds to local port 8081 with one inference slot.

## Camera to browser

FFmpeg captures MJPEG packets from the webcam. A background Python thread reads
the packets, rejects unusable frames, and replaces a shared latest-frame buffer.
Every admitted viewer reads that same source. A condition variable wakes waiting
stream generators when a new frame is published.

## Camera to model

An analysis request takes one current camera frame. A separate background worker
resizes it with FFmpeg to fit within 640 × 640 while preserving aspect ratio,
then sends a base64 JPEG to the model's `/v1/chat/completions` endpoint. For a
16:9 image this is normally 640 × 360. Live video keeps its configured resolution.

The request includes sorting instructions, a constrained JSON response schema,
and a maximum of 180 generated tokens. The result must contain a short object
name, one allowed label, and a reason. Invalid or incomplete results become
errors instead of fabricated classifications. One analysis at a time is shared
across all viewers. Inference can still compete for CPU and reduce stream speed.

The included source supports TRASH, RECYCLE, and UNSURE. The later experimental
item-specific rules and E-WASTE category were reverted and are not this version.

## Text to speaker

The speech endpoint validates input, limits text to 300 characters, and admits
up to six queued/playing jobs. One worker synthesizes and plays them in order.
With Piper installed, the helper creates a temporary WAV and deletes it after
reading. Without Piper, it uses eSpeak. ALSA `aplay` sends audio to the configured
USB device. No browser microphone stream is involved.

## Endpoint map

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | Render dashboard |
| GET | `/stream?mode=full` | Full MJPEG delivery mode |
| GET | `/stream?mode=saver` | Reduced delivery frame rate |
| GET | `/status` | Camera availability, capture FPS, viewers, temperature, uptime |
| GET | `/snapshot` | Current JPEG |
| POST | `/trash/analyze` | Start one snapshot job or return the running job |
| GET | `/trash/status` | Shared analysis state and result |
| GET | `/trash/frame/<job>` | The captured frame for the current job |
| POST | `/speak` | Queue a text message |
| GET | `/speech-status/<job>` | Speech job state |

All responses use `Cache-Control: no-store`. The frontend retry logic does not
provide a latency guarantee. The supplied app is a single-process threaded
Flask development server for a bounded local/student demo. Multiple independent
server workers would each have their own camera/viewer state and are not a
supported way to scale this version.
