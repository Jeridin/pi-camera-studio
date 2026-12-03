# Website walkthrough

Jeridin's website work gives the team a single interface for the camera and
connected services. It uses Flask with plain HTML, CSS, and JavaScript; no
frontend build step is required.

| File | Responsibility |
| --- | --- |
| `templates/index.html` | Page structure and labels |
| `static/style.css` | Charcoal/lime visual style, player, panels, and responsive layouts |
| `static/app.js` | Stream connection, player controls, snapshot gallery, clock, and telemetry |
| `static/trash.js` | Start analysis, poll its state, and show the paired result/image |
| `static/speech.js` | Submit text and report speech playback status |
| `app.py` | Flask routes, camera capture, shared frames, and viewer limit |

## User flow

Opening `/` loads the page and opens a multipart MJPEG image connection.
The browser polls `/status` about every two seconds for camera state and Pi
telemetry. The clock uses the viewing device's local time.

Fullscreen uses the browser's fullscreen capability when available. Pausing
disconnects the feed; resuming requests a new slot. The browser retries failed
connections with increasing delay, which reduces rapid repeated requests.

Capture frame downloads a JPEG from `/snapshot` into a tab-local gallery. Up
to 12 images are retained as object URLs. The user can download individual
images; refreshing or closing the page clears that gallery.

Analyze frame requests a background job. The page polls `/trash/status` about
every two seconds and displays the captured image with the answer and timestamp.
The picture in this panel is the analyzed snapshot, not a constantly changing
live view. Another viewer shares the existing job rather than launching another.

Typing text and pressing Enter submits a JSON request to `/speak`. Speech is
generated on the Pi and played through its physical speaker. Playback status is
polled separately. The Read result aloud button sends an analysis result through
the same speech form.

## Layout and accessibility

The main player and task panels sit beside a compact setup/health column on
larger screens. Narrow screens stack the content. Short landscape screens
prioritize the player and controls. The page includes labeled controls, a skip
link, visible keyboard focus, live status text, and a reduced-motion rule.
This is not a claim of a completed WCAG audit or universal browser compatibility.

## Scope

The current UI has no rewind, saved clip timeline, live chat, microphone audio
broadcast, or native video PiP. The MJPEG feed is a sequence of images. A video
transport such as WebRTC would be a separate improvement for synchronized audio
and richer video controls.
