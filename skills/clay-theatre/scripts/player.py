"""Pack a local clay theatre as one offline HTML file. Python 3.9+ and Pillow with WebP."""

import argparse
import base64
import html
import io
import json
import re
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, features

sys.dont_write_bytecode = True
from encode import inspect  # noqa: E402

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "web"
ACTIONS = {"roll", "coil", "lift", "pinch", "stamp", "wind", "float", "spark"}
TIMES = {"sun", "sunset", "moon"}


def validate(cfg, count, details):
    """A milestone is the last held pose. Its neighbour starts from that very same frame."""

    def number(t):
        return type(t) in (float, int)

    def pose(i):
        return type(i) is int and 0 <= i < count

    def word(t):
        return isinstance(t, str) and t.strip()

    def bounds(pts, n):
        return isinstance(pts, list) and len(pts) == n and all(number(v) and 0 <= v <= 1 for v in pts)

    if not isinstance(cfg, dict) or not all(word(cfg.get(n)) for n in ("title", "subtitle", "alt")):
        raise ValueError("Provide a title, subtitle and alt text")
    if not number(cfg.get("rate")) or not 1 <= cfg["rate"] <= 30:
        raise ValueError("Provide the number of poses per second")
    if not number(cfg.get("arc", 28)) or not 1 <= cfg.get("arc", 28) <= 90:
        raise ValueError("arc must be in 1..90")
    times = cfg.get("views")
    if not isinstance(times, list) or not 1 <= len(times) <= 3:
        raise ValueError("Define one to three view presets")
    for v in times:
        if (
            not isinstance(v, dict)
            or not pose(v.get("pose"))
            or ("from" in v and (not pose(v["from"]) or v["from"] > v["pose"]))
            or not word(v.get("name"))
            or v.get("icon") not in TIMES
        ):
            raise ValueError("Each view has a name, an in-range pose and a sun, sunset or moon icon")
    stages = cfg.get("stages")
    if not isinstance(stages, list) or not 1 <= len(stages) <= 9:
        raise ValueError("Use between 1 and 9 gestures")
    a = 0
    for st in stages:
        if not isinstance(st, dict) or not (word(st.get("name")) and word(st.get("tip"))):
            raise ValueError("Each gesture needs a name and a tip")
        if "release" in st and not word(st["release"]):
            raise ValueError("Use a short text for the pressure release cue")
        if not (pose(st.get("end")) and pose(st.get("hit")) and a < st["hit"] <= st["end"]):
            raise ValueError("Hit and end must follow the previous action")
        if (
            not bounds(st.get("xy"), 2)
            or st.get("action") not in ACTIONS
            or not re.fullmatch(r"#[a-fA-F0-9]{6}", st.get("color", ""))
        ):
            raise ValueError("Check action type, normalized guide point and colour")
        a = st["end"]
    if a != count - 1:
        raise ValueError("End the last gesture on the last pose")
    if details:
        de = cfg.get("details", [])
        if (
            not isinstance(de, list)
            or len(de) != details
            or not all(isinstance(t, list) and len(t) == 2 and all(map(word, t)) for t in de)
        ):
            raise ValueError("Supply one title and caption for each detail")
        idx = cfg.get("defaultDetail", 0)
        if type(idx) is not int or not 0 <= idx < details:
            raise ValueError("Invalid detail index")
        prev = -1
        for pair in cfg.get("cuts", []):
            if (
                not isinstance(pair, list)
                or len(pair) != 2
                or not pose(pair[0])
                or pair[0] <= prev
                or type(pair[1]) is not int
                or not 0 <= pair[1] < details
            ):
                raise ValueError("Use increasing [pose, detail] pairs for cuts")
            prev = pair[0]
        for view in times:
            i = view.get("defaultDetail", idx)
            if type(i) is not int or not 0 <= i < details:
                raise ValueError("Each view needs a valid default detail")
            for target in view.get("targets", []):
                if (
                    not isinstance(target, list)
                    or len(target) < 4
                    or type(target[0]) is not int
                    or not 0 <= target[0] < details
                    or not bounds(target[1:3], 2)
                    or not min(target[1:3]) > 0
                    or not all(bounds(pair, 2) for pair in target[3:])
                ):
                    raise ValueError("Use a detail, two positive radii and one or more normalized points")
        for b in cfg.get("map", []):
            if (
                not isinstance(b, list)
                or len(b) != 5
                or not bounds(b[:4], 4)
                or b[0] >= b[2]
                or b[1] >= b[3]
                or type(b[4]) is not int
                or not 0 <= b[4] < details
            ):
                raise ValueError("Use normalized x0, y0, x1, y1 and a valid detail index")
    else:
        cfg["map"] = []
        cfg["details"] = []
        cfg["defaultDetail"] = 0


def image_data(path, size, quality):
    with Image.open(path) as img, io.BytesIO() as at:
        pic = img.convert("RGB")
        if pic.size != size:
            pic = pic.resize(size, Image.Resampling.LANCZOS)
        pic.save(at, format="WEBP", quality=quality, method=4)
        return base64.b64encode(at.getvalue()).decode("ascii")


def soundtrack(path, seconds):
    if not path:
        return ""
    with wave.open(str(path), "rb") as src:
        if src.getsampwidth() != 2 or src.getnchannels() not in (1, 2) or src.getcomptype() != "NONE":
            raise ValueError("Use mono or stereo 16-bit PCM WAV")
        if abs(src.getnframes() / src.getframerate() - seconds) > 0.001:
            raise ValueError("WAV duration must match the picture")
        if len(src.readframes(src.getnframes())) != src.getnframes() * src.getnchannels() * 2:
            raise ValueError("Audio data is incomplete")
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
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--config", type=Path, default=ASSETS / "paris.json")
    ap.add_argument("--hand", type=Path, help="Sparse camera overrides for make mode")
    ap.add_argument("--audio", type=Path)
    ap.add_argument("--day-turn", type=Path)
    ap.add_argument("--dusk-turn", type=Path)
    ap.add_argument("--night-turn", type=Path)
    ap.add_argument("--details", type=Path)
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--turn-width", type=int, default=1440)
    ap.add_argument("--detail-width", type=int, default=1920)
    ap.add_argument("--quality", type=int, default=86)
    ap.add_argument("--jobs", type=int, default=3)
    args = ap.parse_args()
    if args.output.exists() or args.output.suffix.lower() != ".html":
        ap.error("Choose a new HTML file")
    if not features.check("webp"):
        ap.error("This Pillow build has no WebP encoder")
    if not 1 <= args.quality <= 100 or not 1 <= args.jobs <= 8:
        ap.error("Choose quality 1..100 and jobs 1..8")
    cfg = json.loads(args.config.read_text(encoding="utf8"))
    records = {}
    for key, p, sz in (
        ("frames", args.folder, args.width),
        ("day", args.day_turn, args.turn_width),
        ("dusk", args.dusk_turn, args.turn_width),
        ("night", args.night_turn, args.turn_width),
        ("detail", args.details, args.detail_width),
    ):
        if not p:
            continue
        if not 256 <= sz <= 4096:
            ap.error("Choose widths between 256 and 4096")
        files, (w, h) = inspect(p)
        if abs(w * 9 / 16 - h) > 1:
            ap.error("The stage expects 16:9 images")
        if key in ("day", "dusk", "night") and (len(files) < 3 or len(files) % 2 == 0):
            ap.error("The turntable needs left, centre and right views and an odd frame count")
        width = min(sz, w)
        records[key] = (files, (width, round(width * h / w)))
    if args.details:
        records["thumb"] = (records["detail"][0], (208, 117))
    seq, size = records["frames"]
    n = len(seq)
    validate(cfg, n, len(records["detail"][0]) if args.details else 0)
    snd = soundtrack(args.audio, n / cfg["rate"])
    if args.dusk_turn and len(cfg["views"]) != 3:
        ap.error("Use the middle turntable with three view presets")
    if args.night_turn and len(cfg["views"]) < 2:
        ap.error("A second turntable needs at least two presets")
    hero = cfg["views"][0]["pose"]
    parts = {
        "TITLE": html.escape(cfg["title"]),
        "SUBTITLE": html.escape(cfg["subtitle"]),
        "ALT": html.escape(cfg["alt"]),
        "CONFIG": json.dumps(cfg, ensure_ascii=True)
        .replace("<", r"\u003c")
        .replace(">", r"\u003e")
        .replace("&", r"\u0026"),
        "STYLE": (ASSETS / "theatre.css").read_text(encoding="utf8"),
        "SCRIPT": (ASSETS / "theatre.js").read_text(encoding="utf8"),
        "COVER": image_data(seq[hero], size, min(94, args.quality + 4)),
        "AUDIO": snd,
    }
    template = (ASSETS / "theatre.html").read_text(encoding="utf8")
    if (
        set(re.findall(r"@@([A-Z]+)@@", template)) != set(parts) | {"MEDIA"}
        or template.count("@@MEDIA@@") != 1
    ):
        raise ValueError("Player template and packer are not a matching pair")
    head, tail = [re.sub(r"@@([A-Z]+)@@", lambda m: parts[m[1]], t) for t in template.split("@@MEDIA@@")]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with (
        args.output.open("x", encoding="utf-8") as out,
        ThreadPoolExecutor(max_workers=args.jobs) as pool,
    ):
        out.write(head)
        if args.hand:
            alternate = hand_views(args.hand, n, size, args.quality)
            out.write('<script data-reel="hand" type="application/json">')
            json.dump([alternate.get(j) for j in range(n)], out, separators=(",", ":"))
            out.write("</script>\n")
        # Small inert JSON blocks avoid a second full-size copy of the whole page.
        for key, (files, sz) in records.items():
            q = max(
                1,
                min(
                    98,
                    args.quality
                    + {"frames": 0, "detail": 4, "day": -1, "dusk": -1, "night": -1, "thumb": -11}[key],
                ),
            )
            print(key, len(files), sz, flush=True)
            for lo in range(0, len(files), 12):
                buf = list(pool.map(lambda path: image_data(path, sz, q), files[lo : lo + 12]))
                out.write(f'<script data-reel="{key}" type="application/json">')
                json.dump(buf, out, separators=(",", ":"))
                out.write("</script>\n")
        out.write(tail)
    print(
        n,
        "poses •",
        len(cfg["stages"]),
        "gestures •",
        round(args.output.stat().st_size / 1e6, 2),
        "MB",
        flush=True,
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, wave.Error, EOFError) as exc:
        sys.exit(str(exc))
