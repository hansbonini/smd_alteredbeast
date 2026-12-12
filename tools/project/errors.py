"""Errors of the project tools."""

from tools.common import ToolError


class ProjectError(ToolError):
    """A project file, a ROM identity or a source tree is not acceptable."""


class FactError(ProjectError):
    """A declared fact does not hold for the bytes."""


class MapError(ProjectError):
    """A ROM map is not a valid partition of the image."""
