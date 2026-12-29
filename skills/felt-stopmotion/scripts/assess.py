"""Inspect original stills or pose sequences. Python 3, Pillow and NumPy. Does not change any image."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
from encode import inspect  # noqa: E402  (avoid writing bytecode to a shared kit)


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("source", type=Path)
    a.add_argument("--loop", action="store_true")
    a.add_argument("--count", type=int)
    a.add_argument("--region", type=int, nargs=4, metavar=("X", "Y", "WIDTH", "HEIGHT"))
    a.add_argument("--json", type=Path)
    a.add_argument("--strict", action="store_true")
    arg = a.parse_args()
    if arg.source.is_dir():
        files, wh = inspect(arg.source)
    else:
        files = [arg.source]
    if arg.count is not None and len(files) != arg.count:
        raise ValueError(f"Expected {arg.count} poses, got {len(files)}")
    report = {"count": len(files), "warnings": []}
    warn = report["warnings"].append
    frames = []
    stats = []
    exact = []
    first = None
    last = None
    for i, f in enumerate(files):
        with Image.open(f) as image:
            if i == 0:
                report["size"] = list(image.size)
            if arg.region:
                x, y, w, h = arg.region
                if x < 0 or y < 0 or w < 2 or h < 2 or x + w > image.width or y + h > image.height:
                    raise ValueError("Region must lie within the frame")
                image = image.crop((x, y, x + w, y + h))
            small = image.convert("RGB")
            small.thumbnail((400, 400), Image.Resampling.BOX)
            rgb = np.asarray(small, dtype=np.float32)
            Y = rgb[:, :, 0] * 0.2126 + rgb[:, :, 1] * 0.7152 + rgb[:, :, 2] * 0.0722
            if last is not None and np.array_equal(rgb, last):
                exact.append(i)
            if first is None:
                first = rgb
            last = rgb
            frames.append(Y)
            stats.append(
                [
                    Y.mean(),
                    (rgb.min(axis=2) > 249).mean() * 100,
                    (Y < 8).mean() * 100,
                    np.percentile(Y, 95) - np.percentile(Y, 5),
                ]
            )
    s = np.asarray(stats)
    report.update(
        meanLuma=round(float(s[:, 0].mean()), 1),
        peakWhitePct=round(float(s[:, 1].max()), 2),
        peakBlackPct=round(float(s[:, 2].max()), 2),
        medianLumaSpan=round(float(np.median(s[:, 3])), 1),
    )
    if s[:, 1].max() > 5:
        warn("Large white patches. Check whether light fibre detail was lost.")
    if s[:, 2].max() > 25:
        warn("Extensive near-black. Review shadow detail and the intended night palette.")
    if np.median(s[:, 3]) < 59:
        warn("Low value range. Check silhouette against the backdrop at thumbnail size.")
    if len(files) > 1:
        A = np.stack(frames)
        D = np.abs(np.diff(A, axis=0)).mean(axis=(1, 2))
        cut = float(np.abs(A[-1] - A[0]).mean())
        report["stepMedian"] = round(float(np.median(D)), 3)
        report["stepP95"] = round(float(np.percentile(D, 95)), 3)
        report["largestStepToPose"] = int(np.argmax(D) + 1)
        report["stepMax"] = round(float(D.max()), 3)
        report["largestExposureStep"] = round(float(np.max(np.abs(np.diff(s[:, 0])))), 3)
        report["repeatAtThumbnailSize"] = exact
        if arg.loop:
            report["lastToFirst"] = round(cut, 3)
            if cut > max(1.75 * float(np.percentile(D, 95)), 1.0):
                warn("Loop cut moves more than a normal step. Review the wrap and periodic poses.")
        if len(exact) > len(files) * 0.7:
            warn("Most poses are identical at thumbnail size. Verify motion or intentional holds.")
        if report["largestExposureStep"] > 14:
            warn("Exposure jump. Inspect light changes or a deliberate edit.")
        if D.max() > max(2.9 * np.percentile(D, 95), 3):
            warn("Review the largest jump for a pop.")
    text = json.dumps(report, ensure_ascii=False, indent=2)
    print(text)
    if arg.json:
        if arg.json.suffix.lower() != ".json":
            raise ValueError("Report path should end in .json")
        arg.json.parent.mkdir(parents=True, exist_ok=True)
        arg.json.write_text(text + "\n", encoding="utf-8")
    if arg.strict and report["warnings"]:
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError) as e:
        sys.exit(str(e))
