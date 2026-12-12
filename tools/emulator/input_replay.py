"""Input recording and replay for the emulator harness.

The harness reads input as {frame: {(port, device, index, button): value}},
the libretro `input_state` arguments. Tuples are not JSON keys, so a replay
file stores press and release events instead:

    {"format": "segacode-inputs/1",
     "events": [{"frame": 30, "port": 0, "button": "START", "pressed": true},
                {"frame": 32, "port": 0, "button": "START", "pressed": false}]}

A button stays held from its press frame until its release frame (exclusive).
Buttons are RetroPad names or numeric ids; the device is the RetroPad joypad.
The core decides how RetroPad buttons map to the Mega Drive pad.
"""

from __future__ import annotations

import json
from pathlib import Path

FORMAT = "segacode-inputs/1"
DEVICE_JOYPAD = 1
BUTTONS = {"B": 0, "Y": 1, "SELECT": 2, "START": 3, "UP": 4, "DOWN": 5,
           "LEFT": 6, "RIGHT": 7, "A": 8, "X": 9, "L": 10, "R": 11}
_NAMES = {value: name for name, value in BUTTONS.items()}


def button_id(button):
    if isinstance(button, int):
        if not 0 <= button <= 15:
            raise ValueError(f"button id {button} out of range")
        return button
    key = str(button).upper()
    if key not in BUTTONS:
        raise ValueError(f"unknown button {button!r}; known: {', '.join(BUTTONS)}")
    return BUTTONS[key]


class InputRecorder:
    def __init__(self):
        self._events = []

    def press(self, frame, button, port=0):
        self._add(frame, button, port, True)

    def release(self, frame, button, port=0):
        self._add(frame, button, port, False)

    def tap(self, frame, button, port=0, length=1):
        self.press(frame, button, port)
        self.release(frame + length, button, port)

    def record(self, frame, inputs):
        """Record the full held state at `frame` from a harness input dict;
        only changes against the previous recorded state become events."""
        held = {(p, b) for (p, d, _i, b), v in inputs.items() if v and d == DEVICE_JOYPAD}
        before = self._held_at(frame)
        for port, button in sorted(held - before):
            self._add(frame, button, port, True)
        for port, button in sorted(before - held):
            self._add(frame, button, port, False)

    def _add(self, frame, button, port, pressed):
        if frame < 0:
            raise ValueError("frame must be non-negative")
        self._events.append({"frame": int(frame), "port": int(port),
                             "button": _NAMES.get(button_id(button), button_id(button)),
                             "pressed": bool(pressed)})

    def _held_at(self, frame):
        held = set()
        for event in sorted(self._events, key=lambda e: e["frame"]):
            if event["frame"] > frame:
                break
            key = (event["port"], button_id(event["button"]))
            (held.add if event["pressed"] else held.discard)(key)
        return held

    @property
    def events(self):
        return sorted(self._events, key=lambda e: (e["frame"], e["port"], str(e["button"])))

    def save(self, path):
        Path(path).write_text(json.dumps({"format": FORMAT, "events": self.events},
                                         indent=2, sort_keys=True) + "\n", encoding="utf-8")

    @staticmethod
    def load(path):
        """Events from a replay file (also accepts a bare event list)."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if isinstance(data, dict):
            if data.get("format") != FORMAT:
                raise ValueError(f"not a {FORMAT} file")
            data = data["events"]
        return data

    @staticmethod
    def region(path):
        """The console region a replay file asks for (None: the core's default)."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return data.get("region") if isinstance(data, dict) else None

    @staticmethod
    def to_inputs(events, frames=None):
        """Expand press/release events into the harness input dict."""
        ordered = sorted(events, key=lambda e: e["frame"])
        last = max((e["frame"] for e in ordered), default=0)
        total = frames if frames is not None else last + 1
        held = set()
        out = {}
        index = 0
        for frame in range(total):
            while index < len(ordered) and ordered[index]["frame"] == frame:
                event = ordered[index]
                key = (int(event.get("port", 0)), button_id(event["button"]))
                (held.add if event.get("pressed", True) else held.discard)(key)
                index += 1
            if held:
                out[frame] = {(port, DEVICE_JOYPAD, 0, button): 1 for port, button in held}
        return out
