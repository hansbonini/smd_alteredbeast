"""Audio capture helper for the emulator harness.

Collects interleaved stereo signed 16-bit little-endian samples, as the
libretro audio callbacks deliver them, and writes a standard RIFF WAV.
"""

from __future__ import annotations

from pathlib import Path

from tools.common import write_wav


class AudioCapture:
    def __init__(self, path, sample_rate):
        rate = int(round(sample_rate))
        if rate <= 0:
            raise ValueError("sample rate must be positive")
        self.path = Path(path)
        self.sample_rate = rate
        self._frames = bytearray()

    @classmethod
    def for_core(cls, path, core):
        """A capture at the loaded game's sample rate (retro_get_system_av_info)."""
        return cls(path, core.geometry.sample_rate)

    def __call__(self, raw_bytes):
        self._frames.extend(raw_bytes)

    def write(self):
        if len(self._frames) % 4:
            raise ValueError("audio stream is not whole stereo 16-bit frames")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_bytes(write_wav(self._frames, self.sample_rate,
                                        channels=2, sample_width=2))
        return self.path

    @property
    def sample_count(self):
        """Stereo frames captured so far."""
        return len(self._frames) // 4

    @property
    def seconds(self):
        return self.sample_count / self.sample_rate
