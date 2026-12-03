# USB camera setup

The project uses a USB webcam identified as an onn 4K webcam, connected to a
Raspberry Pi 5. The implemented stream target is 1920 × 1080 at 30 FPS.
The advertised lens field of view is 75 degrees; the app adds no zoom or crop.
The vendor's definition of that angle and sensor cropping in different modes
were not independently measured.

## Check the device

```bash
sudo apt install -y v4l-utils
lsusb
v4l2-ctl --list-devices
v4l2-ctl --device=/dev/video0 --list-formats-ext
```

The supplied device output listed 1080p at 30 and 60 FPS under **MJPG**.
Its uncompressed YUYV mode listed only 3 FPS at 1080p. Selecting MJPEG was
therefore necessary for the project's requested 1080p/30 capture mode.

If `/dev/video0` is not the image capture node, choose the supported node:

```bash
CAMERA_DEVICE=/dev/video2 python3 app.py
```

Use the actual device returned by `v4l2-ctl`, not the example blindly.

## Capture path

`app.py` starts one FFmpeg process with V4L2 input, MJPEG format, 1920 × 1080,
and a requested 30 FPS. FFmpeg copies the compressed packets to a multipart
stream. Python reads length-delimited JPEG packets and keeps the latest frame
for all viewers. It does not open a separate camera for every browser.

The parser skips zero-length or malformed packets and checks JPEG start/end
markers before forwarding a frame. This prevents one invalid packet length
from forcing a complete camera restart, but does not repair a damaged USB link.

Reference: [FFmpeg device documentation](https://ffmpeg.org/ffmpeg-devices.html).

## Browser delivery

- Full mode forwards available frames, targeting the camera's 30 FPS input.
- Data saver forwards at most about 10 FPS, with the same image resolution.
- Up to six stream connections are admitted; a seventh receives HTTP 429.
- Pause disconnects that viewer. Each tab uses a slot.
- Slow clients get the latest available frame rather than an application-level
  backlog. Operating-system and browser buffers can still add delay.

Measured capture FPS is shown on the page. It is not a measurement of a remote
viewer's received FPS, latency, or throughput.
