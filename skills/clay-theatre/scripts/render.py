"""Run with Blender --background --factory-startup --python-exit-code 1 -P scripts/render.py -- ..."""

import argparse
import struct
import json
import random
import shutil
import math
import runpy
import sys
import time
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "assets/lib"))
from clay import Studio  # noqa: E402  (local kit library)


def complete_png(path, width, height):
    """Do not accept partial files left by an interrupted render."""
    if not path.is_file():
        return False
    with path.open("rb") as fp:
        header = fp.read(24)
        if (
            len(header) != 24
            or not header.startswith(b"\x89PNG\r\n\x1a\n")
            or header[12:16] != b"IHDR"
            or struct.unpack(">II", header[16:24]) != (width, height)
        ):
            return False
        fp.seek(-12, 2)
        return fp.read() == b"\x00\x00\x00\x00IEND\xaeB\x60\x82"


def cli():
    a = argparse.ArgumentParser(
        description="Build a clay diorama in an empty Blender process and render held poses."
    )
    a.add_argument("scene", type=Path)
    a.add_argument("--out", type=Path, required=True, help="Dedicated folder for PNGs")
    a.add_argument(
        "--frames", default="0", help="Pose 0, a comma list, a half-open range such as 0:12, or all"
    )
    a.add_argument("--preset", choices=["proof", "preview", "film", "print"], default="preview")
    a.add_argument("--width", type=int)
    a.add_argument("--height", type=int)
    a.add_argument("--samples", type=int)
    a.add_argument("--grain", type=float, default=1.0, help="Relief of pores and finger ridges")
    a.add_argument("--detail", type=float)
    a.add_argument("--shot", default="main")
    a.add_argument(
        "--device", default="AUTO", choices=["AUTO", "CPU", "METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"]
    )
    a.add_argument("--save", type=Path, help="Save a portable, keyed .blend")
    a.add_argument(
        "--reserve-gib",
        type=float,
        default=0,
        help="Stop before a still would use the specified free-space reserve",
    )
    a.add_argument("--resume", action="store_true")
    a.add_argument("--no-render", action="store_true")
    a.add_argument("--no-denoise", action="store_true")
    a.add_argument("--no-dof", action="store_true")
    a.add_argument("--hold", type=int, default=2, help="Frames per pose on the 24 fps Blender timeline")
    a.add_argument("--report", type=Path)
    a.add_argument("--seed", type=int)
    return a.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])


def device(mode, s):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    if mode != "CPU":
        for backend in ["METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"] if mode == "AUTO" else [mode]:
            try:
                prefs.compute_device_type = backend
                prefs.refresh_devices()
                available = [d for d in prefs.devices if d.type == backend]
                if available:
                    for d in prefs.devices:
                        d.use = d in available
                    s.cycles.device = "GPU"
                    return backend
            except (ValueError, RuntimeError, TypeError):
                pass
        if mode != "AUTO":
            raise RuntimeError("Requested device unavailable " + mode)
    s.cycles.device = "CPU"
    return "CPU"


def parse_frames(text, N):
    if text == "all":
        return list(range(N))
    out = []
    for token in text.split(","):
        if ":" in token:
            items = [int(s) if s else None for s in token.split(":")]
            out.extend(range(*slice(*items).indices(N)))
        else:
            out.append(int(token))
    if not out or min(out) < 0 or max(out) >= N:
        raise ValueError("Use pose indices in 0.." + str(N - 1))
    return list(dict.fromkeys(out))


def key_poses(st, pose, hold):
    if not pose:
        return
    for i in range(st.motions):
        frm = 1 + i * hold
        pose(i / st.motions)
        for o, channels in st.tracked.items():
            for k in sorted(channels):
                o.keyframe_insert(data_path=k, frame=frm)
    for action in bpy.data.actions:
        if hasattr(action, "layers"):
            curves = [
                f
                for layer in action.layers
                for strip in layer.strips
                for bag in strip.channelbags
                for f in bag.fcurves
            ]
        else:
            curves = action.fcurves
        for f in curves:
            for p in f.keyframe_points:
                p.interpolation = "CONSTANT"
    st.scene.frame_set(1)


def main():
    t = time.perf_counter()
    opt = cli()
    if not bpy.app.background:
        raise RuntimeError("Use a separate Blender background process with --factory-startup")
    if not math.isfinite(opt.reserve_gib) or opt.reserve_gib < 0:
        raise ValueError("Set a nonnegative free space reserve")
    if opt.hold < 1:
        raise ValueError("Hold must be positive")
    src = opt.scene.resolve()
    if not src.exists():
        raise FileNotFoundError(src)
    sys.path.insert(0, str(src.parent))
    spec = runpy.run_path(str(src))
    count = spec["count"](opt.shot) if "count" in spec else spec.get("POSES", 1)
    seed = opt.seed if opt.seed is not None else spec.get("SEED", 17)
    if not isinstance(count, int) or count <= 0:
        raise ValueError("POSES must be a positive integer")
    if not isinstance(seed, int) or seed < 0 or seed > 2147483647:
        raise ValueError("Choose an integer seed between 0 and 2147483647")
    if spec.get("ASPECT", 16 / 9) <= 0:
        raise ValueError("ASPECT must be width divided by height")
    if opt.report and opt.report.suffix.lower() != ".json":
        raise ValueError("The build report must end in .json")
    poses = parse_frames(opt.frames, count)
    W, ns, det = {
        "proof": (896, 6, 0.57),
        "preview": (1280, 12, 0.81),
        "film": (1920, 22, 1.0),
        "print": (3840, 48, 1.16),
    }[opt.preset]
    W = W if opt.width is None else opt.width
    H = round(W / spec.get("ASPECT", 16 / 9)) if opt.height is None else opt.height
    ns = ns if opt.samples is None else opt.samples
    grain = opt.grain
    det = det if opt.detail is None else opt.detail
    if grain < 0 or not 0.2 <= det <= 3 or ns < 1 or W < 32 or H < 32:
        raise ValueError("Invalid render settings")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    dev = device(opt.device, s)
    s.cycles.samples = ns
    s.cycles.use_denoising = not opt.no_denoise
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.use_adaptive_sampling = ns > 8
    s.cycles.adaptive_threshold = 0.037 if opt.preset == "print" else 0.072
    s.cycles.adaptive_min_samples = max(3, int(ns * 0.30))
    s.cycles.max_bounces = 4
    s.cycles.caustics_refractive = False
    s.cycles.caustics_reflective = False
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    s.cycles.transparent_max_bounces = 3
    s.cycles.sample_clamp_indirect = 4
    s.cycles.seed = seed
    s.cycles.use_animated_seed = False
    s.render.resolution_x = W
    s.render.resolution_y = H
    s.render.resolution_percentage = 100
    s.render.use_motion_blur = False
    s.render.fps = 24
    s.render.fps_base = 1
    s.render.use_stamp_filename = False
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "8"
    s.render.image_settings.compression = 15
    s.render.use_persistent_data = len(poses) > 1
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = 0.16
    s.frame_start = 1
    s.frame_end = max(1, count * opt.hold)
    random.seed(seed)
    st = Studio(seed=seed, grain=grain, detail=det, motions=count)
    st.shot = opt.shot
    st.opt = opt
    pose = spec["build"](st)
    if not s.camera:
        raise ValueError("The scene has no camera")
    if opt.no_dof:
        s.camera.data.dof.use_dof = False
    if count > 1 and not callable(pose):
        raise ValueError("With POSES > 1, build(s) must return a pose(t) function")
    if pose and count > 1 and not st.tracked:
        raise ValueError("Register moving objects with st.track()")
    if pose:
        if not opt.save and len(poses) < min(42, count):
            # Scene callbacks are functions of absolute pose. A preview need not bake every key.
            quick = pose
        else:
            quick = None
            key_poses(st, pose, opt.hold)
    else:
        quick = None
    bpy.context.view_layer.update()
    info = {
        "scene": src.stem,
        "poses": count,
        "timelineFrames": count * opt.hold,
        "fps": 24,
        "objects": len(s.objects),
        "tracks": len(st.tracked),
        "deformations": st.deforms,
        "callbacks": len(st.events),
        "samples": ns,
        "grain": grain,
        "width": W,
        "height": H,
        "device": dev,
        "buildSeconds": round(time.perf_counter() - t, 3),
    }
    print("CLAY", json.dumps(info), flush=True)
    if opt.report:
        opt.report.parent.mkdir(parents=True, exist_ok=True)
        opt.report.write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    if opt.save:
        if opt.save.suffix.lower() != ".blend":
            raise ValueError("Use .blend for --save")
        opt.save.parent.mkdir(parents=True, exist_ok=True)
        s.render.filepath = "//renders/pose-"
        s.frame_set(1)
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == "VIEW_3D":
                    space = area.spaces.active
                    space.overlay.show_overlays = False
                    space.shading.color_type = "MATERIAL"
                    space.region_3d.view_perspective = "CAMERA"
                    space.region_3d.view_camera_zoom = 12
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(opt.save.resolve()), compress=True)
    if opt.no_render:
        return
    opt.out.mkdir(exist_ok=True, parents=True)
    for j, i in enumerate(poses):
        f = opt.out.resolve() / ("pose-%03d.png" % i)
        if opt.resume and complete_png(f, W, H):
            print("RESUME", f.name, flush=True)
            continue
        if opt.reserve_gib:
            free = shutil.disk_usage(f.parent).free
            # Reserve a conservative allowance for the still plus encoder overhead.
            if free < opt.reserve_gib * 1024**3 + 8 * W * H + 8 * 1024**2:
                raise OSError(f"Stopped before {f.name} to keep {opt.reserve_gib:g} GiB free")
        start = time.perf_counter()
        s.frame_set(1 + opt.hold * i)
        if quick:
            quick(i / st.motions)
        s.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        print("SHOT %d/%d %s %.2fs" % (j + 1, len(poses), f.name, time.perf_counter() - start), flush=True)
    print("ELAPSED %.2f" % (time.perf_counter() - t), flush=True)


if __name__ == "__main__":
    main()
