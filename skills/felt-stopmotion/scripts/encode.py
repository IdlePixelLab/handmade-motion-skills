"""Encode numbered pose PNGs without interpolating a single pose. Python 3.9+, FFmpeg on PATH."""

import argparse
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path


def inspect(folder):
    paths = sorted(
        (p for p in folder.glob("pose-*.png") if re.fullmatch(r"pose-\d+\.png", p.name)),
        key=lambda p: int(p.stem[5:]),
    )
    if not paths:
        raise ValueError("No pose PNGs in " + str(folder))
    first = None
    for i, p in enumerate(paths):
        if p.name != f"pose-{i:03d}.png":
            raise ValueError(f"Expected pose-{i:03d}.png, got {p.name}")
        with p.open("rb") as f:
            header = f.read(24)
            if len(header) == 24:
                f.seek(-12, 2)
                if header[12:16] != b"IHDR" or f.read() != b"\x00\x00\x00\x00IEND\xaeB\x60\x82":
                    raise ValueError(f"Truncated or invalid PNG: {p}")
        if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"Invalid PNG: {p}")
        res = struct.unpack(">II", header[16:24])
        if first is None:
            first = res
        if first != res:
            raise ValueError(f"Frame size changed at {p}")
    return paths, first


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("folder", type=Path)
    a.add_argument("output", type=Path)
    a.add_argument("--audio", type=Path, help="Optional local soundtrack, trimmed or padded to picture")
    a.add_argument("--hold", type=int, default=2, help="Output frames for each pose, default two at 24 fps")
    a.add_argument("--count", type=int, help="Expected number of source poses")
    a.add_argument("--ffmpeg", default="ffmpeg")
    a.add_argument("--crf", type=int, default=16)
    a.add_argument("--replace", action="store_true", help="Replace the named output")
    arg = a.parse_args()
    poses, (w, h) = inspect(arg.folder)
    if arg.hold < 1:
        raise ValueError("Use a positive hold")
    if not 0 <= arg.crf <= 51:
        raise ValueError("Use a CRF from 0 to 51")
    if arg.output.suffix.lower() != ".mp4":
        raise ValueError("Set an MP4 output filename")
    if arg.audio and arg.audio.resolve() == arg.output.resolve():
        raise ValueError("Keep the input soundtrack separate")
    if arg.count is not None and arg.count != len(poses):
        raise ValueError(f"Expected {arg.count} poses, got {len(poses)}")
    exe = shutil.which(arg.ffmpeg)
    if not exe:
        raise FileNotFoundError("Pass --ffmpeg /path/to/ffmpeg or put it on PATH")
    arg.output.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        exe,
        "-nostdin",
        "-v",
        "error",
        "-y" if arg.replace else "-n",
        "-framerate",
        f"24/{arg.hold}",
        "-start_number",
        "0",
        "-i",
        str(arg.folder / "pose-%03d.png"),
    ]
    if arg.audio:
        cmd.extend(
            [
                "-i",
                str(arg.audio),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-af",
                "apad",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
            ]
        )
    else:
        cmd += ["-an"]
    total = arg.hold * len(poses)
    cmd += [
        "-vf",
        "fps=24:round=near,pad=ceil(iw/2)*2:ceil(ih/2)*2,scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        "-t",
        str(total / 24.0),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "medium",
        "-crf",
        str(arg.crf),
        "-movflags",
        "+faststart",
        str(arg.output),
    ]
    subprocess.run(cmd, check=True)
    print(f"{len(poses)} poses / {total} frames / {total / 24.0:.3f} s / {w + w % 2}×{h + h % 2}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError) as e:
        sys.exit(str(e))
