"""Read a baked scene and inspect the projection of named parts and a soft contact."""

import argparse
import json
import math
import sys
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree


def verts(obj, dg):
    mesh = obj.evaluated_get(dg)
    if mesh.type != "MESH" or not mesh.data.vertices:
        raise ValueError(f"{obj.name} must be a nonempty mesh")
    return [mesh.matrix_world @ v.co for v in mesh.data.vertices]


def bounds(s, obj, dg):
    p = [world_to_camera_view(s, s.camera, v) for v in verts(obj, dg)]
    if min(v.z for v in p) <= 0:
        raise ValueError(f"{obj.name} crosses behind the camera")
    left, right = min(v.x for v in p), max(v.x for v in p)
    bottom, top = min(v.y for v in p), max(v.y for v in p)
    return {
        "box": [round(v, 5) for v in (left, bottom, right, top)],
        "width_at_360": round((right - left) * 360, 2),
        "margin": round(min(left, bottom, 1 - right, 1 - top), 5),
    }


def contact(paw, flap, dg):
    # This tests vertices against the *oriented* nearest surface in world units.
    # Use an outward-facing, closed target mesh. Do not treat it as a collision solver.
    face = flap.evaluated_get(dg)
    tree = BVHTree.FromPolygons(verts(flap, dg), [list(f.vertices) for f in face.data.polygons])

    def gap(point):
        p, n, _, d = tree.find_nearest(point)
        return d if (point - p).dot(n) >= 0 else -d

    return round(min(map(gap, verts(paw, dg))), 6)


def audit(s, hold, audio):
    count, extra = divmod(s.frame_end - s.frame_start + 1, hold)
    if extra or not s.camera or s.render.fps != 24:
        raise ValueError("Expected a whole number of poses and an active 24 fps camera")
    if not s.camera.data.dof.use_dof and not s.camera.data.type == "ORTHO":
        print("Depth of field disabled")
    curves = [
        f
        for a in bpy.data.actions
        for layer in a.layers
        for t in layer.strips
        for bag in t.channelbags
        for f in bag.fcurves
    ]
    if count > 1 and not curves:
        raise ValueError("No baked animation found")
    for f in curves:
        if len(f.keyframe_points) != count or any(
            k.interpolation != "CONSTANT" or k.co.x != s.frame_start + i * hold
            for i, k in enumerate(f.keyframe_points)
        ):
            raise ValueError(f"Unexpected exposure at {f.data_path}")
    if audio:
        strip = s.sequence_editor.strips[0]
        pack = strip.sound.packed_file
        if not pack or s.render.use_sequencer or pack.data != audio.read_bytes():
            raise ValueError("Packed sound differs from source")
    return dict(
        poses=count,
        curves=len(curves),
        hold=hold,
        packed_audio=bool(audio),
        marks={m.name: (m.frame - s.frame_start) // hold for m in s.timeline_markers},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--hold", type=int, default=2)
    parser.add_argument("--poses", type=int)
    parser.add_argument("--range", nargs=2, type=int, metavar=("FIRST", "LAST"))
    parser.add_argument("--part", action="append", default=[])
    parser.add_argument("--contact", nargs=2, metavar=("TIP", "SURFACE"))
    parser.add_argument(
        "--expect-contact",
        nargs=2,
        type=int,
        metavar=("FIRST", "LAST"),
        help="Require exactly one inclusive contact interval in the inspected range",
    )
    parser.add_argument(
        "--max-depth", type=float, help="Largest acceptable soft compression in scene units"
    )
    parser.add_argument(
        "--min-margin", type=float, help="Required projection margin as a fraction of the image"
    )
    parser.add_argument("--post", action="store_true", help="Add Star Post example probes")
    a = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    if not bpy.app.background or not bpy.data.filepath or a.hold < 1:
        parser.error("Load a baked .blend in a clean background process and use a positive hold")
    s = bpy.context.scene
    report = audit(s, a.hold, a.audio)
    if a.poses and a.poses != report["poses"]:
        raise ValueError("Unexpected pose count")
    if a.post:
        a.range = a.range or (182, 201)
        a.part += ["Sole", "Sole.001", "Long ear", "Long ear.001", "Paw.001", "Ochre flap"]
        a.contact = a.contact or ("Paw.001", "Ochre flap")
        a.min_margin = 0 if a.min_margin is None else a.min_margin
        if tuple(a.contact) == ("Paw.001", "Ochre flap") and tuple(a.range) == (182, 201):
            if a.expect_contact is None:
                a.expect_contact = (193, 195)
            if a.max_depth is None:
                a.max_depth = 0.03
    if (a.expect_contact or a.max_depth is not None) and not a.contact:
        parser.error("Use --contact to select the tip and receiving surface")
    if a.max_depth is not None and (not math.isfinite(a.max_depth) or a.max_depth < 0):
        parser.error("Use a finite, nonnegative depth")
    if a.min_margin is not None and (not a.part or not 0 <= a.min_margin < 0.5):
        parser.error("Use --part and a fractional margin from 0 to less than .5")
    failures = []
    if a.part or a.contact:
        start, end = a.range or (0, report["poses"] - 1)
        if not 0 <= start <= end < report["poses"]:
            parser.error("Supply an inclusive, zero-based pose interval within the clip")
        if a.expect_contact and not start <= a.expect_contact[0] <= a.expect_contact[1] <= end:
            parser.error("Expected contact must lie within the inspected pose range")
        evidence = {}
        for n in range(start, end + 1):
            s.frame_set(s.frame_start + n * a.hold)
            dg = bpy.context.evaluated_depsgraph_get()
            row = {k: bounds(s, s.objects[k], dg) for k in a.part}
            if a.contact:
                row["signed_gap"] = contact(*(s.objects[name] for name in a.contact), dg)
            evidence[n] = row
        if a.contact:
            report["contact_poses"] = [n for n, row in evidence.items() if row["signed_gap"] <= 0]
        if a.part:
            report["minimum_margin"] = min(
                row[name]["margin"] for row in evidence.values() for name in a.part
            )
        report["inspection"] = evidence
        if a.contact:
            report["max_depth"] = max(0, -min(row["signed_gap"] for row in evidence.values()))
            if a.expect_contact and report["contact_poses"] != list(
                range(a.expect_contact[0], a.expect_contact[1] + 1)
            ):
                failures.append(
                    f"Expected contact only from {a.expect_contact[0]} through {a.expect_contact[1]}"
                )
            if a.max_depth is not None and report["max_depth"] > a.max_depth:
                failures.append(f"Soft compression exceeded {a.max_depth}")
        if a.min_margin is not None and report["minimum_margin"] < a.min_margin:
            failures.append(f"Projection margin below {a.min_margin}")
    report["failures"] = failures
    print(json.dumps({k: v for k, v in report.items() if k not in ("marks", "inspection")}))
    if a.report:
        a.report.parent.mkdir(parents=True, exist_ok=True)
        a.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    if failures:
        raise ValueError(" / ".join(failures))


if __name__ == "__main__":
    main()
