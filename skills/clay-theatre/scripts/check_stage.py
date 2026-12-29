"""Audit a baked clay scene in Blender. Check every shape key in local coordinates."""

import argparse
import json
import sys
from pathlib import Path
import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets" / "lib"))
from knead import profile_volume  # noqa: E402


def measure(s, hold, count):
    # Cache the packed surfaces. Translating a rigid part, turning it or planting it
    # through a parent does not change the volume of its own clay blank.
    chunks = []
    for obj in s.objects:
        if obj.type != "MESH" or not obj.data.shape_keys or "Press map" not in obj.data.attributes:
            continue
        xyz, vol = profile_volume(obj)
        rest = vol(xyz)
        assert rest > 1e-9, obj.name
        delta = []
        for key in list(obj.data.shape_keys.key_blocks)[1:]:
            shape = np.empty(xyz.shape, np.float32)
            key.data.foreach_get("co", shape.ravel())
            delta.append((key, shape - xyz))
        chunks.append((obj, xyz, vol, rest, delta, {}))
    worst = (0, "", 0)
    samples = 0
    for p in range(count):
        s.frame_set(1 + p * hold)
        for obj, xyz, vol, rest, keys, computed in chunks:
            v = tuple(k.value for k, _ in keys)
            if v not in computed:
                d = xyz.copy()
                for u, (_, change) in zip(v, keys):
                    if u:
                        d += u * change
                computed[v] = vol(d) / rest
            diff = abs(computed[v] * abs(float(np.prod(obj.scale))) - 1)
            if diff > worst[0]:
                worst = (diff, obj.name, p)
            samples += 1
    return dict(blanks=len(chunks), checked=samples, worstError=worst[0], name=worst[1], pose=worst[2])


def pressure(s, hold, count, name, before, press, rest):
    """A circular stamp, with the tool approaching from local +Z.
    Measure the center of the clay floor separately from the displaced edge.
    """
    if not 0 <= before < press < rest < count:
        raise ValueError("Choose three ordered, zero-based poses in the shot")
    obj = s.objects.get(name)
    if not obj or obj.type != "MESH":
        raise ValueError(f"Unknown mesh {name}")
    rows = []
    for p in (before, press, rest):
        s.frame_set(1 + hold * p)
        mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        xyz = np.empty((len(mesh.data.vertices), 3), dtype=np.float32)
        mesh.data.vertices.foreach_get("co", xyz.ravel())
        xyz *= np.asarray(mesh.scale, dtype=np.float32)
        r = np.hypot(xyz[:, 0], xyz[:, 1])
        center = xyz[r <= r.max() * 0.36, 2]
        if not center.size:
            raise ValueError("Need a filled disc with vertices under the tool")
        rows.append(
            dict(pose=p, radius=float(r.max()), floor=float(center.max()), edge=float(xyz[:, 2].max()))
        )
    b, p, r = rows
    if not (
        b["radius"] < r["radius"] < p["radius"]
        and p["floor"] < r["floor"] < b["floor"]
        and p["edge"] > p["floor"]
        and r["edge"] > r["floor"]
    ):
        raise ValueError(f"Expected a displaced rim with a partial recovery, got {rows}")
    return dict(name=name, stages=rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--hold", type=int, default=2)
    ap.add_argument("--report", type=Path)
    ap.add_argument("--audio", type=Path)
    ap.add_argument("--poses", type=int)
    ap.add_argument(
        "--rim",
        nargs=4,
        metavar=("MESH", "BEFORE", "PEAK", "REST"),
        help="Check the free lip of a circular stamp",
    )
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    if not bpy.app.background or not bpy.data.filepath:
        ap.error("Load the baked .blend in a new background process")
    s = bpy.context.scene
    if a.hold <= 0:
        ap.error("Use a positive hold")
    count = (s.frame_end - s.frame_start + 1) // a.hold
    assert (s.frame_start, s.frame_end, s.render.fps) == (1, count * a.hold, 24)
    if a.poses:
        assert count == a.poses
    assert s.render.engine == "CYCLES" and s.camera and not s.render.use_motion_blur
    assert not bpy.data.libraries
    paths = [
        im.name for im in bpy.data.images if im.source == "FILE" and not im.packed_file and im.filepath
    ]
    assert not paths, paths
    fx = None
    if a.audio:
        fx = s.sequence_editor.strips[0]
        assert fx.sound.packed_file and fx.sound.packed_file.data == a.audio.read_bytes()
        assert not s.render.use_sequencer
    curves = [
        f
        for act in bpy.data.actions
        for layer in act.layers
        for st in layer.strips
        for bag in st.channelbags
        for f in bag.fcurves
    ]
    if count > 1:
        assert curves and all(len(f.keyframe_points) == count for f in curves)
        assert all(
            k.interpolation == "CONSTANT" and k.co.x == 1 + a.hold * i
            for f in curves
            for i, k in enumerate(f.keyframe_points)
        )
    report = dict(
        count=count,
        hold=a.hold,
        frames=s.frame_end,
        dimensions=[s.render.resolution_x, s.render.resolution_y],
        objects=len(s.objects),
        fps=s.render.fps,
        samples=s.cycles.samples,
        curves=len(curves),
        markers={m.name: m.frame for m in s.timeline_markers},
        packedImages=[im.name for im in bpy.data.images if im.packed_file],
        waveBytes=fx.sound.packed_file.size if fx else 0,
    )
    report["shapes"] = measure(s, a.hold, count)
    if a.rim:
        report["pressure"] = pressure(s, a.hold, count, a.rim[0], *map(int, a.rim[1:]))
    print(json.dumps(report, ensure_ascii=False), flush=True)
    if a.report:
        a.report.parent.mkdir(parents=True, exist_ok=True)
        a.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    assert report["shapes"]["worstError"] < 0.00001
    print("PASS held animation, local clay volume, camera and packed files", flush=True)


if __name__ == "__main__":
    main()
