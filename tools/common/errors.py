"""Exception roots shared by every tool family.

Each family keeps its own hierarchy under `ToolError`, so a caller can catch
one family or all of them. `FormatError` is raised by the shared hardware
format helpers in this package when bytes or values are not representable.
"""


class ToolError(Exception):
    """Base class for every failure raised by the tools."""


class FormatError(ToolError, ValueError):
    """A byte sequence or value does not fit the documented format."""
