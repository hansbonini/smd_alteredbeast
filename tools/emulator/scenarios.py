"""Declarative input scenarios that expand into `segacode-inputs/1` replay files.

A scenario says what to press and when, without code. It expands to the press
and release events that `InputRecorder.to_inputs` replays::

    {"name": "play", "frames": 6000, "note": "start a game and fight",
     "inputs": [
       {"at": 400, "tap": "START"},
       {"at": 760, "tap": "RIGHT", "every": 60, "times": 4},
       {"at": 800, "repeat": 6, "every": 180,
        "inputs": [{"at": 0, "tap": ["RIGHT", "LEFT", "DOWN"], "every": 30}]},
       {"at": 1200, "until": 6000, "random": "fight", "seed": 1, "port": 0}]}

Input items (frames are relative to the enclosing group; ports default to the
group's):

``tap``
    A button, or a list pressed one after the other ``every`` frames apart;
    ``times`` repeats the list. Each press lasts ``hold`` frames.
``repeat``
    ``inputs`` laid down ``repeat`` times, ``every`` frames apart.
``random``
    A pattern (by name from ``patterns``, or inline) stepped from ``at`` to
    ``until`` with a seeded generator, so the same scenario always gives the
    same events. A pattern is ``{"step": N, "rules": [...]}``; on every step
    each rule draws in order:

    ``{"roll": N, "choose": [{"below": K, ...tap...}, ...]}``
        draws r = next % N and taps the first option with r < ``below``
        (none if no option matches);
    ``{"chance": N, "inputs": [...]}``
        lays the inputs down when next % N == 0.

    In a pattern, ``one_of`` instead of ``tap`` draws next % len to pick one
    button, and ``hold`` may be ``[base, span]`` for base + next % span.
    Draws happen in the order written: button, then hold.

The generator is the ANSI C LCG (``state = state * 1103515245 + 12345`` modulo
2**31, output ``state >> 8``) seeded with ``seed``.

Buttons are RetroPad names unless the scenario names a ``pad``:
``megadrive`` maps the 3-button pad as Genesis Plus GX does (A, B, C to the
RetroPad Y, B, A; START and the directions unchanged).

``region`` sets the console region the run uses (``auto``, ``ntsc-u``,
``pal`` or ``ntsc-j``; default ``auto``, the core's own choice); a region
other than ``auto`` is written to the input file.

Settings shared by every scenario (``pad``, ``hold``, ``patterns``,
``region``) may be given once in the ``defaults`` argument of `expand` and
`render`.
"""

from __future__ import annotations

import json

from .input_replay import BUTTONS, FORMAT
from .libretro import REGIONS

PADS = {
    "retropad": {name: name for name in BUTTONS},
    "megadrive": {"A": "Y", "B": "B", "C": "A", "START": "START",
                  "UP": "UP", "DOWN": "DOWN", "LEFT": "LEFT", "RIGHT": "RIGHT"},
}
SCENARIO_KEYS = {"name", "frames", "note", "pad", "hold", "patterns", "inputs", "region"}
DEFAULT_KEYS = {"pad", "hold", "patterns", "region"}
TAP_KEYS = {"at", "tap", "every", "times", "hold", "port"}
REPEAT_KEYS = {"at", "repeat", "every", "inputs", "port"}
RANDOM_KEYS = {"at", "until", "random", "seed", "port"}
CHOICE_KEYS = {"below", "tap", "one_of", "hold"}
RULE_KEYS = {"roll", "choose", "chance", "inputs"}


class ScenarioError(ValueError):
    pass


def lcg(seed: int):
    """The ANSI C linear congruential generator, upper 23 bits of the state."""
    state = int(seed)
    while True:
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        yield state >> 8


def _keys(item: dict, allowed: set, where: str) -> None:
    if not isinstance(item, dict):
        raise ScenarioError(f"{where}: expected an object, got {item!r}")
    unknown = set(item) - allowed
    if unknown:
        raise ScenarioError(f"{where}: unknown keys {', '.join(sorted(unknown))}")


def _int(value, where: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ScenarioError(f"{where}: expected an integer >= {minimum}, got {value!r}")
    return value


class _Expander:
    def __init__(self, scenario: dict, defaults: dict | None):
        defaults = dict(defaults or {})
        _keys(defaults, DEFAULT_KEYS, "defaults")
        _keys(scenario, SCENARIO_KEYS, f"scenario {scenario.get('name', '?')!r}")
        self.where = f"scenario {scenario.get('name', '?')!r}"
        pad = scenario.get("pad", defaults.get("pad", "retropad"))
        if pad not in PADS:
            raise ScenarioError(f"{self.where}: unknown pad {pad!r}; known: {', '.join(PADS)}")
        self.pad = PADS[pad]
        self.hold = _int(scenario.get("hold", defaults.get("hold", 1)), f"{self.where}: hold", 1)
        self.patterns = {**defaults.get("patterns", {}), **scenario.get("patterns", {})}
        self.events: list[dict] = []

    def button(self, name) -> str:
        if name not in self.pad:
            raise ScenarioError(f"{self.where}: unknown button {name!r}; "
                                f"known: {', '.join(self.pad)}")
        return self.pad[name]

    def press(self, frame: int, button, port: int, hold: int) -> None:
        name = self.button(button)
        self.events.append({"frame": frame, "port": port, "button": name, "pressed": True})
        self.events.append({"frame": frame + hold, "port": port, "button": name, "pressed": False})

    def items(self, items, base: int, port: int, rng=None) -> None:
        if not isinstance(items, list):
            raise ScenarioError(f"{self.where}: inputs must be a list")
        for item in items:
            self.item(item, base, port, rng)

    def item(self, item: dict, base: int, port: int, rng) -> None:
        if not isinstance(item, dict):
            raise ScenarioError(f"{self.where}: expected an input object, got {item!r}")
        at = base + _int(item.get("at", 0), f"{self.where}: at")
        port = _int(item.get("port", port), f"{self.where}: port")
        if "tap" in item:
            _keys(item, TAP_KEYS, f"{self.where}: tap")
            buttons = item["tap"] if isinstance(item["tap"], list) else [item["tap"]]
            every = _int(item.get("every", 0), f"{self.where}: every")
            times = _int(item.get("times", 1), f"{self.where}: times", 1)
            if every == 0 and len(buttons) * times > 1:
                raise ScenarioError(f"{self.where}: tapping {len(buttons) * times} buttons "
                                    f"needs every > 0")
            for index, button in enumerate(buttons * times):
                self.press(at + index * every, button, port, self.hold_of(item, rng))
        elif "repeat" in item:
            _keys(item, REPEAT_KEYS, f"{self.where}: repeat")
            every = _int(item.get("every", 0), f"{self.where}: every", 1)
            for index in range(_int(item["repeat"], f"{self.where}: repeat", 1)):
                self.items(item.get("inputs", []), at + index * every, port, rng)
        elif "random" in item:
            _keys(item, RANDOM_KEYS, f"{self.where}: random")
            if rng is not None:
                raise ScenarioError(f"{self.where}: random patterns cannot nest")
            self.random(item, at, port)
        else:
            raise ScenarioError(f"{self.where}: an input needs tap, repeat or random: {item!r}")

    def hold_of(self, item: dict, rng) -> int:
        hold = item.get("hold", self.hold)
        if isinstance(hold, list):
            if rng is None or len(hold) != 2:
                raise ScenarioError(f"{self.where}: a [base, span] hold needs a random pattern")
            return _int(hold[0], f"{self.where}: hold", 1) + next(rng) % _int(hold[1], f"{self.where}: hold", 1)
        return _int(hold, f"{self.where}: hold", 1)

    def random(self, item: dict, start: int, port: int) -> None:
        pattern = item["random"]
        if isinstance(pattern, str):
            if pattern not in self.patterns:
                raise ScenarioError(f"{self.where}: unknown pattern {pattern!r}")
            pattern = self.patterns[pattern]
        _keys(pattern, {"step", "rules"}, f"{self.where}: pattern")
        step = _int(pattern.get("step", 0), f"{self.where}: step", 1)
        until = _int(item.get("until", 0), f"{self.where}: until")
        rng = lcg(_int(item.get("seed", 0), f"{self.where}: seed"))
        frame = start
        while frame < until:
            for rule in pattern.get("rules", []):
                self.rule(rule, frame, port, rng)
            frame += step

    def rule(self, rule: dict, frame: int, port: int, rng) -> None:
        _keys(rule, RULE_KEYS, f"{self.where}: rule")
        if "roll" in rule:
            roll = next(rng) % _int(rule["roll"], f"{self.where}: roll", 1)
            for choice in rule.get("choose", []):
                _keys(choice, CHOICE_KEYS, f"{self.where}: choice")
                if roll < _int(choice.get("below", 0), f"{self.where}: below"):
                    if "one_of" in choice:
                        options = choice["one_of"]
                        button = options[next(rng) % len(options)]
                    else:
                        button = choice["tap"]
                    self.press(frame, button, port, self.hold_of(choice, rng))
                    break
        elif "chance" in rule:
            if next(rng) % _int(rule["chance"], f"{self.where}: chance", 1) == 0:
                self.items(rule.get("inputs", []), frame, port, rng)
        else:
            raise ScenarioError(f"{self.where}: a rule needs roll or chance: {rule!r}")


def expand(scenario: dict, defaults: dict | None = None) -> list[dict]:
    """The scenario's press and release events, sorted by frame, port, button
    and press before release."""
    expander = _Expander(scenario, defaults)
    expander.items(scenario.get("inputs", []), 0, 0)
    return sorted(expander.events,
                  key=lambda e: (e["frame"], e["port"], e["button"], not e["pressed"]))


def region(scenario: dict, defaults: dict | None = None) -> str | None:
    """The scenario's console region, or None for the core's own choice."""
    value = scenario.get("region", (defaults or {}).get("region", "auto"))
    if value not in REGIONS:
        raise ScenarioError(f"scenario {scenario.get('name', '?')!r}: unknown region "
                            f"{value!r}; known: {', '.join(REGIONS)}")
    return None if value == "auto" else value


def render(scenario: dict, defaults: dict | None = None) -> str:
    """The scenario as a `segacode-inputs/1` file (LF line endings)."""
    if "frames" not in scenario:
        raise ScenarioError(f"scenario {scenario.get('name', '?')!r}: missing frames")
    data = {"format": FORMAT, "frames": _int(scenario["frames"], "frames", 1)}
    if "note" in scenario:
        data["note"] = scenario["note"]
    console = region(scenario, defaults)
    if console:
        data["region"] = console
    data["events"] = expand(scenario, defaults)
    return json.dumps(data, indent=1) + "\n"
