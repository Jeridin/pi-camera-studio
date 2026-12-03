# Testing and evidence

## Automated checks

Run from the repository root:

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 -m compileall -q app.py speech.py neural_voice.py trash_detection.py
```

The tests do not open a USB camera, start a model server, synthesize speech, or
claim a hardware pass. They simulate frames and model responses to check how the
application handles access, errors, concurrency, and validated results.

The GitHub Actions workflow runs Python checks and JavaScript syntax checks on
repository changes. A workflow file is included; its live run status should be
checked on GitHub rather than inferred from local test results.

## On-device demonstration

1. Check that the Pi and viewer are connected to the intended tailnet.
2. Start the camera dashboard and open it from the authorized viewer.
3. Show a recognizable live movement and the reported capture FPS.
4. Capture a snapshot and download it.
5. Pause and resume the feed. Try more than six separate stream connections
   only when intentionally testing the admission limit.
6. Start the model server and analyze one clear item. Show the paired captured
   image, result, and processing time.
7. Type a short message into Speak and verify that it comes from the Pi speaker.
8. Check several known items before making any accuracy claims.

## Evidence boundaries

The setup conversation included device-format output, error reports, and a
dashboard screenshot. No unredacted session log, private device address, physical
hardware photo, or new demonstration recording is published in this repository.
The current repository contains source, setup procedures, and automated checks.
It does not claim an independently measured six-viewer 1080p/30 result, a latency
benchmark, a model accuracy score, or a completed accessibility audit.

For a class submission, add a consented hardware photo and a short demo video
showing the Pi, camera, and dashboard. Remove tailnet/device identifiers and
personal content before publishing. Real media should be recorded on the actual
setup rather than generated to look like a successful test.
