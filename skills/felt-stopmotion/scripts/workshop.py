"""Build a self-contained scrubbable HTML player for felt-stopmotion poses.
Python 3.9+ and Pillow with WebP support. Optional 16-bit PCM wave. No CDN or web server.
"""

import argparse
import base64
import html
import io
import json
import re
import sys
import wave
from pathlib import Path

from PIL import Image, features

sys.dont_write_bytecode = True
from encode import inspect  # noqa: E402

TEMPLATES = Path(__file__).resolve().parents[1] / "assets" / "workshop"


def validate(cfg, count):
    if not isinstance(cfg, dict):
        raise ValueError("Expected a storyboard object")
    cuts, hits, stops = cfg.get("chapters"), cfg.get("impacts"), cfg.get("rest")
    fps = cfg.get("pose_rate")
    if type(fps) is not int or not 1 <= fps <= 30:
        raise ValueError("Choose an integer pose_rate from 1 to 30")

    def string(x):
        return isinstance(x, str) and x.strip()

    def pose(x):
        return type(x) is int and 0 <= x < count

    for k in ("title", "alt", "listen", "finish"):
        if not string(cfg.get(k)):
            raise ValueError(f"Missing {k} text")
    if not isinstance(cuts, list) or not 3 <= len(cuts) <= 5:
        raise ValueError("Use 3 to 5 chapters. The second is the felting phase.")
    end = count
    for row in reversed(cuts):
        if not isinstance(row, list) or len(row) != 4:
            raise ValueError("Each chapter needs [start, key pose, name, caption]")
        a, b, name, cap = row
        if not (pose(a) and pose(b) and a <= b < end and string(name) and string(cap)):
            raise ValueError("Check the chapter order, key poses and text")
        end = a
    if end != 0:
        raise ValueError("The first chapter starts at pose 0")
    if not isinstance(hits, list) or not 1 <= len(hits) <= 6:
        raise ValueError("Use between one and six needle hits")
    if not isinstance(stops, list) or len(stops) != len(hits) + 1 or not all(map(pose, hits + stops)):
        raise ValueError("Use one in-range rest pose before the first impact and one after each hit")
    if (
        stops[0] < cuts[1][0]
        or hits[-1] >= cuts[2][0]
        or any(not a < h < b for a, h, b in zip(stops, hits, stops[1:]))
    ):
        raise ValueError("Each impact must lie between its two rests and inside chapter 2")
    focus = cfg.get("focus")
    if focus is not None:
        if not isinstance(focus, list) or len(focus) != len(hits):
            raise ValueError("Use one close-up per impact")
        for row in focus:
            if (
                not isinstance(row, list)
                or len(row) != 3
                or not all(type(v) in (int, float) for v in row)
                or not (0 <= row[0] <= 1 and 0 <= row[1] <= 1 and 1 <= row[2] <= 4)
            ):
                raise ValueError("Close-ups use [relative x, relative y, zoom between 1 and 4]")
    for k in ("guides", "notes"):
        if not isinstance(cfg.get(k), list) or len(cfg[k]) != len(stops) or not all(map(string, cfg[k])):
            raise ValueError("Use one " + k + " entry for each rest")


def image_data(path, size, quality):
    with Image.open(path) as img, io.BytesIO() as stream:
        pic = img.convert("RGB")
        if pic.size != size:
            pic = pic.resize(size, Image.Resampling.LANCZOS)
        pic.save(stream, format="WEBP", quality=quality, method=4)
        return base64.b64encode(stream.getvalue()).decode("ascii")


def soundtrack(path, seconds):
    if not path:
        return ""
    with wave.open(str(path), "rb") as src:
        if src.getsampwidth() != 2 or src.getnchannels() not in (1, 2):
            raise ValueError("Choose mono or stereo 16-bit PCM WAV")
        if abs(src.getnframes() / src.getframerate() - seconds) > 0.001:
            raise ValueError("WAV duration must match the picture within 1 ms")
    return base64.b64encode(path.read_bytes()).decode("ascii")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--config", type=Path, default=TEMPLATES / "first_breath.json")
    p.add_argument("--audio", type=Path)
    p.add_argument("--width", type=int, default=1440)
    p.add_argument("--quality", type=int, default=85)
    opt = p.parse_args()
    if opt.output.suffix.lower() != ".html" or opt.output.exists():
        p.error("Use a new .html path")
    if not 160 <= opt.width <= 3840 or not 1 <= opt.quality <= 100:
        p.error("Width must be 160 to 3840 and WebP quality must be 1 to 100")
    if not features.check("webp"):
        p.error("A Pillow build with WebP support is needed")
    cfg = json.loads(opt.config.read_text(encoding="utf-8"))
    files, (w, h) = inspect(opt.folder)
    validate(cfg, len(files))
    width = min(w, opt.width)
    height = round(h * width / w)
    cuts = cfg["chapters"]
    # Escape both markup and data. Never treat storyboard captions as executable HTML.
    parts = {
        "TITLE": html.escape(cfg["title"]),
        "ALT": html.escape(cfg["alt"]),
        "PHASE": html.escape(cuts[0][2]),
        "INTRO": html.escape(cuts[0][3]),
        "CONFIG": json.dumps(cfg, ensure_ascii=True)
        .replace("<", r"\u003c")
        .replace(">", r"\u003e")
        .replace("&", r"\u0026"),
        "WAV": soundtrack(opt.audio, len(files) / cfg["pose_rate"]),
        "WIDTH": str(width),
        "HEIGHT": str(height),
    }
    template = (TEMPLATES / "template.html").read_text(encoding="utf-8")
    expected = set(re.findall(r"@@([A-Z]+)@@", template))
    if expected != set(parts) | {"FRAMES"}:
        raise ValueError("Player template and builder are different versions")
    parts["FRAMES"] = json.dumps(
        [image_data(path, (width, height), opt.quality) for path in files], separators=(",", ":")
    )
    page = re.sub(r"@@([A-Z]+)@@", lambda m: parts[m.group(1)], template)
    opt.output.parent.mkdir(parents=True, exist_ok=True)
    with opt.output.open("x", encoding="utf-8") as f:
        f.write(page)
    print(
        f"{len(files)} poses / {len(cfg['impacts'])} presses / {width}x{height} / {opt.output.stat().st_size / 1e6:.2f} MB"
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, wave.Error, EOFError) as exc:
        sys.exit(str(exc))
