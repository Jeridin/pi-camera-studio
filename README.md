# Pi Camera Studio

### Jeridin Neeley · Networking, camera setup, and website contribution

A Raspberry Pi 5 dashboard that lets a project team reach a USB camera remotely,
watch a live feed, capture snapshots, and request a waste-sorting suggestion from
a local vision model.

**My main contribution was setting up Tailscale, configuring the USB camera, and
building the website that made the system usable.** This repository puts that
work first. It also includes the model connection and speaker features so a
reviewer can understand how the complete team project fits together.

## My part of the project

| Area | What I worked on | What it enabled | Where to look |
| --- | --- | --- | --- |
| Remote access | Set up Tailscale between the Raspberry Pi and viewing devices | SSH access and a way for authorized tailnet devices to reach the dashboard | [Tailscale setup](docs/networking.md) |
| Camera setup | Identified the USB webcam, checked its supported V4L2 modes, and configured MJPEG capture | A shared video source targeting 1920 × 1080 at 30 FPS | [Camera setup](docs/camera.md), [app.py](app.py) |
| Website | Built the Flask dashboard with HTML, CSS, and JavaScript | Live video, fullscreen, pause/resume, snapshots, status information, and a mobile layout | [Website walkthrough](docs/website.md), [templates](templates/index.html), [JavaScript](static/app.js) |
| Integration | Connected dashboard controls to camera snapshots, the local model server, and the speaker queue | An Analyze frame button, paired image/results, and typed or spoken feedback | [Architecture](docs/architecture.md), [trash_detection.py](trash_detection.py), [speech.py](speech.py) |

The model setup was a teammate-led part of the project. **The pretrained model
was created by Liquid AI; I am not claiming to have trained it.**
See [contributions and credits](docs/contributions.md) for the boundaries of my work.

## What the dashboard does

- Shares one camera capture process with up to **six stream connections**.
- Targets **1080p at 30 FPS** in MJPEG mode. This is a configuration target, not
  a measured six-viewer performance result.
- Offers a data-saver delivery mode capped at approximately 10 FPS.
- Supports fullscreen, pause/resume, automatic reconnect attempts, and snapshots.
- Shows capture FPS, viewer count, server uptime, and Pi CPU temperature when available.
- Captures a frame for **TRASH / RECYCLE / UNSURE** analysis and displays the image
  alongside the result. One inference job is shared across viewers.
- Sends text from a browser to the Pi's USB speaker. Piper is an optional local
  neural voice; eSpeak is the fallback.

The gallery holds the latest 12 snapshots in the current browser tab. Download
images to keep them. The application does not record a continuous video archive.

## How the pieces connect

```mermaid
flowchart TD
    Viewer["Browser on an authorized device"] --> Tailnet["Tailscale connection"]
    Tailnet --> Web["Flask dashboard · port 8080"]
    Camera["USB webcam"] --> Capture["FFmpeg · MJPEG capture"]
    Capture --> Web
    Web --> Snapshot["Captured snapshot"]
    Snapshot --> Model["llama.cpp · local port 8081"]
    Model --> Result["Object, label, and reason"]
    Result --> Web
    Web --> Speech["Queued TTS"]
    Speech --> Speaker["Pi USB speaker"]
```

Tailscale provides the remote network path. Flask serves the interface and
application endpoints. The model server performs image analysis separately.
The browser displays the controls and results; the Pi does the processing.

## Run it on a Raspberry Pi

Use a 64-bit Raspberry Pi OS installation and a USB camera that supports
MJPEG at 1920 × 1080, 30 FPS. In a Pi terminal:

```bash
git clone https://github.com/Jeridin/pi-camera-studio.git
cd pi-camera-studio
bash install.sh
python3 app.py
```

For local checking, open `http://127.0.0.1:8080` on the Pi. For remote viewing,
use the Pi's Tailscale address with port 8080 from an authorized device.
[Networking instructions](docs/networking.md) explain how to find that address.

For waste analysis, stop the dashboard while preparing the model, then use two
Pi terminals:

```bash
# First terminal: one-time preparation, then start the AI server.
cd ~/pi-camera-studio
bash setup-trash-ai.sh
bash start-trash-ai.sh
```

```bash
# Second terminal: start the camera dashboard.
cd ~/pi-camera-studio
python3 app.py
```

Leave both processes running. These commands run in the foreground and do not
install automatic startup services. [Full installation and voice setup](docs/installation.md)
cover model downloads, audio devices, changing voices, and alternate paths.

## Project status and limits

This is a student integration project, not a validated waste-sorting product.
The vision model analyzes requested snapshots; it does not draw tracking boxes
or classify all 30 video frames every second. Sorting suggestions can be wrong
and depend on local acceptance rules.

An optional `SWAP_TRASH_LABELS=1` launch setting was added as a reversible
workaround after inverted labels were reported. It is **off by default**, preserves
UNSURE, and retains the original answer in the API result. It changes output
labels, not model weights or recognition quality. It is documented as a known
limitation rather than evidence of improved accuracy.

The dashboard has no application login and listens on the Pi's network
interfaces. Tailscale access must be controlled in the tailnet; the app itself
does not enforce a tailnet-only bind. Anyone who can reach the app can view
frames, request analysis, and submit speech. This repository contains source
code and documentation, not a published live camera feed.

## Verification

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

Tests use simulated frames and model/audio boundaries. They check viewer
admission and release, malformed frame handling, image/result pairing, model
response validation, and label-mapping behavior. They do not measure the Pi's
real frame rate, Tailscale throughput, model accuracy, or speaker volume.
See [testing and evidence](docs/testing.md) and the [troubleshooting record](docs/troubleshooting.md).

## Related experience

My earlier [IndividualPR — Emotion Music](https://github.com/Jeridin/IndividualPR)
project connects webcam classification to an Arduino buzzer. It follows a similar
input → processing → output pattern, using Teachable Machine, Python, and serial
messages instead of the local model/web-server setup used here.

The [related projects page](docs/related-projects.md) also explains the connection
to my Raspberry Pi school-assistant work. Those projects are background context;
their code and credentials are not part of this repository.

## Technology and attribution

| Component | Technology | Role |
| --- | --- | --- |
| Device | Raspberry Pi 5 | Hosts capture, the dashboard, and local services |
| Remote network | Tailscale | Connects authorized devices to the Pi |
| Capture | FFmpeg / Linux V4L2 | Reads compressed webcam frames |
| Backend | Python / Flask | Serves the page, streams, snapshots, and job endpoints |
| Frontend | HTML / CSS / JavaScript | Player, controls, status, and results |
| Team model | LiquidAI LFM2.5-VL-450M, Q4_K_M GGUF | Snapshot understanding |
| Model runtime | llama.cpp | Local inference API |
| Speech | Piper or eSpeak NG; ALSA aplay | Synthesizes and plays typed text |

Development included AI-assisted code generation and troubleshooting. Hardware
setup and on-device observations are distinguished from automated tests.
Third-party software and downloaded models retain their own licenses; see
[credits](docs/contributions.md#third-party-components). Model weights, voices,
tailnet configuration, credentials, and private device addresses are not committed.
