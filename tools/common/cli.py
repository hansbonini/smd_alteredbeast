"""Small helpers shared by the command line front ends."""

import json


def parse_int(text):
    """argparse type for integers written in any Python base (0x.., 0b..)."""
    return int(text, 0)


def print_json(value):
    """Print `value` as stable, indented JSON and return exit status 0."""
    print(json.dumps(value, indent=2, sort_keys=True, default=str))
    return 0
