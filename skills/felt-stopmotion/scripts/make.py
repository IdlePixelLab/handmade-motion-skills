"""Build the six-stroke Star Post in a new directory. Run with external Python, not Blender's console."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "scripts"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path, help="New working directory, including PNG poses")
    ap.add_argument(
        "--final", action="store_true", help="Production settings. Start with the default small version."
    )
    ap.add_argument(
        "--study", action="store_true", help="Only render key poses and save the silent timeline"
    )
    ap.add_argument(
        "--movie", action="store_true", help="Also export an H.264 MP4 with your local FFmpeg"
    )
    ap.add_argument("--blender", default="blender", help="Path to a Blender 5 executable")
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument(
        "--reserve-gib",
        type=float,
        default=0,
        help="Minimum disk space to leave free before rendering each PNG",
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="Show the full invocation list without writing or executing",
    )
    a = ap.parse_args()
    if a.movie and a.study:
        ap.error("Use --movie with a full build and --study for isolated poses")
    dst = a.output.resolve()
    scene = ROOT / "assets" / "scenes" / "premiere.py"
    sys.path[:0] = [str(scene.parent), str(ROOT / "assets" / "lib")]
    sys.dont_write_bytecode = True
    from star_cues import POSES, HITS, LETTER, RESPONSE, TOUCH, RETURN
    import json

    cfg = json.loads((ROOT / "assets" / "workshop" / "six.json").read_text(encoding="utf-8"))
    if (
        list(HITS) != cfg["impacts"]
        or POSES - 1 != cfg["rest"][-1]
        or [b[0] for b in cfg["beats"]] != [LETTER, RESPONSE, TOUCH, RETURN]
    ):
        ap.error("The cue sheet and hand-mode chapter points differ")
    app = shutil.which(a.blender)
    if not app and a.blender == "blender" and sys.platform == "darwin":
        app = shutil.which("/Applications/Blender.app/Contents/MacOS/Blender")
    if not a.dry_run:
        if not app:
            ap.error("Pass --blender followed by the path to the Blender executable")
        if a.movie and not shutil.which(a.ffmpeg):
            ap.error("Pass --ffmpeg followed by the path to the FFmpeg executable")
        if not a.study:
            try:
                import numpy  # noqa: F401
                from PIL import features
            except ImportError:
                ap.error("The build needs NumPy and Pillow in your external Python environment")
            if not features.check("webp"):
                ap.error("Pillow must include a WebP encoder")
        if dst.exists():
            ap.error("Choose a new output directory. Existing runs are left in place.")
        dst.mkdir(parents=True)
    blender = [
        app or a.blender,
        "--background",
        "--factory-startup",
        "--disable-autoexec",
        "-noaudio",
        "--python-exit-code",
        "1",
    ]
    python = [sys.executable, "-B"]
    raw = dst / "media"
    sound = raw / "foley.wav"
    n = POSES
    stage = dst / "post.blend"
    base = raw / "silent.blend"
    clip = raw / "main"
    hand = raw / "hand"

    def call(*args):
        cmd = list(map(str, args))
        print("•", subprocess.list2cmdline(cmd), flush=True)
        if not a.dry_run:
            subprocess.run(cmd, check=True)

    def render(folder, shot, args, poses="all"):
        call(
            *blender,
            "-P",
            S / "render.py",
            "--",
            scene,
            "--shot",
            shot,
            "--out",
            folder,
            "--frames",
            poses,
            "--report",
            raw / (shot + ".json"),
            "--reserve-gib",
            a.reserve_gib,
            *args,
        )

    proof = ["--preset", "proof"]
    film = ["--preset", "film", "--density", 1.04, "--detail", 1] if a.final else proof
    if a.study:
        render(
            clip, "main", [*film, "--save", stage], "0,14,53,76,89,123,140,146,150,171,182,193,196,215"
        )
        return
    call(*python, S / "premiere_foley.py", sound)
    render(clip, "main", [*film, "--save", base])
    call(*blender, base, "-P", S / "pack_audio.py", "--", sound, stage, "--open-frame", 391)
    call(
        *blender,
        stage,
        "-P",
        S / "check_stage.py",
        "--",
        "--poses",
        n,
        "--post",
        "--audio",
        sound,
        "--report",
        raw / "audit.json",
    )
    call(*python, S / "assess.py", clip, "--count", n, "--json", raw / "images.json")
    if a.movie:
        call(
            *python,
            S / "encode.py",
            clip,
            dst / "post.mp4",
            "--audio",
            sound,
            "--count",
            n,
            "--ffmpeg",
            a.ffmpeg,
            "--crf",
            14,
        )
    work = ["--preset", "preview", "--width", 1440, "--density", 0.74, "--detail", 1, "--samples", 12]
    render(hand, "workshop", work if a.final else proof, "70:91,117:150")
    call(
        *python,
        S / "post.py",
        clip,
        dst / "post.html",
        "--audio",
        sound,
        "--hand",
        hand,
        "--width",
        1440,
        "--quality",
        86,
    )
    if not a.dry_run:
        print("Open", dst / "post.html")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as e:
        sys.exit(str(e))
