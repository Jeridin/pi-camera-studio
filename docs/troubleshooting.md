# Troubleshooting record

These issues came up during the setup conversation. The descriptions preserve
the problems and fixes without publishing device addresses or private logs.

## Windows upload command executed inside Pi SSH

**Symptom:** `scp` reported that it could not resolve hostname `c` when given a
Windows `C:\...` path.

**Cause:** the command was running in a Linux SSH shell, not on the Windows
computer holding the ZIP.

**Fix:** upload from a separate Windows PowerShell terminal, then run Linux
installation/start commands on the Pi. The Git repository now also supports
cloning directly on the Pi.

## Video supported, but the new webpage showed no camera

**Symptom:** the stream returned HTTP 503. Capture logs included a corrupted
V4L2 buffer warning and `Invalid MJPEG frame length`.

**Fix in source:** the reader was changed to skip empty/malformed packets and
check JPEG boundaries instead of restarting capture on every invalid packet.
Malformed-packet cases are covered by automated tests. If corruption continues,
inspect the USB connection/device and do not assume a parser change repaired it.

## High resolution at a very low frame rate

The camera's format listing showed 1080p/30 under MJPEG, while uncompressed
YUYV was limited to 3 FPS at that resolution. Capture explicitly selects MJPEG.
Check the device's supported modes before changing the requested resolution.

## Speaker existed, but default playback failed

**Symptom:** `aplay` reported audio-open error 524. Initial device lists showed
HDMI outputs; a later list also showed the USB audio device.

**Fix in setup:** select the named USB card with `plughw:CARD=...,DEV=0` instead
of relying on the default output or a changing numeric card index. The public
source has the project device's generic USB card identifier as its default and
supports overriding it through `AUDIO_DEVICE`.

## Trash and recycling labels appeared reversed

A reversible `SWAP_TRASH_LABELS=1` setting was added after inverted outputs were
reported. It swaps TRASH and RECYCLE only and records the original label/reason.
It is not a training fix or a measured improvement in classification accuracy.
Normal startup leaves it disabled. Test known examples before enabling it.

## After a restart

The programs are not installed as boot services. Start the model server in one
Pi terminal and the dashboard in a second. Keep both running. If a custom voice
was selected using `PIPER_MODEL`, use the same setting again when launching.
