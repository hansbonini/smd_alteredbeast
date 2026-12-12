"""Headless libretro backend driven over ctypes.

The shipped core is Genesis Plus GX built for x64 with HOOK_CPU enabled, which
adds one extra exported function:

    void retro_harness_set_cpu_hook(void (*hook)(int type, int width,
                                                 unsigned address,
                                                 unsigned value));

That hook reports executed instruction addresses and memory reads and writes,
which is what the code and data logger needs. A second export,

    void retro_harness_get_m68k_regs(unsigned out[18]);

copies D0-D7, A0-A7, PC and SR; called from the execution hook it gives the
registers before the reported instruction runs (`registers`). Nothing here
depends on a window, an audio device, or a frontend.

Core options (libretro variables) are answered only when given: with none,
the core runs on its own defaults, as before. `REGION_OPTION` picks the
console region the 68000 sees in the version register ($A10001).
"""
from __future__ import annotations

import ctypes as C
from dataclasses import dataclass
from pathlib import Path
import struct
from typing import Any, Callable

from tools.common import ToolError


class LibretroError(ToolError, RuntimeError):
    """Raised when the core cannot be loaded, loaded game fails, or ABI differs."""


# libretro environment commands used by Genesis Plus GX
ENV_GET_CAN_DUPE = 3
ENV_GET_SYSTEM_DIRECTORY = 9
ENV_SET_PIXEL_FORMAT = 10
ENV_SET_INPUT_DESCRIPTORS = 11
ENV_GET_VARIABLE = 15
ENV_SET_VARIABLES = 16

# console region the core reports: auto follows the cartridge header
REGION_OPTION = "genesis_plus_gx_region_detect"
REGIONS = ("auto", "ntsc-u", "pal", "ntsc-j")

PIXEL_RGB565 = 2

# hook_type_t values from core/debug/cpuhook.h
HOOK_M68K_E = 1 << 0
HOOK_M68K_R = 1 << 1
HOOK_M68K_W = 1 << 2
HOOK_VRAM_R = 1 << 3
HOOK_VRAM_W = 1 << 4
HOOK_CRAM_R = 1 << 5
HOOK_CRAM_W = 1 << 6
HOOK_VSRAM_R = 1 << 7
HOOK_VSRAM_W = 1 << 8
HOOK_Z80_E = 1 << 9
HOOK_Z80_R = 1 << 10
HOOK_Z80_W = 1 << 11
HOOK_VDP_REG = 1 << 12
HOOK_M68K_REG = 1 << 13

HOOK_NAMES = {
    HOOK_M68K_E: "m68k_exec", HOOK_M68K_R: "m68k_read", HOOK_M68K_W: "m68k_write",
    HOOK_VRAM_R: "vram_read", HOOK_VRAM_W: "vram_write",
    HOOK_CRAM_R: "cram_read", HOOK_CRAM_W: "cram_write",
    HOOK_VSRAM_R: "vsram_read", HOOK_VSRAM_W: "vsram_write",
    HOOK_Z80_E: "z80_exec", HOOK_Z80_R: "z80_read", HOOK_Z80_W: "z80_write",
    HOOK_VDP_REG: "vdp_reg", HOOK_M68K_REG: "m68k_reg",
}

RETRO_MEMORY_SAVE_RAM = 0
RETRO_MEMORY_SYSTEM_RAM = 2
RETRO_MEMORY_VIDEO_RAM = 3

M68K_REGISTERS = tuple(f"D{i}" for i in range(8)) + tuple(f"A{i}" for i in range(8)) + ("PC", "SR")


@dataclass(frozen=True)
class HookEvent:
    frame: int
    kind: int
    width: int
    address: int
    value: int

    @property
    def name(self) -> str:
        return HOOK_NAMES.get(self.kind, f"unknown_{self.kind}")


@dataclass(frozen=True)
class Geometry:
    width: int
    height: int
    fps: float
    sample_rate: float


class _retro_system_info(C.Structure):
    _fields_ = [
        ("library_name", C.c_char_p), ("library_version", C.c_char_p),
        ("valid_extensions", C.c_char_p), ("need_fullpath", C.c_bool),
        ("block_extract", C.c_bool),
    ]


class _retro_game_geometry(C.Structure):
    _fields_ = [
        ("base_width", C.c_uint), ("base_height", C.c_uint),
        ("max_width", C.c_uint), ("max_height", C.c_uint),
        ("aspect_ratio", C.c_float),
    ]


class _retro_system_timing(C.Structure):
    _fields_ = [("fps", C.c_double), ("sample_rate", C.c_double)]


class _retro_system_av_info(C.Structure):
    _fields_ = [("geometry", _retro_game_geometry), ("timing", _retro_system_timing)]


class _retro_game_info(C.Structure):
    _fields_ = [
        ("path", C.c_char_p), ("data", C.c_void_p),
        ("size", C.c_size_t), ("meta", C.c_char_p),
    ]


class _retro_variable(C.Structure):
    _fields_ = [("key", C.c_char_p), ("value", C.c_char_p)]


def region_options(region: str | None) -> dict[str, str]:
    """The core options that select a console region (none for auto)."""
    if region in (None, "auto"):
        return {}
    if region not in REGIONS:
        raise LibretroError(f"unknown region {region!r}; known: {', '.join(REGIONS)}")
    return {REGION_OPTION: region}


_ENV_CB = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
_VIDEO_CB = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
_AUDIO_CB = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
_AUDIO_BATCH_CB = C.CFUNCTYPE(C.c_size_t, C.POINTER(C.c_int16), C.c_size_t)
_INPUT_POLL_CB = C.CFUNCTYPE(None)
_INPUT_STATE_CB = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)
_HOOK_CB = C.CFUNCTYPE(None, C.c_int, C.c_int, C.c_uint, C.c_uint)


def default_core_path() -> Path:
    return Path(__file__).resolve().parent / "cores" / "genesis_plus_gx_libretro.dll"


class LibretroCore:
    """One loaded core, one loaded game, driven one frame at a time."""

    def __init__(self, dll_path: str | Path | None = None,
                 options: dict[str, str] | None = None) -> None:
        # option values stay alive in buffers: the core keeps the pointers
        self._options = {key.encode(): C.create_string_buffer(value.encode())
                         for key, value in (options or {}).items()}
        self.dll_path = Path(dll_path) if dll_path else default_core_path()
        if not self.dll_path.exists():
            raise LibretroError(f"core not found: {self.dll_path}")
        self.core = C.CDLL(str(self.dll_path))
        self.core.retro_api_version.restype = C.c_uint
        if self.core.retro_api_version() != 1:
            raise LibretroError("unsupported libretro API version")
        if not hasattr(self.core, "retro_harness_set_cpu_hook"):
            raise LibretroError(
                "core was built without HOOK_CPU; rebuild with build_core.py"
            )

        self._system_dir = C.create_string_buffer(str(self.dll_path.parent).encode())
        self._pixel_format = C.c_int(0)
        self._frame_index = 0
        self._inputs: dict[int, dict[tuple[int, int, int, int], int]] = {}
        self._frame_sink: Callable[[int, int, int, bytes], None] | None = None
        self._raw_frame_sink: Callable[[int, int, int, bytes], None] | None = None
        self._hook_sink: Callable[[HookEvent], None] | None = None
        self._audio_sink: Callable[[bytes], None] | None = None
        self._audio_samples = 0
        self._audio_digest = 0
        self._hook_error: BaseException | None = None
        self._geometry: Geometry | None = None
        self._loaded = False
        self._closed = False
        self._regs = (C.c_uint * len(M68K_REGISTERS))()
        self._get_regs = getattr(self.core, "retro_harness_get_m68k_regs", None)
        self._ram_pointer: int | None = None

        self._env_cb = _ENV_CB(self._environment)
        self._video_cb = _VIDEO_CB(self._video)
        self._audio_cb = _AUDIO_CB(self._audio)
        self._batch_cb = _AUDIO_BATCH_CB(self._audio_batch)
        self._poll_cb = _INPUT_POLL_CB(self._input_poll)
        self._state_cb = _INPUT_STATE_CB(self._input_state)
        self._hook_cb = _HOOK_CB(self._hook)

        self.core.retro_set_environment(self._env_cb)
        self.core.retro_set_video_refresh(self._video_cb)
        self.core.retro_set_audio_sample(self._audio_cb)
        self.core.retro_set_audio_sample_batch(self._batch_cb)
        self.core.retro_set_input_poll(self._poll_cb)
        self.core.retro_set_input_state(self._state_cb)
        self.core.retro_harness_set_cpu_hook(self._hook_cb)
        self.core.retro_init()

    # -- callbacks --------------------------------------------------------
    def _environment(self, command: int, data: C.c_void_p) -> bool:
        if command == ENV_GET_CAN_DUPE:
            C.cast(data, C.POINTER(C.c_bool))[0] = True
            return True
        if command == ENV_GET_SYSTEM_DIRECTORY:
            C.cast(data, C.POINTER(C.c_char_p))[0] = C.cast(self._system_dir, C.c_char_p)
            return True
        if command == ENV_SET_PIXEL_FORMAT:
            self._pixel_format.value = C.cast(data, C.POINTER(C.c_int))[0]
            return True
        if command in (ENV_SET_INPUT_DESCRIPTORS, ENV_SET_VARIABLES):
            return True
        if command == ENV_GET_VARIABLE and self._options:
            variable = C.cast(data, C.POINTER(_retro_variable))[0]
            value = self._options.get(variable.key or b"")
            if value is None:
                return False
            C.cast(data, C.POINTER(_retro_variable))[0].value = C.cast(value, C.c_char_p)
            return True
        return False

    def _video(self, data: C.c_void_p, width: int, height: int, pitch: int) -> None:
        if (self._frame_sink is None and self._raw_frame_sink is None) or not data:
            return
        # RGB565 with a stride that may exceed width * 2.
        raw = C.string_at(data, pitch * height)
        if self._raw_frame_sink is not None:
            packed = raw if pitch == width * 2 else b"".join(
                raw[y * pitch:y * pitch + width * 2] for y in range(height))
            self._raw_frame_sink(self._frame_index, width, height, packed)
        if self._frame_sink is None:
            return
        stride = pitch // 2
        pixels = bytearray(width * height * 3)
        for y in range(height):
            row = raw[y * pitch : y * pitch + width * 2]
            for x in range(width):
                value = row[x * 2] | (row[x * 2 + 1] << 8)
                r = (value >> 11) & 0x1F
                g = (value >> 5) & 0x3F
                b = value & 0x1F
                out = (y * width + x) * 3
                pixels[out] = (r * 255 + 15) // 31
                pixels[out + 1] = (g * 255 + 31) // 63
                pixels[out + 2] = (b * 255 + 15) // 31
        self._frame_sink(self._frame_index, width, height, bytes(pixels))

    def _audio(self, left: int, right: int) -> None:
        self._audio_samples += 1
        self._audio_digest = (self._audio_digest * 31 + left + right) & 0xFFFFFFFF
        if self._audio_sink is not None:
            try:
                self._audio_sink(struct.pack("<hh", left, right))
            except BaseException as exc:  # never let an exception cross the C boundary
                self._hook_error = exc

    def _audio_batch(self, data: C.POINTER(C.c_int16), count: int) -> int:
        self._audio_samples += count
        for index in range(min(count, 64)):
            self._audio_digest = (
                self._audio_digest * 31 + data[index * 2] + data[index * 2 + 1]
            ) & 0xFFFFFFFF
        if self._audio_sink is not None:
            raw = C.string_at(data, count * 2 * 2)
            try:
                self._audio_sink(raw)
            except BaseException as exc:  # never let an exception cross the C boundary
                self._hook_error = exc
        return count

    def _input_poll(self) -> None:
        pass

    def _input_state(self, port: int, device: int, index: int, button: int) -> int:
        return self._inputs.get(self._frame_index, {}).get(
            (port, device, index, button), 0
        )

    def _hook(self, kind: int, width: int, address: int, value: int) -> None:
        if self._hook_sink is None:
            return
        try:
            self._hook_sink(HookEvent(self._frame_index, kind, width, address, value))
        except BaseException as exc:  # never let an exception cross the C boundary
            self._hook_error = exc

    # -- lifecycle --------------------------------------------------------
    def load_game(self, rom_path: str | Path) -> None:
        rom = Path(rom_path)
        if not rom.exists():
            raise LibretroError(f"rom not found: {rom}")
        self._rom_bytes = rom.read_bytes()
        self._rom_buf = C.create_string_buffer(self._rom_bytes)
        self._rom_path_buf = C.create_string_buffer(str(rom.resolve()).encode())
        info = _retro_game_info(
            path=C.cast(self._rom_path_buf, C.c_char_p),
            data=C.cast(self._rom_buf, C.c_void_p),
            size=len(self._rom_bytes),
            meta=b"",
        )
        if not self.core.retro_load_game(C.byref(info)):
            raise LibretroError(f"core refused the game: {rom.name}")
        av = _retro_system_av_info()
        self.core.retro_get_system_av_info(C.byref(av))
        self._geometry = Geometry(
            width=av.geometry.base_width,
            height=av.geometry.base_height,
            fps=av.timing.fps,
            sample_rate=av.timing.sample_rate,
        )
        self._loaded = True

    @property
    def geometry(self) -> Geometry:
        if self._geometry is None:
            raise LibretroError("no game loaded")
        return self._geometry

    @property
    def pixel_format(self) -> int:
        return self._pixel_format.value

    def run(
        self,
        frames: int,
        *,
        inputs: dict[int, dict[tuple[int, int, int, int], int]] | None = None,
        frame_sink: Callable[[int, int, int, bytes], None] | None = None,
        hook_sink: Callable[[HookEvent], None] | None = None,
        audio_sink: Callable[[bytes], None] | None = None,
        start_frame: int = 0,
        raw_frame_sink: Callable[[int, int, int, bytes], None] | None = None,
    ) -> dict[str, Any]:
        """Run `frames` frames and return per-frame digests and audio state.

        `raw_frame_sink(frame, width, height, rows)` gets each picture as packed
        RGB565 rows (little-endian, no stride padding), without the slow
        conversion to RGB888 that `frame_sink` pays for."""
        if not self._loaded:
            raise LibretroError("no game loaded")
        if frames < 1:
            raise LibretroError("frame count must be positive")
        self._inputs = inputs or {}
        self._frame_sink = frame_sink
        self._raw_frame_sink = raw_frame_sink
        self._hook_sink = hook_sink
        # The CPU hook costs a Python call per instruction: only while consumed.
        self.core.retro_harness_set_cpu_hook(self._hook_cb if hook_sink else _HOOK_CB())
        self._audio_sink = audio_sink
        self._hook_error = None
        digests: list[int] = []
        for offset in range(frames):
            self._frame_index = start_frame + offset
            self.core.retro_run()
            if self._hook_error is not None:
                raise LibretroError("a hook or audio sink raised an exception") from self._hook_error
            digest = (self._frame_index * 2654435761 + self._audio_digest) & 0xFFFFFFFF
            digests.append(digest)
        return {
            "frames": frames,
            "digests": digests,
            "audio_samples": self._audio_samples,
            "audio_digest": self._audio_digest,
            "start_frame": start_frame,
        }

    def reset(self) -> None:
        self.core.retro_reset()

    def serialize_size(self) -> int:
        self.core.retro_serialize_size.restype = C.c_size_t
        return self.core.retro_serialize_size()

    def save_state(self) -> bytes:
        size = self.serialize_size()
        buffer = C.create_string_buffer(size)
        if not self.core.retro_serialize(buffer, size):
            raise LibretroError("serialize failed")
        return buffer.raw

    def load_state(self, data: bytes) -> None:
        size = self.serialize_size()
        if len(data) != size:
            raise LibretroError("savestate size mismatch")
        buffer = C.create_string_buffer(data)
        if not self.core.retro_unserialize(buffer, size):
            raise LibretroError("unserialize failed")

    def memory(self, region: int = RETRO_MEMORY_SYSTEM_RAM) -> bytes:
        self.core.retro_get_memory_size.restype = C.c_size_t
        self.core.retro_get_memory_data.restype = C.c_void_p
        size = self.core.retro_get_memory_size(region)
        pointer = self.core.retro_get_memory_data(region)
        if not size or not pointer:
            return b""
        return C.string_at(pointer, size)

    @property
    def has_registers(self) -> bool:
        return self._get_regs is not None

    def registers(self) -> dict[str, int]:
        """D0-D7, A0-A7, PC and SR of the main 68000 now (from a hook: before
        the instruction the execution event reports)."""
        if self._get_regs is None:
            raise LibretroError("core has no register export; rebuild with build_core.py")
        self._get_regs(self._regs)
        return dict(zip(M68K_REGISTERS, self._regs))

    def read_ram(self, address: int, size: int) -> int:
        """Big-endian value of `size` bytes of 68000 work RAM ($FF0000-$FFFFFF)
        at `address`, without copying the whole RAM. The core keeps each
        16-bit word in host order, so byte i of the 68000 view is at i ^ 1."""
        if self._ram_pointer is None:
            self.core.retro_get_memory_data.restype = C.c_void_p
            self._ram_pointer = self.core.retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM)
            if not self._ram_pointer:
                raise LibretroError("core exposes no system RAM")
        value = 0
        for index in range(size):
            offset = ((address + index) & 0xFFFF) ^ 1
            value = (value << 8) | C.c_ubyte.from_address(self._ram_pointer + offset).value
        return value

    def close(self) -> None:
        if self._closed:
            return
        if self._loaded:
            self.core.retro_unload_game()
        self.core.retro_deinit()
        self._closed = True

    def __enter__(self) -> "LibretroCore":
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()


def list_roms(directory: str | Path) -> list[Path]:
    """Enumerate cartridge images in a library directory."""
    extensions = {".md", ".smd", ".gen", ".bin", ".sms", ".gg", ".sg", ".68k", ".sgd"}
    root = Path(directory)
    return sorted(
        path for path in root.rglob("*")
        if path.is_file() and path.suffix.lower() in extensions
    )
