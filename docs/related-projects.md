# Related work

This section adds context to Jeridin's work without combining unrelated
repositories or claiming additional features are part of Pi Camera Studio.

## IndividualPR — Emotion Music

Public source: https://github.com/Jeridin/IndividualPR

The existing README describes a webcam and a Google Teachable Machine model
classifying happy/sad expressions. Python sends `happy`, `sad`, or `off` over a
serial connection, and an Arduino plays a matching melody on a buzzer. Neutral
or background input keeps the buzzer silent.

The connection to this project is the **input → processing → output** workflow:

| Emotion Music | Pi Camera Studio |
| --- | --- |
| Webcam image | USB camera feed and snapshots |
| Teachable Machine expression model | Teammate-led Liquid AI snapshot model |
| Python serial commands | Flask application requests |
| Arduino buzzer | Website result and optional Pi speaker |

The Arduino sketch, trained expression model, and datasets remain in their
original repository. This project does not use or claim to include them.

## Raspberry Pi school-assistant work

Jeridin also worked on a separate Canvas coursework assistant using a Raspberry
Pi, Python, SQLite, and scheduled services/timers. The reported goals included
tracking deadlines and providing daily reminders or weekly overviews.

The relevant connection is experience hosting small Python services on a Pi,
using SSH, and organizing useful information for an end user. Canvas tokens,
course content, notification configuration, and implementation files are not
included here. No public repository link is asserted for that separate work.
