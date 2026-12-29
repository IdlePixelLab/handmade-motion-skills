"""Build a self-contained six-stroke player from six needle strokes and an optional second camera.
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
ROOT = Path(__file__).resolve().parents[1]

from encode import inspect  # noqa: E402

TEMPLATES = ROOT / "assets" / "workshop"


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
    if not isinstance(cuts, list) or not 2 <= len(cuts) <= 7:
        raise ValueError("Use one chapter per needle stroke and one for the finale.")
    if not isinstance(cfg.get("beats", []), list):
        raise ValueError("Expected reaction beats in a list")
    for key in ("film_label", "intro", "ending_label", "silent"):
        if key in cfg and not string(cfg[key]):
            raise ValueError("Missing text for " + key)
    previous = -1
    for beat in cfg.get("beats", []):
        if not (
            isinstance(beat, list) and len(beat) == 3 and pose(beat[0]) and all(map(string, beat[1:]))
        ):
            raise ValueError("A reaction beat needs a pose, a short title and a caption")
        if beat[0] <= previous:
            raise ValueError("Reaction beats must be in increasing order")
        previous = beat[0]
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
    if "replay" in cfg and not (pose(cfg["replay"]) and cfg["replay"] >= cuts[-1][0]):
        raise ValueError("Place the replay inside the finale")
    if not isinstance(hits, list) or not 1 <= len(hits) <= 6:
        raise ValueError("Use between one and six needle hits")
    if not isinstance(stops, list) or len(stops) != len(hits) + 1 or not all(map(pose, hits + stops)):
        raise ValueError("Use one in-range rest pose before the first impact and one after each hit")
    if len(cuts) != len(hits) + 1 or stops[-1] != count - 1:
        raise ValueError("One rest per hit plus the last shot, and a chapter for the finale")
    if any(
        not (c[0] <= a < h < b and h < end[0])
        for a, h, b, c, end in zip(stops, hits, stops[1:], cuts, cuts[1:])
    ):
        raise ValueError("Each impact must be in its own chapter between rests")
    if len(cfg.get("press", [])) != len(hits) or not all(map(string, cfg["press"])):
        raise ValueError("Add a description for each contact")
    if len(cfg.get("colors", [])) != len(hits) or not all(
        re.fullmatch("#[0-9a-fA-F]{6}", x) for x in cfg["colors"]
    ):
        raise ValueError("Choose one hex colour per needle stroke")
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


def hand_views(folder, count, size, quality):
    """Only encode poses for which the manual camera differs."""
    if not folder:
        return {}

    def valid(f):
        return f.is_file() and re.fullmatch(r"pose-[0-9]{3,}\.png", f.name)

    names = sorted(f for f in folder.glob("pose-*.png") if valid(f))
    if not names:
        raise ValueError("Expected a folder of numbered manual-camera PNG poses")
    frames = {}
    for file in names:
        i = int(file.stem.split("-")[1])
        if not 0 <= i < count or i in frames:
            raise ValueError(f"Unknown or duplicate alternate pose {file.name}")
        with Image.open(file) as image:
            if abs(image.width * size[1] / size[0] - image.height) > 1.6:
                raise ValueError(f"Alternate shot aspect differs at {file.name}")
        frames[i] = image_data(file, size, quality)
    return frames


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--config", type=Path, default=TEMPLATES / "six.json")
    p.add_argument("--hand", type=Path, help="Sparse camera overrides for hand mode")
    p.add_argument("--audio", type=Path)
    p.add_argument("--original", type=Path, help="Optional authorised original Star Post MP4")
    p.add_argument("--width", type=int, default=1600)
    p.add_argument("--quality", type=int, default=86)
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
    film = ""
    if opt.original:
        if opt.original.suffix.lower() != ".mp4" or opt.original.read_bytes()[4:8] != b"ftyp":
            p.error("Expected a local MP4 file")
        film = base64.b64encode(opt.original.read_bytes()).decode("ascii")
    parts = {
        "HANDVIEWS": json.dumps(
            hand_views(opt.hand, len(files), (width, height), opt.quality), separators=(",", ":")
        ),
        "ORIGINAL": film,
        "TITLE": html.escape(cfg["title"]),
        "FILMLABEL": html.escape(cfg.get("film_label", "成形放映")),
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
    template = (TEMPLATES / "post.html").read_text(encoding="utf-8")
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
