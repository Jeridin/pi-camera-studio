# Contribution record

## Jeridin Neeley's focus

Jeridin identified his primary work as **Tailscale setup, camera setup, and the
website**. This record emphasizes those responsibilities without assigning him
the teammate's model work.

| Responsibility | Contribution | Result | Evidence available here |
| --- | --- | --- | --- |
| Networking | Set up Tailscale for the Pi and viewing devices | Remote SSH and dashboard access through the tailnet | Reproduction guide in networking.md; no private tailnet export |
| Camera | Identified webcam formats and selected MJPEG | A shared capture source targeting 1080p/30 | Capture code and a documented format-check procedure |
| Website | Assembled a usable dashboard and controls | Browser access to the feed, snapshots, status, analysis, and speech | HTML, CSS, JavaScript, and Flask routes |
| Troubleshooting | Worked through camera-frame errors, terminal context, and audio output selection | A documented set of fixes and reproduction steps | troubleshooting.md and code handling |

## Team context

- **Model teammate / model team:** selected and set up the Liquid AI model and
  llama.cpp in the shared workflow. Names were not supplied, so none are invented.
- **Jeridin's networking, camera, and website work:** provides access to the Pi,
  captures video, and gives the group a browser interface.
- **Shared integration:** sends snapshots to the model and displays results. Model
  and speaker adapter code is included so the complete application can run; file
  inclusion does not imply sole authorship of every component.
- **AI assistance:** ChatGPT assisted with generated code, documentation, and
  troubleshooting. Do not treat this initial repository commit as a reconstructed
  history of who wrote each original line or when work happened.

The repository is a current source snapshot and contribution explanation. It
does not fabricate old commits, tests on physical hardware, model training runs,
accuracy scores, photos, or a completed demo recording.

## What was accomplished

The work connected physical input to a remote interface: a USB camera supplies
frames, a Raspberry Pi hosts the application, Tailscale provides a route for
authorized remote devices, and the website exposes the system's functions.
The model bridge adds on-demand image analysis. The speech bridge adds a local
output that a website viewer can trigger.

The exact behavior and limitations of those components are described in the
architecture, testing, and installation documents.

## Third-party components

| Component | Upstream |
| --- | --- |
| Tailscale | https://tailscale.com/ |
| FFmpeg | https://ffmpeg.org/ |
| Flask | https://flask.palletsprojects.com/ |
| llama.cpp | https://github.com/ggml-org/llama.cpp |
| Liquid AI model | https://huggingface.co/LiquidAI/LFM2.5-VL-450M-GGUF |
| Piper | https://github.com/OHF-Voice/piper1-gpl |
| Piper voices | https://huggingface.co/rhasspy/piper-voices |
| eSpeak NG | https://github.com/espeak-ng/espeak-ng |

These dependencies are installed or downloaded separately. Their software and
model/data licenses remain applicable. This repository does not relicense the
external projects or claim ownership of the model weights.
