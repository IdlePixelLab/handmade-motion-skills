"""Star Post in six needle strokes. 18 seconds at 12 poses per second."""

from math import sin, cos
from mathutils import Vector
from star_cues import POSES, TIME, WIDE, LETTER, RESPONSE, TOUCH, RETURN, train_clock
from delivery import cinema, actions
from starpost import build as star_post
from wool import look, lerp, smooth
from toolshelf import timber, stylus
from fleece import Lock, TICKS, GREEN, AQUA, PEONY, DEEP, BLOSSOM, pulse, bench
from landscape import Parts, valley, brook, grove, railbed
from cast import tops, pip

SEED = 326
ASPECT = 16 / 9
ARRIVAL = 187


def camera_plan(s):
    cam = s.track(s.camera_object, "location", "rotation_euler")
    dof = s.track(cam.data.dof, "focus_distance", "aperture_fstop")
    wide = Vector((1.135, -24.997, 7.696))
    centre = Vector((0.129, 0, 2.75))
    pip = Vector((4.036, -3.296, 1.84))
    stop = Vector((0, -1.696, 2.32))

    def pose(i):
        unfold = smooth(10, 50, i)
        second = smooth(41, 83, i)
        opening = Vector((0.394, -9.848, 10.207))
        middle = Vector((-2.326, -19.483, 10.168))
        u = smooth(108.18, 125.992, i) * (1 - smooth(136.68, 155, i))
        a = smooth(75, 101, i) * (1 - smooth(103, 119.48, i))
        eye = opening.lerp(middle, unfold).lerp(wide, second)
        target = Vector((0.02, 0.029, 0.301)).lerp((-0.672, 0.48, 1.244), unfold).lerp(centre, second)
        eye.x += 1.27 * a
        eye.y -= 0.781 * a
        target.x += 0.966 * a
        focus = Vector((0, 0.08, 0.36)).lerp((-1.66, -0.42, 0.623), unfold)
        focus = focus.lerp((-1.091, 1.171, 2.871), smooth(44, 69, i))
        focus = focus.lerp((0.372, 0.429, 2.146), smooth(83, 105, i))
        focus = focus.lerp(stop, smooth(111, 141, i))
        eye = eye.lerp((4.317, -15.625, 5.007), u)
        target = target.lerp((3.32, -2.669, 1.765), u)
        focus = focus.lerp(pip, u)
        cam.location = eye
        look(cam, target)
        dof.focus_distance = abs((focus - eye).dot((target - eye).normalized()))
        dof.aperture_fstop = lerp(0.858, 0.394, unfold) + 0.23 * u - 0.132 * smooth(130, 154, i)

    return pose


def build(s):
    if s.shot not in ("main", "workshop"):
        raise ValueError("Use main for the film or workshop for the six-stroke player")
    base_pose = star_post(s)
    parts = Parts(s)
    old_cues = [
        (0, "空绣绷"),
        (6, "草绿长绒"),
        (16, "① 草地"),
        (28, "卷起山谷"),
        (36, "② 小溪"),
        (46, "桥板"),
        (58, "③ 城堡"),
        (74, "玫瑰窗"),
        (81, "④ 尖顶"),
        (93, "星星落定"),
        (103, "⑤ 花树"),
        (116, "绣出车轨"),
        (128, "⑥ 小邮差"),
        (138, "竖耳"),
        (146, "戴帽"),
    ]
    cues = [(round(TIME.frame(v)), name) for v, name in old_cues]
    cues.extend(
        [
            (WIDE, "邮车进站"),
            (LETTER, "信封上的星"),
            (RESPONSE, "邮差低头"),
            (TOUCH, "轻拍邮包"),
            (RETURN, "挥手回应"),
            (POSES - 1, "邮车停靠"),
        ]
    )
    for i, name in cues:
        s.scene.timeline_markers.new(name, frame=1 + i * s.opt.hold)
    with s.layer("01 • The embroidery hoop"):
        wood = timber(s)
        make_bed = bench(s, wood)
    with s.layer("02 • Needles and carded wool"):
        pen = stylus(s, wood)
        s.track(pen, "scale")
        locks = [
            Lock(
                s,
                "Meadow",
                16,
                GREEN,
                (-9.574, -0.436, 1.319),
                (0.028, 0.014, 0.995),
                (0.00, 0.017, -0.86),
                (1.203, 0.961, 0.806),
                tilt=0.208,
                lead=15.18,
                drop=7.96,
                loft=0.487,
                dense=1.792,
                number=5,
                shade="#C2D958",
                end_scale=(2.18, 1.917, 0.112),
            ),
            Lock(
                s,
                "Brook",
                36,
                AQUA,
                (-14.687, -1.918, 1.786),
                (-2.74, -0.929, 0.631),
                (-0.59, -0.766, -0.59),
                (1.467, 0.678, 0.533),
                tilt=0.042,
                lead=13.96,
                drop=8.602,
                loft=0.448,
                number=4,
                shade="#84D6DA",
                end_scale=(2.179, 0.922, 0.172),
                spin=0.095,
            ),
            Lock(
                s,
                "Castle",
                58,
                PEONY,
                (17.651, -0.116, 3.137),
                (-1.018, 1.54, 1.624),
                (-1.021, 1.714, 0.874),
                (1.622, 1.11, 1.157),
                tilt=-0.27,
                lead=14.12,
                drop=10.76,
                loft=0.66,
                number=6,
                shade="#FFCEAE",
                end_scale=(0.619, 0.446, 0.401),
                dense=1.69,
                bow=0.846,
            ),
            Lock(
                s,
                "Lapis",
                81,
                DEEP,
                (-13.557, 2.458, 6.327),
                (-1.426, 3.361, 5.201),
                (-1.424, 3.386, 4.745),
                (0.883, 0.776, 0.59),
                tilt=0.15,
                lead=13.83,
                drop=7.112,
                loft=0.381,
                number=3,
                shade="#6FBBEA",
                end_scale=(0.559, 0.467, 0.342),
                dense=1.712,
                bow=0.46,
            ),
            Lock(
                s,
                "Peach",
                103,
                BLOSSOM,
                (14.667, 0.06, 2.21),
                (6.882, 1.465, 1.063),
                (7.249, 1.604, 2.775),
                (1.317, 1.012, 0.937),
                tilt=-0.166,
                lead=12.826,
                drop=10.12,
                loft=0.542,
                number=4,
                shade="#FFD5B3",
                end_scale=(0.71, 0.647, 0.565),
                dense=1.474,
                bow=1.425,
            ),
        ]
        west = Lock(
            s,
            "Peach • west",
            106,
            "#FF9CA3",
            (-15.828, 0.23, 2.218),
            (-6.757, 1.449, 1.069),
            (-7.148, 1.547, 2.726),
            (1.204, 0.985, 0.883),
            tilt=0.12,
            lead=14.53,
            drop=10.16,
            loft=0.494,
            number=3,
            end_scale=(0.727, 0.712, 0.548),
            dense=1.45,
            bow=1.31,
        )
    with s.layer("03 • Rolled hems and waking scenery"):
        layers = [valley(parts), brook(parts), grove(parts), railbed(parts), tops(parts)]
        carrier = pip(parts)
        train = parts.pivot(
            "Offstage • the first train",
            parts.grab(
                "The little engine",
                "Mail wagon 0",
                "Mail wagon 1",
                "Flexible drawbar",
                "Puff 0",
                "Puff 1",
                "Puff 2",
                "Puff 3",
            ),
            props=("location",),
        )
        guide = camera_plan(s)
        answer = actions(parts)
        film = cinema(s)

    def pose(t):
        j = round(t * POSES)
        i = TIME.action(j)
        # The last section runs in the original train's 96-pose phase.
        base_pose(((train_clock(j) - ARRIVAL) % 96) / 96, wind=((i - ARRIVAL) % 96) / 96)
        train.location.z = -5.371 * (1 - smooth(149.58, 154.812, i))
        guide(i)
        make_bed(i)
        for apply in layers:
            apply(i)
        places = [o.pose(i) for o in locks]
        west.pose(i)
        places.append(carrier(i))
        answer(j)
        film(j, i)
        which = min(range(len(TICKS)), key=lambda n: abs(TICKS[n] - i))
        h = TICKS[which]
        w = (1.26, 1.579, 1.736, 1.665, 1.745, 1.307)[which]
        p = places[which]
        f = pulse(i, h)
        v = smooth(h - 8.136, h - 3.093, i) * (1 - smooth(h + 2.456, h + 7.84, i))
        tilt = (0.195, -0.241, 0.204, -0.169, -0.305, 0.214)[which]
        pitch = -0.099 + 0.04 * cos(i * 0.841)
        q = 0.69 + 0.009 * cos(i) - 0.904 * f + 9.374 * (1 - v)
        pen.location = (p.x + tilt * q, p.y - pitch * q, p.z + q)
        pen.rotation_euler = (pitch, tilt + 0.055 * sin((i - h) * 0.667), 0.121 * i)
        pen.scale = (w, w, w)

    return pose
