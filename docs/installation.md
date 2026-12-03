# Field / Pi Camera Studio

A local camera dashboard for your Raspberry Pi 5 and onn 4K USB webcam.
Target: 1920 × 1080 at 30 FPS, the camera's advertised 75° lens FOV, and
up to six simultaneous stream connections. The exact image angle depends on
the camera's own sensor crop. This app adds no crop, zoom, or thermal effect.

## Install

1. Copy `pi-camera-studio.zip` from your computer to your Pi. In Windows PowerShell
   from the folder containing the ZIP, use your current Pi IP:

   ```powershell
   scp .\pi-camera-studio.zip YOUR_PI_USER@YOUR_PI_IP:~/
   ```

2. In your existing Pi SSH terminal:

   ```bash
   unzip -o ~/pi-camera-studio.zip -d ~/
   cd ~/pi-camera-studio
   bash install.sh
   ```

3. Stop the old stream in its terminal with Ctrl+C. Start this version:

   ```bash
   cd ~/pi-camera-studio
   python3 app.py
   ```

4. Open `http://YOUR_PI_IP:8080`. Everyone uses that address. Leave the terminal
   open; Ctrl+C stops the application. This version does not install a service
   or change startup settings. Existing anonymous paste-in scripts remain in
   your shell history; this package replaces none of them.

If `unzip` is missing: `sudo apt install -y unzip`.

## Included

- A responsive charcoal and lime dashboard, with a large player and compact telemetry.
- Local waste-sorting snapshot analysis through LiquidAI LFM2.5-VL-450M and
  llama.cpp. Analyze frame shows the object, TRASH/RECYCLE/UNSURE, one short reason,
  the exact captured snapshot, capture time and processing time. Read result aloud
  uses the existing speaker queue. This is a general vision-language model prompted
  for sorting; it is not a custom-trained waste detector or a bounding-box tracker.
- A message box under the player: type up to 300 characters, press Enter or click
  Speak, and play local TTS through the Pi's USB speaker. Six messages maximum can
  be queued/playing across all visitors; they play sequentially. The page reports
  queued, playing, finished or error. No message text history is stored.
- Full view: 1080p, up to 30 FPS. Data saver: the same resolution, at most 10 FPS.
  These are delivery modes, not separate camera resolutions.
- One capture process, shared compressed JPEGs, a latest-frame buffer and six active
  stream connections maximum. Extra tabs retry with increasing delay. A user with
  multiple tabs uses multiple slots.
- Pause/resume. Pausing disconnects the feed and releases a slot; an old frozen image
  is not presented as live. Resuming can wait if all slots have since filled.
- Fullscreen when the browser supports it, portrait and landscape layouts, keyboard
  focus styles, labels and reduced-motion support.
- JPEG snapshots; the latest 12 are held only in the current tab. Download them to
  retain them. Closing or refreshing the tab clears the gallery. Snapshots capture
  the latest camera image, even when your own feed is paused.
- Server-measured capture FPS, actual Pi CPU temperature when available, server uptime,
  viewer count and browser-local clock. Capture FPS is not a measurement of each
  viewer's received FPS. Temperature is CPU temperature, never scene temperature.
- Camera reconnect attempts every three seconds; browser reconnect with backoff.

## Performance and architecture

FFmpeg opens `/dev/video0` as MJPEG at 1920 × 1080 and 30 FPS, and copies compressed
video packets to multipart MJPEG. Python forwards those JPEGs without decoding or
recompressing them. Stream responses use `Cache-Control: no-store`; a camera stream
must never be served as stale cached content. Only the latest frame is held, rather
than queuing frames for a slow viewer. Network/browser buffers can still add delay.

The camera-supported mode was confirmed by the supplied `v4l2-ctl` output. Actual
capture FPS, visual quality, network usage and six-user performance must be checked
on the Pi. JPEG size varies with scene and camera compression; outbound bandwidth
grows with each viewer. Data saver skips frames and reduces per-viewer traffic.
It does not lower the camera's capture rate or JPEG quality.

The single-process threaded Flask server is for this bounded local Pi setup.
Do not use a multi-worker launcher: each worker would have its own viewer counter
and camera state. For a large audience, use a dedicated media server and WebRTC/SFU
or an HLS distribution path rather than adding more Flask workers.

This app has no login and binds to the Pi's network interfaces. Use it within your
trusted LAN/Tailscale access. It does not publish or expose the feed to the internet.
Keep port 8080 free and stop the old camera app before starting this one.
Anyone who can access this dashboard can submit speech to the Pi speaker.

## Speaker setup

### Optional neural voice: Piper

Run `bash enable-piper.sh` on the Pi once. It installs Piper 1.8.0 into its own
Python environment and downloads the roughly 63 MB Lessac medium voice from
Hugging Face. Software dependencies require additional space and a network
connection for installation. After that, synthesis is local and has no API fees.
Start the dashboard as usual with `python3 app.py`. The text box automatically
uses Piper if both its environment and model/config are present. Without them,
it uses the original eSpeak voice. `TTS_ENGINE=espeak python3 app.py` forces the
old voice. `PIPER_MODEL=/path/to/another.onnx python3 app.py` selects another
downloaded Piper voice with its matching `.onnx.json` file.

Piper is GPL-3.0-or-later; pretrained voices have their own model/data licenses.
Review each model card when selecting or redistributing another voice.
This integration loads the model for each message and synthesizes a complete
short WAV before playback, so there can be a delay before speaking. It does not
promise real-time synthesis while the Pi is streaming. A future persistent
voice worker can reduce model loading overhead. Temporary WAV files are deleted
after synthesis. The model and virtual environment are not bundled in the ZIP.

References: https://github.com/OHF-Voice/piper1-gpl and
https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium

`install.sh` installs `espeak-ng` and `alsa-utils`; no paid TTS service is used.
The default output is the USB audio device found in your `aplay -l` output:
`plughw:CARD=U0x19080x1331,DEV=0`. The named card ID is used because the numeric
card index can change after a reboot or USB reconnect.

Test it on the Pi:

```bash
espeak-ng --stdout "The Raspberry Pi speaker is ready." | aplay -D plughw:CARD=U0x19080x1331,DEV=0
```

If you switch audio devices, select its ALSA name when launching:

```bash
AUDIO_DEVICE='plughw:CARD=YOUR_CARD_ID,DEV=0' python3 app.py
```

This sends speech to the Pi's physical speaker, not the viewing computer's audio.
It does not enable microphone listening, audio broadcast, recording or an intercom.
Keep the Pi speaker connected. A successful playback status means the audio program
finished; it cannot verify audibility, volume or that the speaker is powered on.

## Camera problems

Check the terminal first. If the device is busy, stop the old script or any other
program using it. If the camera is on another device, run:

```bash
v4l2-ctl --list-devices
CAMERA_DEVICE=/dev/video2 python3 app.py
```

Use only a device that supports the requested MJPEG 1080p/30 mode. If port 8080
is already occupied by a service you want to retain, use `PORT=8081 python3 app.py`
and open the matching port. The app never kills unrelated processes.

## Ideas and what they need

| Area | Useful next addition | What it needs |
| --- | --- | --- |
| Object localization | Boxes and item counts | A separate tested object detector; snapshot classification does not provide locations or reliable confidence scores. |
| Dataset collection | Name and export snapshots by trash category | Persistent storage, category UI and a dataset manifest. |
| Player quality | Real 720p/480p alternatives | One shared encoder per requested profile; benchmark Pi CPU use. |
| Audio and PiP | Hear the mic and float a native video player | Move the stream to a video pipeline, preferably WebRTC. MJPEG is images, with no audio track. |
| Low latency | Measured delay and adaptive bitrate | WebRTC plus real sender/receiver statistics; do not label a toggle "low latency" without changing transport behavior. |
| Clips and rewind | Save a recent moment, review a timeline | A bounded disk ring buffer, segment retention settings and recording controls. No fake timeline or recording indicator. |
| Context | Room/environment readings | A real sensor. CPU temperature does not describe the room. Local weather needs a location/provider and is optional for an indoor camera. |
| Community | Shared reactions and moderated chat | Server-side persistence, rate limits, display names and clear rules. Separate it from the six video connections. |
| Retention | Highlights and event alerts | Saved real events, explicit notification opt-in and deduplication. Detection alerts are more useful here than generic scheduled alerts. |
| Access | Passcode or named accounts | Session authentication and access checks on the stream, status and snapshots, plus HTTPS before public access. |
| Traffic spikes | More than six viewers | A media relay/SFU; retain the six-user cap for this version. Cache static CSS/JS with versioned filenames at scale, never live images or user data. |

The best next step is a labeled evaluation set to measure sorting accuracy,
then dataset export and an optional object detector if boxes are needed. Avoid
placeholder confidence scores, fake weather, simulated viewer counts and empty clip timelines.

## Validation

The package was checked with synthetic FFmpeg camera input and HTTP tests for
JPEG parsing, endpoints, six-viewer admission, slot release and mode validation.
The frontend was checked for JavaScript syntax and desktop/mobile layout.
Physical USB capture and actual network performance require your Pi.
Speech input validation, queue admission, sequential playback commands, status and
failure recovery were tested with mocked audio processes. Actual sound output
must be checked on your Pi.
The Piper command selection, WAV handling and eSpeak fallback were tested with
mocked synthesis. ARM64 package installation and the real voice must be tested
on the Pi.

## Trash AI: use the process from the shared setup

The shared conversation used `~/llama.cpp` and these exact files:

- `~/trash-ai/models/LFM2.5-VL-450M-Q4_K_M.gguf`
- `~/trash-ai/models/mmproj-LFM2.5-VL-450m-Q8_0.gguf`

This integration reuses those files. After installing this dashboard update:

```bash
cd ~/pi-camera-studio
bash setup-trash-ai.sh
bash start-trash-ai.sh
```

The setup script reuses an existing llama-server binary and nonempty model files.
If missing, it builds the server with two parallel compiler jobs and downloads
models from LiquidAI on Hugging Face. It does not update an existing llama.cpp
checkout automatically. Compilation and downloads can take time. If an older
checkout cannot build or load the model, inspect its error before changing it.
The model weights are not bundled in the ZIP.

Leave that AI server terminal open. In a second SSH terminal start the dashboard:

```bash
cd ~/pi-camera-studio
python3 app.py
```

If you were launching with `PIPER_MODEL=...`, use that same launch command to retain
that voice choice. Stop any old interactive llama-cli model first to avoid keeping
two copies loaded. The AI server binds only to `127.0.0.1:8081`; the dashboard
remains on port 8080. A port conflict is reported rather than killing another app.
For nondefault locations, set `LLAMA_CPP_ROOT` and `TRASH_AI_ROOT` in BOTH setup and
server commands. The dashboard's server URL can be set with `TRASH_AI_URL` when
launching it. Defaults require no extra configuration.

Place one item prominently in the camera view and click Analyze frame. One
background job is shared across all viewers; another request while running returns
the existing job rather than starting another copy. Each request uses a fresh,
independent image prompt. The original snapshot is paired with the result so it
cannot be confused with later video frames. It is held in memory until replaced
by the next analysis or the app stops; images are not sent to a cloud model.
All dashboard visitors can initiate an analysis and see its result and snapshot.
There is no automatic scanning or continuous scene recording in this version.

For inference only, FFmpeg downsizes one JPEG to fit 640 × 640 while preserving
aspect ratio. It does not crop or resize the live stream. The app posts base64 image
content to `/v1/chat/completions` with a JSON schema and validates the returned
label and required strings before displaying them. Invalid results and server
errors are displayed as errors rather than fabricated classifications. Inference
is limited to 180 output tokens and a 240-second HTTP timeout. The model runs with
two CPU threads and one server slot. It can still compete with capture and TTS for
CPU; continuous 30 FPS under inference load is not guaranteed.

The categories are suggestions, not a measurement or verified local disposal
instruction. No foreground item, ambiguity, electronics, batteries or special
handling should produce UNSURE. This is a prompting goal, not an accuracy
promise. The shared conversation showed recognition of a laptop but not reliable
structured label adherence; a completed aluminum-can test was not demonstrated.
Test a labeled set of clean cans, bottles, tissues, electronics, empty scenes and
ambiguous objects before trusting the suggestions. The software cannot infer
hidden contamination or local recycling acceptance from an image alone.

Validation covered real FFmpeg JPEG resizing, image payload/schema construction,
strict invalid-output rejection, single shared job admission, snapshot/result
pairing and offline camera/model errors. Model responses were mocked; real
classification accuracy and latency require the actual model on the Pi.

References:
- https://huggingface.co/LiquidAI/LFM2.5-VL-450M-GGUF
- https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md


## Optional reverse-label correction

If known tests confirm TRASH and RECYCLE are consistently inverted, launch the
dashboard with `SWAP_TRASH_LABELS=1 python3 app.py`. UNSURE is unchanged. This is
a reversible output mapping, not retraining or evidence of improved accuracy.
The original label/reason remain in the API result as raw_classification and
raw_reason; the visible reason identifies the correction rather than presenting
an explanation for the opposite label. Start normally to disable the mapping.
Test several known examples of both categories before retaining this workaround.
