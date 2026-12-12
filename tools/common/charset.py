"""Character tables (.tbl) in the format armips reads.

One entry a line, ``hexbytes=text``: several bytes may stand for one text and one
byte for several letters. ``/hexbytes`` gives the termination sequence (one
zero byte when there is none). The text runs to the end of the line, so a
space counts. Encoding takes the longest text that matches, decoding the longest
bytes.
"""

from __future__ import annotations

from .errors import FormatError


class Charset:
    def __init__(self, text: str) -> None:
        self.texts: dict[bytes, str] = {}
        self.codes: dict[str, bytes] = {}
        self.terminator = b"\0"
        for number, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            if line.startswith("/"):
                self.terminator = self._bytes(line[1:], number)
                continue
            key, equals, value = line.partition("=")
            code = self._bytes(key, number)
            if not equals or not value:
                raise FormatError(f"table line {number}: expected hexbytes=text")
            if value in self.codes or code in self.texts:
                raise FormatError(f"table line {number}: {line!r} repeats an entry")
            self.texts[code], self.codes[value] = value, code
        self._longest_text = max(map(len, self.codes), default=0)
        self._longest_code = max(map(len, self.texts), default=0)

    @staticmethod
    def _bytes(text: str, number: int) -> bytes:
        try:
            code = bytes.fromhex(text.strip())
        except ValueError:
            code = b""
        if not code:
            raise FormatError(f"table line {number}: {text!r} is not a run of hex bytes")
        return code

    def encode(self, text: str) -> bytes:
        out, at = bytearray(), 0
        while at < len(text):
            for size in range(min(self._longest_text, len(text) - at), 0, -1):
                code = self.codes.get(text[at:at + size])
                if code is not None:
                    out += code
                    at += size
                    break
            else:
                raise FormatError(f"the table has no {text[at]!r}")
        return bytes(out)

    def decode(self, data: bytes) -> list[tuple[str | None, int]]:
        """(text, bytes used) of each entry; text is None for a byte with none."""
        out, at = [], 0
        while at < len(data):
            for size in range(min(self._longest_code, len(data) - at), 0, -1):
                text = self.texts.get(bytes(data[at:at + size]))
                if text is not None:
                    break
            else:
                text, size = None, 1
            out.append((text, size))
            at += size
        return out
