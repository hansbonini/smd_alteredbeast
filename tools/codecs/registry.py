"""Codec registry and the catalog of documented Mega Drive compression formats.

The catalog mirrors the codec chapters of the documentation. A name is
always ``family-slug`` and is unique; short aliases are accepted for lookup but
never used in reports. ``go_name`` records the identifier of the independent
reference implementation used for differential validation; it is None for
codecs documented only from ROM analysis.

Implementation modules attach decoder and encoder callables to catalog entries;
MODULES names them, and a module is imported when one of its codecs is used.
An entry without an attached function stays visible in the catalog and raises
CodecNotImplemented when called, which is an honest refusal rather than a
silent pass-through.
"""

from dataclasses import dataclass
from importlib import import_module
from typing import Callable, Optional

from .common import CodecError, CodecNotFound, CodecNotImplemented, DecodeError


@dataclass
class Codec:
    name: str
    family: str
    developer: str
    description: str
    aliases: tuple = ()
    go_name: Optional[str] = None
    reference: str = "rom-analysis"
    decode_fn: Optional[Callable[[bytes], bytes]] = None
    encode_fn: Optional[Callable[[bytes], bytes]] = None
    notes: str = ""
    # False when the stream has no terminator and no size: the decoder runs to
    # the end of its input and the caller supplies the length. Such a stream
    # has no measurable length of its own.
    bounded: bool = True

    @property
    def has_decoder(self):
        return self.decode_fn is not None

    @property
    def has_encoder(self):
        return self.encode_fn is not None

    @property
    def roundtrip(self):
        return self.has_decoder and self.has_encoder

    @property
    def capability(self):
        if self.roundtrip:
            return "decode+encode"
        if self.has_decoder:
            return "decode-only"
        return "unimplemented"


# (name, family, developer, description, aliases, go_name, reference)
_CATALOG = [
    # ---- LZSS -------------------------------------------------------------
    ("lzss-aisystem1", "lzss", "Aisystem Tokyo", "Aisystem LZSS partial window, plain stream", (), None, "rom-analysis"),
    ("lzss-aisystem2", "lzss", "Aisystem Tokyo", "Aisystem LZSS stored-data stream", (), None, "rom-analysis"),
    ("lzss-atlus", "lzss", "Atlus", "Atlus LZSS little-endian size header and zero-filled window", (), None, "rom-analysis"),
    ("lzss-blizzard", "lzss", "Blizzard", "Okumura-style LZSS with a 4 KiB ring buffer", ("blizzard",), "lzssblizzard", "reference"),
    ("lzss-saxman", "lzss", "Saxman", "Saxman LZSS with compressed-size header", ("saxman",), "lzsssaxman", "reference"),
    ("lzss-saxman-noheader", "lzss", "Saxman", "Saxman LZSS payload without the size header", (), "lzsssaxman_noheader", "reference"),
    ("lzss-faxman", "lzss", "Sega", "Faxman descriptor-bit-count stream for SMPS music", ("faxman",), "lzssfaxman", "reference"),
    ("lzss-koei", "lzss", "KOEI", "KOEI variable-coded LZSS", ("koei",), "lzsskoei", "reference"),
    ("lzss-gaibrain", "lzss", "Gaibrain", "Gaibrain variable-split LZSS", ("gaibrain",), "lzgaibrain", "reference"),
    ("lzss-victokai", "lzss", "Vic Tokai", "Vic Tokai 2 KiB-window LZSS with fixed RAM destination", (), None, "rom-analysis"),
    ("lzss-hertz", "lzss", "Hertz", "Hertz LZSS with a patterned window", (), None, "rom-analysis"),
    ("lzss-cyclone", "lzss", "Cyclone System", "Cyclone linear LZ with relative distances", (), None, "rom-analysis"),
    ("lzss-sigmaprotech", "lzss", "Sigma Pro-Tech", "Sigma Pro-Tech linear LZ with relative distances", (), None, "rom-analysis"),
    ("lzss-electronicarts", "lzss", "Electronic Arts", "EA library LZSS with space-filled 4 KiB window", (), None, "rom-analysis"),
    ("lzss-novotrade1", "lzss", "Novotrade", "Novotrade LZSS 16-bit header", (), None, "rom-analysis"),
    ("lzss-novotrade2", "lzss", "Novotrade", "Novotrade LZSS 32-bit header with VRAM segments", (), None, "rom-analysis"),

    # ---- LZ ---------------------------------------------------------------
    ("lz-bandai", "lz", "Bandai", "Bandai LZ", (), "lzbandai", "reference"),
    ("lz-alu", "lz", "ALU", "ALU MSB-first flag LZ with extended-length escape", (), None, "rom-analysis"),
    ("lz-beam", "lz", "Beam Software", "Beam bit-coded LZ with absolute match positions", (), "lzbeam", "reference"),
    ("lz-chameleon", "lz", "Sega", "Kid Chameleon LZ with VRAM streaming", ("chameleon",), "lzchameleon", "reference"),
    ("lz-comper", "lz", "Community", "Community 16-bit word LZ", ("comper",), "lzcomper", "reference"),
    ("lz-compile", "lz", "Compile", "Compile LZ with a 256-byte circular history", ("compile",), "lzcompile", "reference"),
    ("lz-elmerswd", "lz", "Elmer", "Elmer's SWD bitstream LZ", (), "lzelmerswd", "reference"),
    ("lz-factor5", "lz", "Factor 5", "Factor 5 LZ with v1 and v2 headers", (), "lzfactor5", "reference"),
    ("lz-funcom", "lz", "Funcom", "Funcom two-method LZ with varint pairs", (), None, "rom-analysis"),
    ("lz-human", "lz", "Human Entertainment", "Human LZ with literal dictionary and nibble distance stream", (), None, "rom-analysis"),
    ("lz-konami1", "lz", "Konami", "Konami first-generation LZ", (), "lzkonami1", "reference"),
    ("lz-konami2", "lz", "Konami", "Konami second-generation LZ", (), "lzkonami2", "reference"),
    ("lz-kosinski", "lz", "Sega", "Sega Kosinski LZ", ("kosinski",), "lzkosinski", "reference"),
    ("lz-kosinskiplus", "lz", "Community", "Community Kosinski+ variant", ("kosinskiplus",), "lzkosinskiplus", "reference"),
    ("lz-namco", "lz", "Namco", "Namco LZSS with zero-filled window and size header", ("namco",), "lznamco", "reference"),
    ("lz-panelcomp", "lz", "PanelComp", "PanelComp bitstream LZ with adaptive widths", (), None, "rom-analysis"),
    ("lz-strike", "lz", "Electronic Arts", "EA 2 KiB-window LZSS streamed to the VDP", ("strike",), "lzstrike", "reference"),
    ("lz-nextech", "lz", "Nextech", "Nextech LZSS with a patterned window", (), "lznextech", "reference"),
    ("lz-wolfteam", "lz", "WolfTeam", "WolfTeam LZSS with a patterned window", (), "lzwolfteam", "reference"),
    ("lz-rnc2", "lz", "Rob Northen", "Rob Northen Compression method 2", ("rnc2",), "lzhrnc2", "reference"),
    ("lz-sti", "lz", "Sega Technical Institute", "Comix Zone bitstream LZ", ("sti",), "lzsti", "reference"),
    ("lz-technosoft", "lz", "Technosoft", "Technosoft LZSS with a patterned window", (), "lztechnosoft", "reference"),

    # ---- LZ77 -------------------------------------------------------------
    ("lz77-climax", "lz77", "Climax", "Climax control-byte LZ77 with a 12-bit offset", (), "lz77climax", "reference"),
    ("lz77-powerpack20", "lz77", "PowerPacker", "PowerPacker 2.0 backwards LZ77", ("powerpack20",), "lzpowerpack20", "reference"),

    # ---- LZH --------------------------------------------------------------
    ("lzh-lucasarts", "lzh", "LucasArts", "Adaptive Huffman with an LZ sliding window", (), "lzhlucasarts", "reference"),
    ("lzh-rnc", "lzh", "Rob Northen", "Rob Northen Compression dispatcher", ("rnc",), "lzhrnc", "reference"),
    ("lzh-rnc1", "lzh", "Rob Northen", "Rob Northen Compression method 1", ("rnc1",), "lzhrnc1", "reference"),
    ("lzh-refpack", "lzh", "EA Canada", "EA Canada RefPack, multi-format", ("refpack",), "lzhrefpack", "reference"),
    ("lzh-westone", "lzh", "Westone", "Westone Huffman and LZ tile decompressor", ("westone",), "lzhwestone", "reference"),

    # ---- Huffman ----------------------------------------------------------
    ("huffman-nemesis", "huffman", "Sega", "Nemesis nibble-run Huffman", ("nemesis",), "huffnemesis", "reference"),
    ("huffman-nemesis2", "huffman", "Sega", "Nemesis variant with canonical Huffman table", (), "huffnemesis2", "reference"),
    ("huffman-mindspan", "huffman", "MindSpan", "MindSpan Squeeze with a big-endian tree and RLE stage", (), None, "rom-analysis"),
    ("huffman-sloane", "huffman", "Burt Sloane", "Burt Sloane nibble-packed Huffman", ("sloane",), "huffsloane", "reference"),

    # ---- LZW --------------------------------------------------------------
    ("lzw-nickpelling", "lzw", "Nick Pelling", "Nick Pelling LZW with truncated-binary codes", (), None, "rom-analysis"),

    # ---- RLE --------------------------------------------------------------
    ("rle-bahamut", "rle", "Bahamut", "Bahamut Senki byteplane-interleaved RLE", ("bahamut",), "rlebahamut", "reference"),
    ("rle-delphine", "rle", "Delphine", "Delphine nibble RLE with F-marked runs", (), None, "rom-analysis"),
    ("rle-dataeast1", "rle", "Data East", "Data East tile RLE with 32-bit mask per tile", (), None, "rom-analysis"),
    ("rle-dataeast2", "rle", "Data East", "Data East tile RLE with 16-bit-mask zero suppression", (), None, "rom-analysis"),
    ("rle-accolade", "rle", "Accolade", "Accolade PackBits ByteRun1", (), None, "rom-analysis"),
    ("rle-gamearts", "rle", "Game Arts", "Game Arts 4-plane RLE", ("gamearts",), "rlegamearts", "reference"),
    ("rle-hotb", "rle", "Hot-B", "Hot-B per-tile command codec", (), None, "rom-analysis"),
    ("rle-iguana", "rle", "Iguana", "Iguana escape-byte RLE", (), None, "rom-analysis"),
    ("rle-micronet", "rle", "Micronet", "Micronet tile RLE with count and 32-bit mask", (), None, "rom-analysis"),
    ("rle-nova", "rle", "Nova", "Nova 32-bit LSB-first zero-suppression mask", (), None, "rom-analysis"),
    ("rle-perfect10", "rle", "Perfect 10", "Perfect 10 signed-count RLE", (), None, "rom-analysis"),
    ("rle-sc", "rle", "Software Creations", "Software Creations escape RLE", ("sc",), "rlesc", "reference"),
    ("rle-segard", "rle", "Sega", "SegaRD block-mask RLE", ("segard",), "rlesegard", "reference"),
    ("rle-segamap", "rle", "Sega", "SegaMap tilemap RLE, high and low bytes in two planes", ("segamap",), None, "rom-analysis"),
    ("rle-segamap-bytes", "rle", "Sega", "SegaMap RLE, a single plane of bytes", (), None, "rom-analysis"),
    ("rle-tengen", "rle", "Tengen", "Tengen word RLE for tilemaps", (), None, "rom-analysis"),
    ("rle-vermilion", "rle", "Sega", "Sword of Vermilion RLE", ("vermilion",), "rlevermilion", "reference"),

    # ---- LZ + RLE ---------------------------------------------------------
    ("lzrle-ancient", "lzrle", "Ancient", "Ancient LZ and RLE", ("ancient",), "lzancient", "reference"),
    ("lzrle-bluesky", "lzrle", "BlueSky Software", "BlueSky LZ and RLE", ("bluesky",), "lzbluesky", "reference"),
    ("lzrle-climax", "lzrle", "Climax", "Climax bitstream LZ and word RLE", (), "lzclimax", "reference"),
    ("lzrle-gremlin", "lzrle", "Gremlin", "Gremlin command-byte LZ and RLE", (), None, "rom-analysis"),
    ("lzrle-konami3", "lzrle", "Konami", "Konami third-generation LZ with RLE", ("konami3",), "lzkonami3", "reference"),
    ("lzrle-operahouse1", "lzrle", "Opera House", "Opera House LZ with a 2 KiB window", (), None, "rom-analysis"),
    ("lzrle-operahouse2", "lzrle", "ISCO", "ISCO windowless literal and match LZ", (), None, "rom-analysis"),
    ("lzrle-rage", "lzrle", "Sega", "Rage command-byte LZ and RLE", ("rage",), "lzrage", "reference"),
    ("lzrle-sculptured", "lzrle", "Sculptured Software", "Mortal Kombat 3 multi-mode LZ and RLE", ("sculptured",), "lzsculptured", "reference"),
    ("lzrle-segainteractive", "lzrle", "Sega Interactive", "Sega Interactive 8-mode codec", (), None, "rom-analysis"),
    ("lzrle-treasure", "lzrle", "Treasure", "Treasure multi-mode LZ and RLE", ("treasure",), "lztreasure", "reference"),

    # ---- Delta ------------------------------------------------------------
    ("delta-enigma", "delta", "Enigma", "Enigma tilemap bit packing", ("enigma",), "mixedenigma", "reference"),
    ("delta-microprose", "delta", "MicroProse", "MicroProse delta-coded scanline scheme", ("microprose",), "mixedmicroprose", "reference"),

    # ---- XOR --------------------------------------------------------------
    ("xor-itl", "xor", "I.T.L.", "I.T.L. non-zero-byte copy with an XOR block", ("itl",), "mixeditl", "reference"),

    # ---- Exp-Golomb -------------------------------------------------------
    ("expgolomb-climax", "exp-golomb", "Climax", "Climax 4bpp tile exp-Golomb spatial coding", (), "expgolombclimax", "reference"),
]

# Formats whose decoder stops only at the end of its input (no end marker, no
# size or count in the stream). Measured with the golden vectors: appending
# bytes to a complete stream changes the output.
UNBOUNDED = frozenset((
    "lz-technosoft", "lzrle-operahouse1", "lzrle-treasure", "lzss-blizzard",
    "lzss-cyclone", "lzss-electronicarts", "lzss-hertz", "lzss-saxman-noheader",
    "lzss-sigmaprotech", "none", "rle-accolade", "rle-dataeast1", "rle-dataeast2",
    "rle-hotb", "rle-iguana", "rle-nova", "rle-perfect10", "rle-sc",
    "rle-vermilion", "xor-itl",
))

# The modules that implement each codec; loaded when the codec is first used.
# A copy of the tools may leave out the modules of the codecs it does not use.
MODULES = {
    "kosinski": ("lz-kosinski",),
    "nemesis": ("huffman-nemesis",),
    "enigma": ("delta-enigma",),
    "segard": ("rle-segard",),
    "segamap": ("rle-segamap", "rle-segamap-bytes"),
    "impl_simple": (
        "none", "rle-sc", "rle-vermilion", "rle-bahamut", "rle-gamearts",
        "xor-itl", "lz77-climax", "expgolomb-climax",),
    "impl_lz": (
        "lz-comper", "lz-compile", "lz-factor5", "lzss-gaibrain", "lz-bandai",
        "lz-beam", "lz-elmerswd", "lz-kosinskiplus", "lzrle-bluesky", "lzrle-ancient",
        "lzrle-climax", "lz-chameleon",),
    "impl_lzss": (
        "lzss-blizzard", "lzss-saxman", "lzss-saxman-noheader", "lzss-faxman",),
    "impl_advanced": (
        "huffman-nemesis2", "huffman-sloane", "lz77-powerpack20", "delta-microprose",),
    "impl_extra": (
        "lz-konami1", "lz-konami2", "lzrle-konami3", "lz-namco", "lz-strike",
        "lz-nextech", "lz-wolfteam", "lz-technosoft", "lz-sti", "lzrle-rage",
        "lzrle-treasure", "lzrle-sculptured",),
    "impl_lzss_catalog": (
        "lzss-aisystem1", "lzss-aisystem2", "lzss-atlus", "lzss-cyclone",
        "lzss-electronicarts", "lzss-hertz", "lzss-novotrade1", "lzss-novotrade2",
        "lzss-sigmaprotech", "lzss-victokai", "lzss-koei",),
    "impl_lz_catalog": (
        "lz-alu", "lz-funcom", "lz-human", "lz-panelcomp", "lzw-nickpelling",
        "lzrle-gremlin", "lzrle-operahouse1", "lzrle-operahouse2",
        "lzrle-segainteractive",),
    "impl_rle_catalog": (
        "rle-accolade", "rle-perfect10", "rle-dataeast1", "rle-dataeast2",
        "rle-micronet", "rle-nova", "rle-delphine", "rle-hotb", "rle-iguana",
        "rle-tengen", "huffman-mindspan",),
    "impl_lzh_catalog": (
        "lzh-lucasarts", "lzh-rnc", "lzh-rnc1", "lz-rnc2", "lzh-refpack",
        "lzh-westone",),
    "impl_encoder_addons": (
        "delta-microprose", "huffman-nemesis2", "huffman-sloane",),
}

# Errors a decoder raises on malformed input when it indexes past a table or
# its own output. They are reported as DecodeError, never passed through.
_MALFORMED = (IndexError, KeyError, ValueError, ZeroDivisionError, OverflowError)

# The pass-through codec is a real registry entry even though the documentation
# catalog intentionally omits it.
_CATALOG = _CATALOG + [
    ("none", "none", "Sega", "No compression; data copied verbatim", ("raw", "passthrough"), "none", "reference"),
]


class Registry:
    """The catalog; `modules` (module: codec names) says where each codec lives."""

    def __init__(self, modules=None):
        self._pending = {}
        for module, names in (modules or {}).items():
            for name in names:
                self._pending.setdefault(name, []).append(module)
        self._left_out = set()
        self._by_name = {}
        self._aliases = {}
        for row in _CATALOG:
            codec = Codec(
                name=row[0], family=row[1], developer=row[2],
                description=row[3], aliases=row[4], go_name=row[5],
                reference=row[6], bounded=row[0] not in UNBOUNDED)
            self._by_name[codec.name] = codec
            for alias in codec.aliases:
                if alias in self._aliases and self._aliases[alias] != codec.name:
                    raise RuntimeError("ambiguous alias " + alias)
                self._aliases[alias] = codec.name

    def attach(self, name, decode_fn=None, encode_fn=None, notes=""):
        codec = self._find(name)
        if decode_fn is not None:
            codec.decode_fn = decode_fn
        if encode_fn is not None:
            codec.encode_fn = encode_fn
        if notes:
            codec.notes = notes
        return codec

    def _load(self, codec):
        for module in self._pending.pop(codec.name, ()):
            path = __package__ + "." + module
            try:
                import_module(path)
            except ModuleNotFoundError as exc:
                if exc.name != path:
                    raise
                self._left_out.add(codec.name)
        return codec

    def resolve(self, name):
        return self._load(self._find(name))

    def _refuse(self, codec, what, detail):
        if codec.name in self._left_out:
            raise CodecNotImplemented(
                "codec %s is not part of this copy of the tools" % codec.name)
        raise CodecNotImplemented("codec %s has no %s (%s)" % (codec.name, what, detail))

    def _find(self, name):
        key = name.strip().lower()
        if key in self._by_name:
            return self._by_name[key]
        if key in self._aliases:
            return self._by_name[self._aliases[key]]
        raise CodecNotFound("unknown codec %r" % name)

    def get(self, name):
        return self.resolve(name)

    def decode(self, name, data, return_consumed=False, **options):
        """Decode data; with return_consumed, also return the stream length.

        The stream length is the shortest prefix of data that decodes to the
        same output. It is defined only for a bounded codec whose decoder
        fails on a truncated stream (every registered decoder is tested for
        that); an unbounded codec is refused.
        """
        codec = self.resolve(name)
        if codec.decode_fn is None:
            self._refuse(codec, "decoder", codec.reference)
        if not isinstance(data, (bytes, bytearray)):
            raise TypeError("compressed data must be bytes")
        data = bytes(data)
        if options:
            accepted = _options_of(codec.decode_fn)
            unknown = sorted(set(options) - accepted)
            if unknown:
                raise CodecError("codec %s takes no option %s (it takes: %s)"
                                 % (codec.name, ", ".join(unknown),
                                    ", ".join(sorted(accepted)) or "none"))
        if not return_consumed:
            return _run(codec, data, options)
        if not codec.bounded:
            raise CodecError("codec %s has no stream length: it decodes up to "
                             "the end of its input" % codec.name)
        tracked = _Tracked(data)
        output = _run(codec, tracked, options)
        return output, _shortest_prefix(codec, data, output, tracked.high, options)

    def encode(self, name, data):
        codec = self.resolve(name)
        if codec.encode_fn is None:
            self._refuse(codec, "encoder", codec.capability)
        if not isinstance(data, (bytes, bytearray)):
            raise TypeError("uncompressed data must be bytes")
        return codec.encode_fn(bytes(data))

    def roundtrip(self, name, data):
        return self.decode(name, self.encode(name, data))

    def all(self):
        return [self._load(self._by_name[key]) for key in sorted(self._by_name)]

    def names(self):
        return sorted(self._by_name)

    def report(self):
        rows = self.all()
        return {
            "total": len(rows),
            "decoders": sum(1 for c in rows if c.has_decoder),
            "encoders": sum(1 for c in rows if c.has_encoder),
            "roundtrip": sum(1 for c in rows if c.roundtrip),
            "decode_only": sum(1 for c in rows if c.capability == "decode-only"),
            "unimplemented": sum(1 for c in rows if c.capability == "unimplemented"),
            "by_family": _by_family(rows),
        }


def _options_of(function):
    """Keyword parameters a decoder takes besides the stream."""
    import inspect
    parameters = list(inspect.signature(function).parameters.values())[1:]
    return {p.name for p in parameters
            if p.kind in (p.KEYWORD_ONLY, p.POSITIONAL_OR_KEYWORD)}


def _run(codec, data, options=None):
    try:
        return codec.decode_fn(data, **(options or {}))
    except CodecError:
        raise
    except _MALFORMED as exc:
        raise DecodeError("%s: malformed stream (%s: %s)"
                          % (codec.name, type(exc).__name__, exc)) from exc


class _Tracked(bytes):
    """bytes that remember the highest index a decoder read."""

    high = 0

    def __getitem__(self, key):
        if isinstance(key, slice):
            stop = len(self) if key.stop is None else min(key.stop, len(self))
            if key.stop is not None and key.stop < 0:
                stop = len(self) + key.stop
            self.high = max(self.high, stop)
        else:
            self.high = max(self.high, (key if key >= 0 else len(self) + key) + 1)
        return bytes.__getitem__(self, key)


def _shortest_prefix(codec, data, output, high, options=None):
    """Shortest n with decode(data[:n]) == output, by bisection.

    A prefix holding the whole stream decodes to the same output and a shorter
    one fails, so the predicate is monotonic. The highest byte the decoder read
    is a first upper bound; it is checked, not trusted (a decoder may read
    through a path the tracker does not see).
    """
    def complete(length):
        try:
            return _run(codec, data[:length], options) == output
        except CodecError:
            return False

    high = min(max(high, 1), len(data))
    if not complete(high):
        high = len(data)
    low = 0
    # Most streams end within a few bytes of the last byte read: probe that
    # window first, then fall back to plain bisection below it.
    probe = max(high - 8, 0)
    if probe and not complete(probe):
        low = probe
    while low + 1 < high:
        middle = (low + high) // 2
        if complete(middle):
            high = middle
        else:
            low = middle
    return high


def _by_family(rows):
    out = {}
    for codec in rows:
        bucket = out.setdefault(codec.family, {"total": 0, "decoders": 0, "encoders": 0})
        bucket["total"] += 1
        bucket["decoders"] += int(codec.has_decoder)
        bucket["encoders"] += int(codec.has_encoder)
    return {key: out[key] for key in sorted(out)}


REGISTRY = Registry(MODULES)
