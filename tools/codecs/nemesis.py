"""Nemesis nibble-run Huffman tiles: decoder and compressor."""

from .bitio import BitWriter, NibbleWriter
from .common import DecodeError, EncodeError, be16, u16be
from .registry import REGISTRY


def _nemesis_decode(data):
    if len(data) < 2:
        raise DecodeError("huffnemesis: data too short")
    header = u16be(data, 0)
    xor_mode = bool(header & 0x8000)
    tile_count = header & 0x7FFF
    pos = 2
    runs = [(0, 0, 0)] * 256
    current_value = 0
    while pos < len(data):
        byte = data[pos]
        pos += 1
        if byte == 0xFF:
            break
        if byte & 0x80:
            current_value = byte & 0x0F
            continue
        run_length = ((byte >> 4) & 7) + 1
        code_bits = byte & 0x0F
        if pos >= len(data):
            break
        code = data[pos]
        pos += 1
        if code_bits == 0 or code_bits > 8:
            raise DecodeError("huffnemesis: invalid code_bits=%d" % code_bits)
        index = code << (8 - code_bits)
        if index >= 256:
            raise DecodeError("huffnemesis: code table index OOB")
        runs[index] = (code_bits, current_value, run_length)

    bits_buffer = 0
    bits_available = 0

    def pop_bit():
        nonlocal pos, bits_buffer, bits_available
        bits_buffer = (bits_buffer << 1) & 0xFF
        if bits_available == 0:
            if pos >= len(data):
                return None
            bits_buffer = data[pos]
            pos += 1
            bits_available = 8
        bits_available -= 1
        return 1 if bits_buffer & 0x80 else 0

    def pop_bits(count):
        value = 0
        for _ in range(count):
            bit = pop_bit()
            if bit is None:
                return None
            value = (value << 1) | bit
        return value

    writer = NibbleWriter(tile_count * 8, xor_mode)
    while not writer.done():
        code = 0
        run = None
        escape = False
        for length in range(1, 9):
            bit = pop_bit()
            if bit is None:
                raise DecodeError("huffnemesis: stream ends before %d tiles" % tile_count)
            code = (code << 1) | bit
            if length == 6 and code == 0x3F:
                run_length = pop_bits(3)
                nibble = pop_bits(4)
                if run_length is None or nibble is None:
                    raise DecodeError("huffnemesis: stream ends inside an inline code")
                for _ in range(run_length + 1):
                    if writer.put_nibble(nibble):
                        return writer.bytes()
                escape = True
                break
            index = code << (8 - length)
            entry = runs[index]
            if entry[2] != 0 and entry[0] == length:
                run = entry
                break
        if escape:
            continue
        if run is None:
            raise DecodeError("huffnemesis: code %s matches no table entry"
                              % format(code, "08b"))
        for _ in range(run[2]):
            if writer.put_nibble(run[1]):
                return writer.bytes()
    return writer.bytes()


# Runs of one nibble (at most eight) are the symbols. Code lengths come from
# a length-limited Huffman construction (package-merge, at most eight bits)
# that also holds a pseudo-symbol for the inline escape, kept at six bits or
# less, so the canonical codes, assigned in increasing order, leave the top
# of the code space and with it the escape prefix 111111 free. A run whose
# table entry (two bytes) costs more than its inline escapes (13 bits each)
# is sent inline. The plain and the XOR modes are both tried; the shorter
# stream wins (plain on a tie).

_ESCAPE = (16, 0)            # no nibble is 16: the escape pseudo-symbol


def _limited_lengths(weights, limit):
    """Optimal prefix-code lengths of at most `limit` bits (package-merge)."""
    symbols = sorted(weights, key=lambda s: (weights[s], s))
    if len(symbols) == 1:
        return {symbols[0]: 1}
    leaves = [(weights[s], (s,)) for s in symbols]
    current = list(leaves)
    for _ in range(limit - 1):
        packages = [(current[i][0] + current[i + 1][0], current[i][1] + current[i + 1][1])
                    for i in range(0, len(current) - 1, 2)]
        current = sorted(leaves + packages, key=lambda item: item[0])
    lengths = dict.fromkeys(symbols, 0)
    for _, members in current[:2 * len(symbols) - 2]:
        for symbol in members:
            lengths[symbol] += 1
    return lengths


def _nemesis_runs(data, xor_mode):
    previous, runs = 0, []
    for at in range(0, len(data), 4):
        word = int.from_bytes(data[at:at + 4], "big")
        value = word ^ previous if xor_mode else word
        previous = word
        for shift in range(28, -4, -4):
            nibble = (value >> shift) & 0x0F
            if runs and runs[-1][0] == nibble and runs[-1][1] < 8:
                runs[-1][1] += 1
            else:
                runs.append([nibble, 1])
    return [tuple(run) for run in runs]


def _nemesis_code(runs):
    """{(nibble, run): (code, length)} for the runs worth a table entry."""
    counts = {}
    for run in runs:
        counts[run] = counts.get(run, 0) + 1
    coded = set(counts)
    while True:
        weights = {run: counts[run] for run in coded}
        escape = max(1, sum(n for run, n in counts.items() if run not in coded))
        while True:
            lengths = _limited_lengths({**weights, _ESCAPE: escape}, 8)
            if lengths[_ESCAPE] <= 6:
                break
            escape *= 2
        keep = {run for run in coded if 16 + counts[run] * lengths[run] < 13 * counts[run]}
        if keep == coded:
            break
        coded = keep
    table, code, previous = {}, 0, 0
    for run in sorted(coded, key=lambda r: (lengths[r], r)):
        code <<= lengths[run] - previous
        previous = lengths[run]
        table[run] = (code, previous)
        code += 1
    if table and code << (8 - previous) > 0xFC:
        raise EncodeError("nemesis: code space overlaps the inline escape")
    return table


def _nemesis_stream(data, tiles, xor_mode):
    runs = _nemesis_runs(data, xor_mode)
    table = _nemesis_code(runs)
    stream = bytearray(be16(tiles | (0x8000 if xor_mode else 0)))
    for nibble in range(16):
        entries = sorted(run for run in table if run[0] == nibble)
        if entries:
            stream.append(0x80 | nibble)
        for run in entries:
            code, length = table[run]
            stream += bytes((((run[1] - 1) << 4) | length, code))
    stream.append(0xFF)
    writer = BitWriter(msb_first=True)
    for run in runs:
        if run in table:
            code, length = table[run]
            writer.write_bits(code, length)
        else:
            writer.write_bits(0x3F, 6)            # inline: run - 1, then the nibble
            writer.write_bits(run[1] - 1, 3)
            writer.write_bits(run[0], 4)
    stream.extend(writer.flush(pad=0))
    return bytes(stream)


def _nemesis_encode(data):
    if not data or len(data) % 32:
        raise EncodeError("nemesis: output length must be a positive multiple of 32")
    tiles = len(data) // 32
    if tiles > 0x7FFF:
        raise EncodeError("nemesis: too many tiles")
    plain = _nemesis_stream(data, tiles, False)
    xored = _nemesis_stream(data, tiles, True)
    return xored if len(xored) < len(plain) else plain


REGISTRY.attach("huffman-nemesis", _nemesis_decode, _nemesis_encode)
