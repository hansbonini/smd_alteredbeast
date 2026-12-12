"""Deterministic frame capture and video encoding.

Frames arrive from the libretro video callback as RGB888 bytes. They are written
as a numbered PNG sequence, then encoded to MP4 or GIF. ffmpeg is used when
available; a pure-PIL GIF encoder is the fallback so CI never hard-fails on a
missing system dependency.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


class VideoCapture:
    """A frame sink that writes a numbered PNG sequence."""

    def __init__(self, directory: str | Path, prefix: str = "frame") -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.prefix = prefix
        self.paths: list[Path] = []
        self.geometries: set[tuple[int, int]] = set()

    def __call__(self, frame: int, width: int, height: int, rgb: bytes) -> None:
        from PIL import Image

        self.geometries.add((width, height))
        path = self.directory / f"{self.prefix}_{frame:06d}.png"
        image = Image.frombytes("RGB", (width, height), rgb)
        image.save(path, format="PNG", optimize=False)
        self.paths.append(path)

    @property
    def count(self) -> int:
        return len(self.paths)

    def clear(self) -> None:
        for path in self.paths:
            path.unlink(missing_ok=True)
        self.paths.clear()


def _ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def encode_mp4(sequence: VideoCapture, output: str | Path, fps: float = 59.92) -> Path:
    """Encode the PNG sequence to H.264 MP4 with ffmpeg."""
    binary = _ffmpeg()
    if not binary:
        raise RuntimeError("ffmpeg is required for MP4 output")
    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not sequence.paths:
        raise RuntimeError("no frames captured")
    pattern = str(sequence.directory / f"{sequence.prefix}_%06d.png")
    command = [
        binary, "-y", "-loglevel", "error",
        "-framerate", f"{fps:.5f}",
        "-start_number", "0",
        "-i", pattern,
        "-frames:v", str(sequence.count),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-pix_fmt", "yuv420p",
        str(out),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {result.stderr.strip()[:400]}")
    return out


def encode_gif(sequence: VideoCapture, output: str | Path, fps: float = 59.92,
               scale: int | None = None, step: int = 1) -> Path:
    """Encode an animated GIF, preferring ffmpeg's palette generator."""
    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not sequence.paths:
        raise RuntimeError("no frames captured")
    binary = _ffmpeg()
    if binary:
        pattern = str(sequence.directory / f"{sequence.prefix}_%06d.png")
        scale_filter = f"scale={scale}:-1:flags=lanczos," if scale else ""
        command = [
            binary, "-y", "-loglevel", "error",
            "-framerate", f"{fps:.5f}", "-start_number", "0",
            "-i", pattern,
            "-vf", f"{scale_filter}split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer",
            "-loop", "0", str(out),
        ]
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode == 0:
            return out
    return _pil_gif(sequence, out, fps, scale, step)


def _pil_gif(sequence: VideoCapture, output: Path, fps: float,
             scale: int | None, step: int) -> Path:
    from PIL import Image

    frames = []
    for index, path in enumerate(sequence.paths):
        if index % step:
            continue
        with Image.open(path) as image:
            frame = image.convert("RGB")
            if scale:
                ratio = scale / frame.width
                frame = frame.resize((scale, max(1, int(frame.height * ratio))))
            frames.append(frame.convert("P", palette=Image.ADAPTIVE))
    if not frames:
        raise RuntimeError("no frames selected for GIF")
    duration = max(10, int(1000 / max(fps, 1e-6)))
    frames[0].save(
        output, format="GIF", save_all=True, append_images=frames[1:],
        duration=duration, loop=0, optimize=False,
    )
    return output


def encode(sequence: VideoCapture, output: str | Path, *,
           fps: float = 59.92, scale: int | None = None, step: int = 1) -> Path:
    """Choose the encoder from the output suffix."""
    out = Path(output)
    suffix = out.suffix.lower()
    if suffix in (".mp4", ".m4v", ".mov"):
        return encode_mp4(sequence, out, fps)
    if suffix == ".gif":
        return encode_gif(sequence, out, fps, scale, step)
    raise ValueError(f"unsupported video format: {suffix}")
