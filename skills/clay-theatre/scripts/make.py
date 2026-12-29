"""Build a complete example in a new directory. Run with external Python, not Blender's console."""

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
    ap.add_argument("--example", choices=["berry", "paris"], default="berry")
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
    name = a.example
    park = name == "paris"
    n = 264 if park else 36
    scene = ROOT / "assets" / "scenes" / (name + ".py")
    book = ROOT / "assets" / "web" / (name + ".json")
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
    audio = ["--audio", sound] if park else []
    stage = dst / (name + ".blend")
    base = raw / "silent.blend" if park else stage
    clip = raw / "main"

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
            raw / ("prints.json" if folder.name == "prints" else shot + ".json"),
            "--grain",
            1.085 if park else 0.87,
            "--reserve-gib",
            a.reserve_gib,
            *args,
        )

    proof = ["--preset", "proof"]
    final = ["--preset", "film"] if park else ["--preset", "preview", "--width", 1024, "--samples", 10]
    if a.study:
        indices = "0,12,46,69,94,103,119,123,127,130,196,216,255" if park else "0,11,19,29,35"
        render(clip, "main", [*(final if a.final else proof), "--save", stage], indices)
        return
    if park:
        call(*python, S / "foley.py", sound)
    render(clip, "main", [*(final if a.final else proof), "--save", base])
    if park:
        call(*blender, base, "-P", S / "pack_audio.py", "--", sound, stage, "--open-frame", 393)
    call(
        *blender,
        stage,
        "-P",
        S / "check_stage.py",
        "--",
        "--poses",
        n,
        *audio,
        *(["--rim", "Disc for the stamp", 119, 123, 127] if park else []),
        "--report",
        raw / "audit.json",
    )
    call(*python, S / "assess.py", clip, "--count", n, "--json", raw / "images.json")
    if a.movie:
        call(
            *python,
            S / "encode.py",
            clip,
            dst / (name + ".mp4"),
            *audio,
            "--count",
            n,
            "--ffmpeg",
            a.ffmpeg,
            "--crf",
            15,
        )
    extra = []
    if park:
        # The film follows the train. In hand mode the touch regions stay on the workbench.
        render(
            raw / "hand",
            "workshop",
            ["--preset", "preview", "--width", 1440, "--detail", 1, "--samples", 12]
            if a.final
            else proof,
            "91:134,200:223",
        )
        extra.extend(["--hand", raw / "hand"])
        for key in ("day", "dusk", "night"):
            turn = ["--preset", "preview", "--width", 1280, "--detail", 1, "--samples", 9]
            render(raw / key, "turn-" + key, turn if a.final else proof)
            extra.extend(["--" + key + "-turn", raw / key])
        render(raw / "details", "details", final if a.final else proof)
        extra.extend(["--details", raw / "details"])
        if a.final:
            render(dst / "prints", "main", ["--preset", "print", "--detail", 1.12], "196,255")
    if park and a.final:
        extra.extend(["--width", 1440, "--turn-width", 1280, "--detail-width", 1600, "--quality", 84])
    call(*python, S / "player.py", clip, dst / (name + ".html"), "--config", book, *audio, *extra)
    if not a.dry_run:
        print("Open", dst / (name + ".html"))


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as e:
        sys.exit(str(e))
