"""Source preprocessor for the reference assemblers.

Expands a source into flat text that the two-pass assemblers consume. It
never emits bytes itself.

Directives (case-insensitive):

* ``name macro [p1,p2,...]`` / ``name: macro`` ... ``endm``
* macro call ``name[.size] a1,a2,...`` with parameters ``\\1``..``\\9``,
  ``\\name``, ``{1}`` (legacy), ``\\0`` (the call's size suffix), ``\\@``
  (unique number per expansion), ``narg`` (argument count); ``.local``
  labels defined in a body are made unique per expansion
* ``rept n`` ... ``endr``
* ``if expr`` / ``elseif expr`` / ``else`` / ``endif``, ``ifdef name``,
  ``ifndef name``; blocks nest
* ``include "file"`` relative to the including file
* ``.loadtable "file"[,encoding]`` (``.table``) loads a character table
  (tools.common.charset), relative to the file that names it;
  ``.string "text",value,...`` (``.str``) writes text through that table, then
  its terminator; ``.stringn`` (``.strn``) writes no terminator. They become
  ``dc.b`` or, for the Z80, ``db``. ``\\"`` is a quote inside a text
* ``name equ expr`` / ``name = expr`` lines are passed through and also
  remembered, so later conditions can test them

Bodies are expanded recursively: a macro may call another, ``rept`` may
contain a macro call, and so on, up to a fixed depth that stops runaway
recursion. Conditions use a small integer evaluator, never ``eval``.
"""

from __future__ import annotations

import os
import re

from tools.common.charset import Charset
from tools.common.errors import FormatError

from .assembler import AssemblerError, split_lines


def read_source(path) -> str:
    """Read a source file as UTF-8, falling back to Latin-1.

    Latin-1 maps every byte to one character, so legacy listings (code page
    437 or 1252 comments) still parse; only comments and strings can hold
    such bytes, and ``dc.b`` strings are checked for range when emitted. A byte
    order mark is dropped.
    """
    with open(path, "rb") as handle:
        data = handle.read()
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("latin-1")

MAX_DEPTH = 64


# ---------------------------------------------------------------------------
# Condition evaluator
# ---------------------------------------------------------------------------
_TOKEN = re.compile(r"""
    \s*(?:
      (?P<num>\$[0-9A-Fa-f]+|0[xX][0-9A-Fa-f]+|%[01]+|[0-9][0-9A-Fa-f]*[hH](?![\w])|\d+)
     |(?P<chr>'[^']')
     |(?P<name>[A-Za-z_.][\w.]*)
     |(?P<op><<|>>|<=|>=|==|!=|<>|&&|\|\||[-+*/%&|^~!()<>=])
    )""", re.VERBOSE)

_BINARY = [
    ("||",), ("&&",), ("|",), ("^",), ("&",), ("==", "=", "!=", "<>"),
    ("<", ">", "<=", ">="), ("<<", ">>"), ("+", "-"), ("*", "/", "%"),
]


def _number(text):
    if text.startswith("$"):
        return int(text[1:], 16)
    if text[:2].lower() == "0x":
        return int(text[2:], 16)
    if text.startswith("%"):
        return int(text[1:], 2)
    if text[-1] in "hH":
        return int(text[:-1], 16)
    return int(text)


class _Cond:
    def __init__(self, text, symbols):
        self.tokens = []
        pos = 0
        text = text.strip()
        while pos < len(text):
            match = _TOKEN.match(text, pos)
            if not match or match.end() == pos:
                raise AssemblerError(f"cannot parse condition near {text[pos:pos + 10]!r}")
            kind = match.lastgroup
            self.tokens.append((kind, match.group(kind)))
            pos = match.end()
        self.pos = 0
        self.symbols = symbols

    def peek(self):
        return self.tokens[self.pos][1] if self.pos < len(self.tokens) else None

    def take(self):
        if self.pos >= len(self.tokens):
            raise AssemblerError("unexpected end of condition")
        self.pos += 1
        return self.tokens[self.pos - 1]

    def parse(self):
        value = self.binary(0)
        if self.pos != len(self.tokens):
            raise AssemblerError(f"unexpected {self.peek()!r} in condition")
        return value

    def binary(self, level):
        if level == len(_BINARY):
            return self.unary()
        value = self.binary(level + 1)
        while self.peek() in _BINARY[level]:
            op = self.take()[1]
            right = self.binary(level + 1)
            value = self.apply(op, value, right)
        return value

    @staticmethod
    def apply(op, a, b):
        if op in ("/", "%") and b == 0:
            raise AssemblerError("division by zero in condition")
        return {
            "||": lambda: int(bool(a) or bool(b)), "&&": lambda: int(bool(a) and bool(b)),
            "|": lambda: a | b, "^": lambda: a ^ b, "&": lambda: a & b,
            "==": lambda: int(a == b), "=": lambda: int(a == b),
            "!=": lambda: int(a != b), "<>": lambda: int(a != b),
            "<": lambda: int(a < b), ">": lambda: int(a > b),
            "<=": lambda: int(a <= b), ">=": lambda: int(a >= b),
            "<<": lambda: a << b, ">>": lambda: a >> b,
            "+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b,
            "/": lambda: int(a / b), "%": lambda: a - b * int(a / b),
        }[op]()

    def unary(self):
        op = self.peek()
        if op in ("-", "+", "~", "!"):
            self.take()
            value = self.unary()
            return {"-": -value, "+": value, "~": ~value, "!": int(not value)}[op]
        kind, text = self.take()
        if kind == "num":
            return _number(text)
        if kind == "chr":
            return ord(text[1])
        if kind == "name":
            low = text.lower()
            if low in ("def", "defined") and self.peek() == "(":
                self.take()
                name = self.take()[1]
                if self.take()[1] != ")":
                    raise AssemblerError("expected ) after defined(name")
                return int(name in self.symbols)
            if text not in self.symbols:
                raise AssemblerError(f"undefined symbol {text!r} in condition")
            return self.symbols[text]
        if text == "(":
            value = self.binary(0)
            if self.take()[1] != ")":
                raise AssemblerError("expected ) in condition")
            return value
        raise AssemblerError(f"unexpected {text!r} in condition")


def evaluate_condition(text, symbols):
    return _Cond(text, symbols).parse()


# ---------------------------------------------------------------------------
# Preprocessor
# ---------------------------------------------------------------------------
def _split_args(text):
    """Split macro arguments on top-level commas, keeping quoted strings."""
    text = text.strip()
    if not text:
        return []
    parts, depth, quote, current = [], 0, None, []
    for char in text:
        if quote:
            current.append(char)
            if char == quote:
                quote = None
            continue
        if char in "\"'" and not (char == "'" and "".join(current).lower().endswith("af")):
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        elif char == "," and depth == 0:
            parts.append("".join(current).strip())
            current = []
            continue
        current.append(char)
    parts.append("".join(current).strip())
    return parts


def _code(raw):
    """The statement part of a line: comment removed, strings respected."""
    quote = None
    for index, char in enumerate(raw):
        if quote:
            if char == quote:
                quote = None
        elif char == '"':
            quote = char
        elif char == ";":
            return raw[:index]
    return raw


_LABEL = r"[A-Za-z_.][\w.]*"
_MACRO_DEF = re.compile(rf"^\s*({_LABEL}):?\s+macro\b\s*(.*)$", re.IGNORECASE)
_EQU = re.compile(rf"^\s*({_LABEL}):?\s+(?:equ|=|set)\s+(.+)$", re.IGNORECASE)
_EQU_EQ = re.compile(rf"^\s*({_LABEL})\s*=\s*(.+)$")


_STRING = re.compile(rf'^\s*(?:({_LABEL}):)?\s*\.(loadtable|table|stringn?|strn?)(?=[\s"])(.*)$',
                     re.IGNORECASE)
_ARGUMENT = re.compile(r'\s*(?:"((?:[^"\\]|\\.)*)"\s*|([^",;]+))(,|;.*$|$)')


def _string_args(text):
    """The arguments of a text directive: (is text, value) of each."""
    args, at = [], 0
    while True:
        match = _ARGUMENT.match(text, at)
        if not match or (match.group(1) is None and not match.group(2).strip()):
            what = "unbalanced quote" if text.count('"') % 2 else "bad argument"
            raise AssemblerError(f"{what} near {text[at:].strip()[:20]!r}")
        if match.group(1) is not None:
            args.append((True, re.sub(r'\\(["\\])', r"\1", match.group(1))))
        else:
            args.append((False, match.group(2).strip()))
        at = match.end()
        if match.group(3) != ",":
            return args


class Preprocessor:
    def __init__(self, base_dir=None, cpu="m68k"):
        self.byte = "db" if cpu.lower() in ("z80", "z") else "dc.b"
        self.charset = None
        self.base_dir = base_dir or os.getcwd()
        self.macros = {}
        self.symbols = {}
        self._instance = 0

    def preprocess(self, source, name="<source>"):
        out = self._block(split_lines(source), name, self.base_dir, 0)
        return "\n".join(out) + "\n"

    def _string(self, match, base_dir):
        """The lines a text directive becomes."""
        label, word, rest = match.group(1), match.group(2).lower(), match.group(3)
        lines = [f"{label}:"] if label else []
        args = _string_args(rest)
        if word in ("loadtable", "table"):
            if not args[0][0]:
                raise AssemblerError(f".{word} needs a quoted file name")
            encoding = args[1][1] if len(args) > 1 else "utf-8"
            path = os.path.normpath(os.path.join(base_dir, args[0][1]))
            try:
                with open(path, encoding=encoding) as handle:
                    self.charset = Charset(handle.read().lstrip("\ufeff"))
            except (FormatError, LookupError, UnicodeError) as exc:
                raise AssemblerError(f"{path}: {exc}") from None
            return lines
        if self.charset is None:
            raise AssemblerError(f".{word} needs a .loadtable before it")
        items = []
        for is_text, value in args:
            try:
                items += [f"${b:02X}" for b in self.charset.encode(value)] if is_text else [value]
            except FormatError as exc:
                raise AssemblerError(str(exc)) from None
        if not word.endswith("n"):
            items += [f"${b:02X}" for b in self.charset.terminator]
        return lines + ([f"\t\t{self.byte}\t{','.join(items)}"] if items else [])

    # -- block walker ----------------------------------------------------
    def _block(self, lines, name, base_dir, depth):
        if depth > MAX_DEPTH:
            raise AssemblerError(f"{name}: expansion nested deeper than {MAX_DEPTH}")
        out = []
        i = 0
        while i < len(lines):
            raw = lines[i]
            code = _code(raw).strip()
            low = code.lower()
            where = f"{name}:{i + 1}"
            word = low.split(None, 1)[0] if low else ""
            try:
                match = _STRING.match(raw)
                if match:
                    out.extend(self._string(match, base_dir))
                    i += 1
                    continue
                if not code:
                    out.append(raw)
                    i += 1
                    continue
                if word == "include":
                    parts = code.split(None, 1)
                    target = parts[1].strip() if len(parts) > 1 else ""
                    target = target.strip('"').strip("'")
                    if not target:
                        raise AssemblerError("include needs a file name")
                    path = target if os.path.isabs(target) else os.path.join(base_dir, target)
                    text = read_source(path)
                    out.extend(self._block(split_lines(text), path,
                                           os.path.dirname(os.path.abspath(path)), depth + 1))
                    i += 1
                    continue
                match = _MACRO_DEF.match(code)
                if match:
                    body, i = self._collect(lines, i + 1, ("macro",), ("endm",), name)
                    params = [p.strip() for p in match.group(2).split(",") if p.strip()]
                    self.macros[match.group(1).lower()] = (params, body)
                    continue
                if word == "rept":
                    count = evaluate_condition(code.split(None, 1)[1], self.symbols)
                    if count < 0:
                        raise AssemblerError("negative rept count")
                    body, i = self._collect(lines, i + 1, ("rept",), ("endr",), name)
                    for _ in range(count):
                        out.extend(self._block(body, name, base_dir, depth + 1))
                    continue
                if word in ("if", "ifdef", "ifndef"):
                    chosen, i = self._conditional(lines, i, name)
                    out.extend(self._block(chosen, name, base_dir, depth + 1))
                    continue
                if word in ("else", "elseif", "endif", "endm", "endr"):
                    raise AssemblerError(f"{word} without a matching opener")
                expanded = self._call(code)
                if expanded is not None:
                    out.extend(self._block(expanded, name, base_dir, depth + 1))
                    i += 1
                    continue
                match = _EQU.match(code) or _EQU_EQ.match(code)
                if match:
                    try:
                        self.symbols[match.group(1)] = evaluate_condition(match.group(2), self.symbols)
                    except AssemblerError:
                        pass          # depends on a label; the assembler resolves it
                out.append(raw)
                i += 1
            except AssemblerError as exc:
                if str(exc).startswith(name + ":") or re.match(r"^.+:\d+: ", str(exc)):
                    raise
                raise AssemblerError(f"{where}: {exc}") from None
            except OSError as exc:
                raise AssemblerError(f"{where}: {exc}") from None
        return out

    def _collect(self, lines, start, openers, closers, name):
        """Lines up to the matching closer, honouring nested openers."""
        depth = 0
        body = []
        for index in range(start, len(lines)):
            code = _code(lines[index]).strip().lower()
            first = code.split(None, 1)[0] if code else ""
            opens = first in openers or ("macro" in openers and _MACRO_DEF.match(code))
            if opens:
                depth += 1
            elif first in closers:
                if depth == 0:
                    return body, index + 1
                depth -= 1
            body.append(lines[index])
        raise AssemblerError(f"{name}:{start}: missing {closers[0]}")

    def _conditional(self, lines, start, name):
        """Pick the branch of an if/elseif/else/endif block."""
        branches = []                      # (condition-or-None, lines)
        head = _code(lines[start]).strip()
        branches.append((head, []))
        depth = 0
        for index in range(start + 1, len(lines)):
            code = _code(lines[index]).strip()
            first = code.lower().split(None, 1)[0] if code else ""
            if first in ("if", "ifdef", "ifndef"):
                depth += 1
            elif first == "endif":
                if depth == 0:
                    for condition, body in branches:
                        if condition is None or self._true(condition):
                            return body, index + 1
                    return [], index + 1
                depth -= 1
            elif depth == 0 and first == "elseif":
                branches.append(("if " + code.split(None, 1)[1], []))
                continue
            elif depth == 0 and first == "else":
                branches.append((None, []))
                continue
            branches[-1][1].append(lines[index])
        raise AssemblerError(f"{name}:{start + 1}: missing endif")

    def _true(self, head):
        parts = head.split(None, 1)
        word, rest = parts[0].lower(), (parts[1] if len(parts) > 1 else "")
        rest = rest.strip()
        if word == "ifdef":
            return rest in self.symbols or rest.lower() in self.macros
        if word == "ifndef":
            return not (rest in self.symbols or rest.lower() in self.macros)
        return bool(evaluate_condition(rest, self.symbols))

    def _call(self, code):
        """Expand a macro call, or return None when the line is not one."""
        label = ""
        match = re.match(rf"^({_LABEL}):\s*(.*)$", code)
        if match:
            label, code = match.group(1), match.group(2)
        if not code:
            return None
        parts = code.split(None, 1)
        head, rest = parts[0], (parts[1] if len(parts) > 1 else "")
        base, _, size = head.partition(".")
        key = base.lower()
        if key not in self.macros:
            return None
        params, body = self.macros[key]
        args = _split_args(rest)
        self._instance += 1
        inst = self._instance
        locals_ = set()
        for line in body:
            m = re.match(r"^\s*(\.[A-Za-z_]\w*):", line)
            if m:
                locals_.add(m.group(1))

        def substitute(line):
            def by_name(m):
                token = m.group(1)
                if token == "@":
                    return "_%d" % inst
                if token == "0":
                    return size
                if token.isdigit():
                    index = int(token)
                    return args[index - 1] if index <= len(args) else ""
                for index, param in enumerate(params):
                    if param.lower() == token.lower():
                        return args[index] if index < len(args) else ""
                return m.group(0)

            line = re.sub(r"\\(@|\d|[A-Za-z_]\w*)", by_name, line)
            line = re.sub(r"\{(\d)\}", lambda m: args[int(m.group(1)) - 1]
                          if int(m.group(1)) <= len(args) else "", line)
            line = re.sub(r"\bnarg\b", str(len(args)), line, flags=re.IGNORECASE)
            for local in locals_:
                line = re.sub(r"(?<![\w.])" + re.escape(local) + r"(?!\w)",
                              "%s__%d" % (local, inst), line)
            return line

        expanded = [substitute(line) for line in body]
        if label:
            expanded.insert(0, label + ":")
        return expanded


def preprocess(source, base_dir=None, name="<source>", cpu="m68k"):
    return Preprocessor(base_dir=base_dir, cpu=cpu).preprocess(source, name)
