"""Strict YAML reading and deterministic YAML writing (PyYAML).

Reading (`load`) uses a narrow schema so that hand-written values mean what
they look like:

* integers are decimal without leading zeros (``524288``) or hexadecimal
  with ``0x`` (``0x000200``); ``000200``, ``0X10`` and ``0o7`` stay strings;
* booleans are ``true``/``false`` only (``yes``, ``no``, ``on`` and ``off``
  are strings); null is ``null``, ``~`` or nothing; floats need a dot;
* there are no timestamps, and a key repeated in one mapping is an error.

Writing (`dump`) is stable for the same data: keys keep their order, a
`Hex` integer is written as ``0x`` and at least six digits (``0x000200``), a
string that looks like a number (``000200``, ``9409``, ``1E5``) is always
quoted, a list of scalars and a small mapping of scalars and scalar lists (a
record) are written on one line, everything else as blocks.
"""

from __future__ import annotations

import re

import yaml

_Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
_Dumper = getattr(yaml, "CSafeDumper", yaml.SafeDumper)

RECORD_KEYS = 12
_NUMERIC = re.compile(r"[-+0-9A-Fa-f_.:xXoO]+")


class YamlError(ValueError):
    pass


class Hex(int):
    """An integer written in hex (an address): ``0x000200``."""


class StrictLoader(_Loader):
    pass


StrictLoader.yaml_implicit_resolvers = {}
for _tag, _pattern, _first in (
        ("tag:yaml.org,2002:bool", r"^(?:true|false)$", "tf"),
        ("tag:yaml.org,2002:int", r"^(?:[-+]?(?:0|[1-9][0-9]*)|0x[0-9A-Fa-f]+)$",
         "-+0123456789"),
        ("tag:yaml.org,2002:float", r"^[-+]?(?:[0-9]+\.[0-9]*|\.[0-9]+)(?:[eE][-+]?[0-9]+)?$",
         "-+0123456789."),
        ("tag:yaml.org,2002:null", r"^(?:~|null|)$", ["~", "n", ""]),
        ("tag:yaml.org,2002:merge", r"^<<$", "<")):
    StrictLoader.add_implicit_resolver(_tag, re.compile(_pattern), list(_first))


def _construct_mapping(loader, node, deep=False):
    loader.flatten_mapping(node)
    seen = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in seen:
            mark = key_node.start_mark
            raise YamlError(f"line {mark.line + 1}: key {key!r} repeated in one mapping")
        seen.add(key)
    return loader.construct_mapping(node, deep=deep)


StrictLoader.add_constructor("tag:yaml.org,2002:map", _construct_mapping)


class StableDumper(_Dumper):
    pass


def _scalar(value) -> bool:
    return value is None or isinstance(value, (str, int, float, bool))


def _represent_hex(dumper, value: Hex):
    return dumper.represent_scalar("tag:yaml.org,2002:int", f"0x{int(value):06X}")


def _represent_str(dumper, value: str):
    numeric = _NUMERIC.fullmatch(value) and any(c.isdigit() for c in value)
    style = "'" if numeric else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


def _flat(value) -> bool:
    return _scalar(value) or (isinstance(value, (list, tuple)) and all(map(_scalar, value)))


def _represent_dict(dumper, value: dict):
    flow = not value or (len(value) <= RECORD_KEYS and all(map(_flat, value.values())))
    return dumper.represent_mapping("tag:yaml.org,2002:map", list(value.items()), flow_style=flow)


class _Block(dict):
    """A mapping always written as a block (the document's top level)."""


def _represent_block(dumper, value: dict):
    return dumper.represent_mapping("tag:yaml.org,2002:map", list(value.items()), flow_style=False)


def _represent_list(dumper, value):
    flow = all(map(_scalar, value))
    return dumper.represent_sequence("tag:yaml.org,2002:seq", list(value), flow_style=flow)


StableDumper.add_representer(Hex, _represent_hex)
StableDumper.add_representer(str, _represent_str)
StableDumper.add_representer(dict, _represent_dict)
StableDumper.add_representer(_Block, _represent_block)
StableDumper.add_representer(list, _represent_list)
StableDumper.add_representer(tuple, _represent_list)


def load(text: str, where: str = "YAML"):
    """Parse text with the strict schema."""
    try:
        return yaml.load(text, Loader=StrictLoader)
    except YamlError as exc:
        raise YamlError(f"{where}: {exc}") from None
    except yaml.YAMLError as exc:
        raise YamlError(f"{where}: {exc}") from None


def dump(data) -> str:
    """Stable YAML text (LF line endings, no width limit, no document markers);
    a top-level mapping is always written as a block."""
    if type(data) is dict:
        data = _Block(data)
    return yaml.dump(data, Dumper=StableDumper, sort_keys=False, allow_unicode=True,
                     width=1 << 16, indent=2)
