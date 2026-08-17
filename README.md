# XNERV

**Generative synthesis app built with Python and SuperCollider.**

XNERV is an audiovisual experience that generates a unique three-voice synthesizer based on your perceptual profile. Through a two-stage onboarding process — image description and binary questions — the app maps your responses to frequency ranges and timbres, building a generative soundscape that is different for every user.

---

## How it works

**Stage 1 — Image description**
The user describes three images in their own words. The number of words determines the timbre assigned to each of the three synthesis voices: Noise, Sine, Square, or Saw.

**Stage 2 — Binary questions**
Six binary questions map to frequency bands across the audible spectrum (20Hz–20kHz). Each answer assigns a random value within a specific range, defining the minimum and maximum frequencies for each voice.

The result is a three-voice generative synthesizer unique to each session.

---

## Tech stack

- **Python** — onboarding logic, user profile processing, app architecture
- **SuperCollider** — real-time audio synthesis engine
- **OSC (Open Sound Control)** — communication bridge between Python and SuperCollider (port 57120)
- **pygame** — visual interface and main screen rendering

---

## Architecture

```
xnerv/
├── onboarding.py        # Stages 1 and 2
├── main_screen.py       # Main interface
├── database.py          # User profile storage
├── audio_bridge.py      # OSC → SuperCollider connection
├── background_engine.py # Visual background layer
├── text_engine.py       # Text rendering
├── sphere_engine.py     # Sphere visual element
├── ui.py                # UI components
└── fade.py              # Transition effects
```

---

## Status

Active development. Core onboarding and synthesis engine complete.

---

## About

XNERV is part of the SIMBOLIC.EXE project universe.
Developed by **Nicolás De Lorenzini** — [GitHub](https://github.com/nicodelorenzini)

*In missione sumus.*
