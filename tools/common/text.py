"""Text files written the way they were found.

A source tree edited on several machines mixes line endings. Rewriting a file
with the platform default turns every line into a change, and a byte diff
then shows noise instead of the edit. These helpers keep the line ending a
file already has and compare text with line endings normalised.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path


def line_ending(data: bytes) -> str | None:
    """The line ending of the first line break, or None when there is none."""
    index = data.find(b"\n")
    if index < 0:
        return None
    return "\r\n" if index > 0 and data[index - 1:index] == b"\r" else "\n"


def normalize(text: str) -> str:
    return text.replace("\r\n", "\n")


def read_text(path) -> str:
    """UTF-8 text with line endings normalised to LF."""
    return normalize(Path(path).read_bytes().decode("utf-8"))


def write_text(path, text: str, *, default: str = os.linesep) -> bool:
    """Write text (LF line breaks) keeping the file's existing line ending.

    A new file gets ``default``. Returns False, and leaves the file alone,
    when its content (line endings aside) is already the same.
    """
    path = Path(path)
    text = normalize(text)
    ending = default
    if path.is_file():
        old = path.read_bytes()
        if normalize(old.decode("utf-8", errors="replace")) == text:
            return False
        ending = line_ending(old) or default
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.replace("\n", ending).encode("utf-8"))
    return True


def text_hash(text: str) -> str:
    """SHA-1 of the text with line endings normalised."""
    return hashlib.sha1(normalize(text).encode("utf-8")).hexdigest()
