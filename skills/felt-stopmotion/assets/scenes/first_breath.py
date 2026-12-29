"""A little ball of wool wakes up. Nine seconds, held on twos.
The two beads have continuous routes from the workbench. Phase is always absolute.
"""

from math import cos, pi, sin

import bpy
import numpy as np
from felting import Batting, ratchet, settle, strike
from mathutils import Vector
from wool import T, clamp, ring, smooth, softened
from worktable import stage

ASPECT = 16 / 9
SEED = 872
POSES = 108
HITS = (22, 28, 34, 40, 46)
CREAM = "#FFEAD0"
PEARL = "#FFF4DF"
INK = "#462537"
TIP = "#B65540"


def world(group, p):
    return group.location + group.rotation_euler.to_matrix() @ (Vector(p) * group.scale)


def mixvec(a, b, t):
    return Vector(a).lerp(Vector(b), t)


def arc(a, b, t, h):
    c = mixvec(a, b, t)
    c.z += 4 * t * (1 - t) * h
    return c


def stylus(s, wood):
    pen = s.track(s.group("01 • Felting needle"), "location", "rotation_euler")
    s.lathe(
        "Barbed steel",
        (0, 0, 0),
        [(0.002, 0), (0.014, 0.097), (0.0168, 0.466), (0.022, 0.521), (0.024, 0.999)],
        "#ABB2AE",
        pen,
        sides=16,
        wobble=0,
        kind="brass",
        fuzz=None,
    )
    for z in [0.155, 0.235, 0.319]:
        s.lathe(
            "Tooth",
            (0, 0, z),
            [(0.016, 0), (0.021, 0.021), (0.016, 0.032)],
            "#D6D4CE",
            pen,
            sides=14,
            wobble=0,
            kind="brass",
            fuzz=None,
        )
    s.lathe(
        "Brass ferrule",
        (0, 0, 0),
        [
            (0.036, 0.782),
            (0.081, 0.801),
            (0.091, 0.82),
            (0.093, 0.973),
            (0.111, 0.996),
            (0.109, 1.048),
            (0.093, 1.075),
        ],
        "#DDA552",
        pen,
        wobble=0,
        kind="brass",
        fuzz=None,
    )
    s.lathe(
        "Pearwood",
        (0, 0, 0),
        [
            (0.099, 1.02),
            (0.139, 1.059),
            (0.173, 1.223),
            (0.179, 1.335),
            (0.142, 1.594),
            (0.159, 1.819),
            (0.189, 2.121),
            (0.171, 2.341),
            (0.119, 2.457),
            (0.025, 2.479),
        ],
        wood,
        pen,
        wobble=0.003,
        fuzz=None,
    )
    for z, r in [(1.264, 0.178), (1.349, 0.181), (2.132, 0.191)]:
        s.cord("Enamel bands", ring((0, 0, z), r), 0.021, "#1F7572", pen, kind="ceramic", cyclic=True)
    return pen


def face(s, head):
    mouth = s.track(s.group("Face • inset", parent=head), "location")
    for d in [-1, 1]:
        pink = s.puff(
            "Rose cheeks",
            (0.598 * d, -0.614, -0.149),
            (0.163, 0.034, 0.091),
            "#F59280",
            mouth,
            rot=(0.097, 0.04 * d, 0.558 * d),
            fuzz="pressed",
            length=0.59,
            density=2.15,
        )
        for j in range(3):
            s.puff(
                "Freckle",
                ((j - 1) * 0.052, -0.031, 0.015 * sin(2.76 * j + 0.59)),
                0.012 if j != 1 else 0.016,
                "#D66550",
                pink,
                fuzz=None,
                kind="plain",
                sides=14,
            )
        s.puff(
            "Soft muzzle",
            (0.087 * d, -0.77, -0.154),
            (0.157, 0.057, 0.117),
            PEARL,
            mouth,
            shape=0.97,
            fuzz="pressed",
            length=0.505,
            density=1.89,
        )
    lines = []
    for d in [-1, 1]:
        o = s.cord(
            "Smile",
            [
                (0, -0.833, -0.148),
                (0.027 * d, -0.839, -0.192),
                (0.093 * d, -0.828, -0.211),
                (0.13 * d, -0.817, -0.178),
            ],
            0.0136,
            INK,
            mouth,
            precision=5,
        )
        lines.append(s.track(o.data, "bevel_factor_end"))
    s.cord("Centre thread", [(0, -0.827, -0.107), (0, -0.836, -0.157)], 0.0128, INK, mouth, precision=2)
    s.patch(
        "Cinnamon nose",
        (0, -0.846, -0.066),
        [(-0.094, 0.04), (-0.004, 0.064), (0.089, 0.04), (0.085, 0.006), (0.004, -0.077), (-0.078, -0.011)],
        0.073,
        TIP,
        mouth,
        soften=2,
        bevel=0.126,
        dome=0.23,
        fuzz="pressed",
        length=0.33,
        density=1.92,
    )
    s.puff(
        "Tiny glint",
        (-0.019, -0.901, -0.045),
        (0.021, 0.009, 0.012),
        "#FFC1AB",
        mouth,
        kind="plain",
        fuzz=None,
    )
    beads = []
    for d in [-1, 1]:
        eye = s.track(s.group(("Left" if d < 0 else "Right") + " • loose glass bead"))
        s.puff(
            "Black glass", (0, 0, 0), (0.086, 0.075, 0.10), "#221726", eye, kind="eye", fuzz=None, wobble=0
        )
        s.puff(
            "Catchlight", (-0.026, -0.066, 0.038), 0.0166, "#FFF7D1", eye, kind="glow", fuzz=None, sides=17
        )
        beads.append((d, eye))

    def expression(i):
        reveal = smooth(51.4, 59.5, i)
        mouth.location = (0, 0.532 * (1 - reveal), 0.035 * (1 - reveal))
        for j, c in enumerate(lines):
            c.bevel_factor_end = max(0.002, smooth(59.0 + j, 63.5 + j, i))
        for d, eye in beads:
            j = i - (0 if d < 0 else 4.5)
            run = smooth(48.5, 54, j)
            leap = clamp((j - 54) / 7)
            finish = world(head, (d * 0.36, -0.736, 0.007))
            start = Vector(
                (d * (1.611 - 0.414 * run), -0.886 + 0.111 * run, 0.098 - 0.025 * strike(j, 53.4))
            )
            point = arc(start, finish, leap, 0.803)
            point.y -= 0.32 * sin(pi * leap)
            point.y -= 0.061 * strike(j, 62, 0.8, 1.7)
            eye.location = point
            eye.rotation_euler = (
                0,
                head.rotation_euler.y * leap,
                d * (0.334 * leap + 0.184 * (1.0 - leap)) + head.rotation_euler.z,
            )
            blink = max(strike(i, 84, 1.8, 2.24), 0.93 * strike(i, 98, 1.28, 2.02))
            eye.scale = (1 + 0.161 * blink, 1, 1 - 0.917 * blink - 0.217 * strike(j, 53.4))

    return expression


def ear(s, head, d):
    root = s.track(s.group(("L" if d == -1 else "R") + " • ear fold", parent=head))
    length = 1 if d > 0 else 1.017
    s.puff(
        "Ear wool",
        (0, 0.018, 0.514),
        (0.237, 0.183, 0.68),
        CREAM,
        root,
        taper=-0.064,
        bend=0.029 * d,
        shape=0.907,
        fuzz="soft",
        density=1.96,
        length=0.951,
        selector=lambda p, n: np.where((abs(p[:, 0]) < 0.163) & (p[:, 1] < -0.065), 0.07, 1.0),
    )
    p = s.puff(
        "Blush lining",
        (0.014 * d, -0.126, 0.555),
        (0.154, 0.066, 0.512),
        "#F79983",
        root,
        taper=-0.08,
        wobble=0.012,
        shape=0.945,
        fuzz="pressed",
        density=2.52,
        length=0.712,
    )
    s.stitch(
        "Ear embroidery",
        [(0.116 * cos(t) * (1 + 0.08 * sin(t)), -0.0475, 0.388 * sin(t)) for t in np.linspace(0, T, 83)],
        "#FFCFAC",
        p,
        step=0.081,
        r=0.0082,
        closed=True,
        cover=0.65,
    )

    def pose(i, breath, wake):
        lead = 2.4 if d < 0 else 6.2
        lift = smooth(40.8 + lead, 52.2 + lead, i)
        unfold = settle(i, 43.6 + lead, 52.5 + lead, 0.434)
        tilt = 0.368 if d < 0 else 0.195
        flutter = 0.103 * strike(i, 92 + lead, 3.5, 5.23) + 0.09 * strike(i, 102 + lead, 2.3, 4.5)
        root.location = mixvec((-d * 0.53, 0.046, 0.112), (0.384 * d, 0.046, 0.546), lift)
        root.rotation_euler = (
            0.161 - 0.242 * lift + 0.074 * breath,
            d * (1.373 + (tilt - 1.373) * unfold + flutter + 0.04 * wake),
            0.121 * d,
        )
        root.scale = (1.0, 0.907 + 0.093 * lift, 0.707 + (length - 0.707) * lift)

    return pose


def little_feet(s, d):
    root = s.track(s.group("Little foot"), "location", "rotation_euler")
    s.puff(
        "Heel",
        (0, 0, 0),
        (0.316, 0.393, 0.231),
        CREAM,
        root,
        shape=0.883,
        fuzz="wool",
        length=0.93,
        density=2.76,
    )
    for j in range(2):
        dx = (j - 0.5) * 0.137
        s.cord(
            "Toe seam",
            [(dx, -0.34, 0.105), (dx * 0.986, -0.384, 0.061), (dx * 1.102, -0.399, 0.012)],
            0.0108,
            "#CE9275",
            root,
            precision=4,
            roundness=2,
        )

    def pose(i):
        p = settle(i, 29.4 + (d + 1) * 1.72, 38 + (d + 1) * 1.97, 0.28)
        root.location = mixvec((0, 0.06, 0.53), (0.452 * d, -0.384, 0.213), p)
        root.rotation_euler = (0.037, -0.04 * d, 0.168 * d * p)

    return root, pose


def arm(s, d):
    root = s.track(
        s.group(("Hello" if d > 0 else "Mittens") + " • shoulder"), "location", "rotation_euler", "scale"
    )
    p = s.puff(
        "Paw",
        (0, 0, -0.241),
        (0.191, 0.195, 0.358),
        CREAM,
        root,
        taper=0.153,
        shape=0.976,
        bend=0.014 * d,
        fuzz="soft",
        density=1.79,
        length=0.765,
    )
    s.puff(
        "Thumb patch",
        (0, -0.167, -0.146),
        (0.083, 0.031, 0.085),
        "#F3A492",
        p,
        rot=(0.265, 0, 0),
        fuzz="pressed",
        density=2.0,
        length=0.404,
    )

    def pose(i, breath):
        lift = smooth(35.2 + (1 - d) * 2, 44.5 + (1 - d) * 2, i)
        hello = smooth(87, 94, i) * (1 - smooth(103, 107.5, i)) if d == 1 else 0.0
        root.location = mixvec(
            (0, 0.076, 0.8),
            ((0.531 + 0.036 * hello) * d, -0.243 - 0.103 * hello, 0.94 + 0.044 * breath - 0.012 * hello),
            lift,
        )
        root.rotation_euler = (
            -0.31 * lift + 0.069 * breath,
            -d * (0.279 * lift + hello * (1.577 + 0.28 * sin((i - 92) * 0.864))),
            d * 0.127 * lift,
        )
        root.scale = (1.0, 1.0, 1.0 + 0.241 * hello)

    return root, pose


def valentine(s):
    # A springy tuft from behind the red spool becomes the final heart-shaped patch.
    root = s.track(s.group("A • heart"))
    right = [
        (0, 0.128),
        (0.064, 0.22),
        (0.18, 0.252),
        (0.272, 0.206),
        (0.303, 0.117),
        (0.281, 0.015),
        (0.19, -0.106),
        (0.073, -0.201),
        (0, -0.277),
    ]
    border = right + [(-x, z) for x, z in reversed(right[1:-1])]
    heart = s.patch(
        "Garnet heart",
        (0, 0, 0),
        border,
        0.126,
        "#DE2931",
        root,
        soften=2,
        dome=0.422,
        bevel=0.095,
        fuzz="wool",
        density=4.325,
        length=0.731,
    )
    tuft = Batting(s, "Carmine tuft", radius=0.3)
    tuft.bind(heart, span=0.117, rumple=0.025)
    pts = [(x * 0.783, -0.094 - 0.009 * (1 - abs(x) / 0.30), z * 0.79) for x, z in softened(border, 2)]
    thread = s.stitch("Ivory border", pts, "#FFD69D", heart, closed=True, step=0.096, r=0.0088, cover=0.572)
    if thread:
        s.track(thread, "location")

    def attach(i, breath):
        t = smooth(61.2, 77.4, i)
        attach = strike(i, 77, 2, 3)
        thump = strike(i, 82, 1.28, 2.18) + 0.79 * strike(i, 85.8, 1.48, 2.14)
        chest = (0, -0.628 - 0.018 * breath, 0.673 + 0.022 * breath)

        def curve(t, a, b, c, d):
            v = 1 - t
            return (
                Vector(a) * v**3
                + Vector(b) * (3 * t * v * v)
                + Vector(c) * (3 * v * t * t)
                + Vector(d) * t**3
            )

        bend = (-1.449, -0.955, 0.853)
        if t < 0.604:
            p = curve(t / 0.604, (-3.42, 1.79, 0.73), (-3.32, 1.266, 3.47), (-2.16, -0.43, 2.187), bend)
        else:
            p = curve((t - 0.604) / 0.396, bend, (-1.113, -1.156, 0.253), (-0.538, -1.084, 0.807), chest)
        p.y += 0.054 * attach
        root.location = p
        root.rotation_euler = (
            0.037,
            (-1 + t) * 4.32 + 0.075 * (1 - t) * sin(0.894 * i),
            0.07 - 0.74 * (1 - t),
        )
        settled = smooth(71, 79.6, i)
        root.scale = (
            1 + 0.121 * thump + 0.115 * attach,
            1.0 + 0.33 * thump + 0.657 * (1 - settled),
            1 + 0.16 * thump - 0.091 * attach,
        )
        tuft.pose(settled)
        if thread:
            thread.location.y = 0.278 * (1 - smooth(77.3, 80.5, i))

    return attach


def wisps(s):
    """Stray combed locks swept into the main body ahead of the denser ball."""
    items = []
    for j in range(5):
        g = s.track(s.group("Incoming wisp " + str(j + 1)))
        count = max(100, round((330 if j < 3 else 205) * s.density))
        rg = np.random.default_rng(1237 + j)
        u = np.linspace(-1, 1, 14)[None, :, None]
        u0 = rg.normal(size=(count, 1, 3))
        bend = rg.uniform(0, T, (count, 1, 1))
        co = np.zeros((count, 14, 3))
        co[:, :, 0] = (0.39 * u + 0.063 * np.sin(u * 4 + bend) + 0.075 * u0[:, :, 0:1])[:, :, 0]
        co[:, :, 1] = (0.061 * u0[:, :, 1:2] + 0.038 * np.sin(4.7 * u + bend) + 0.04 * u)[:, :, 0]
        co[:, :, 2] = (
            0.068 * u0[:, :, 2:]
            + 0.027 * np.sin(4.8 * u + bend)
            + 0.089 * np.sin(u * 2.96)
            + 0.07 * u * u0[:, :, 1:2]
        )[:, :, 0]
        co += rg.normal(0, 0.012, size=co.shape)
        radius = rg.uniform(0.0013, 0.0032, (count, 1)) * (1 - 0.87 * u[:, :, 0] ** 2)
        data = bpy.data.hair_curves.new("Wisp threads")
        data.add_curves([14] * count)
        data.attributes["position"].data.foreach_set("vector", co.astype("f").ravel())
        attr = data.attributes.get("radius") or data.attributes.new("radius", "FLOAT", "POINT")
        attr.data.foreach_set("value", radius.astype("f").ravel())
        data.materials.append(s.mat(CREAM, "fiber"))
        s.obj("Windblown lock", data, parent=g)
        s.hairs += count
        items.append(g)

    def travel(i):
        for j, g in enumerate(items):
            sign = -1 if j in (0, 1, 3) else 1
            t = smooth(1.2 + j * 1.85, 13.5 + j * 1.8, i)
            v = 1 - t
            g.location = (
                sign * (5.33 * v - 0.219 * t),
                -0.152 - 0.36 * sin(t * pi),
                0.581 + v * (1.42 - 0.21 * j) + 0.317 * sin(t * T + j * 1.58),
            )
            g.rotation_euler = (
                0.619 * sin(i * 0.37 + j),
                sign * (0.36 * j + 0.455 - 3.373 * t),
                0.513 * sin(t * pi + j * 1.27),
            )
            m = 0.85 - 0.058 * j
            g.scale = (m * (1 + 0.39 * v), m, m)

    return travel


def face_nap(p, n):
    """Trim the cheek panels smoothly while keeping a fuzzy outline."""
    mask = np.exp(-((p[:, 0] / 0.753) ** 6 + ((p[:, 2] + 0.04) / 0.342) ** 4))
    front = np.clip((-p[:, 1] - 0.265) / 0.23, 0.0, 1.0)
    return 1.0 - 0.897 * front * mask


def build(s):
    s.loose = 0.537
    wood = stage(s)
    cues = [
        (0, "空垫"),
        (7, "散毛入画"),
        (19, "松毛相遇"),
        *[(f, "第 %d 针" % (k + 1)) for k, f in enumerate(HITS)],
        (49, "耳朵弹起"),
        (54, "左珠跃起"),
        (59, "右珠跃起"),
        (66, "红毛入画"),
        (77, "贴合"),
        (82, "心跳"),
        (84, "第一次眨眼"),
        (94, "招手"),
    ]
    for index, label in cues:
        s.scene.timeline_markers.new(label, frame=1 + index * s.opt.hold)
    with s.layer("03 • Raw wool"):
        travel = wisps(s)
        carrier = s.track(s.group("Body • arrival"), "location")
        belly = s.track(s.group("Core • belly", parent=carrier))
        core = s.puff(
            "Oatmeal body",
            (0, 0, 0),
            (0.686, 0.614, 0.699),
            CREAM,
            belly,
            taper=0.128,
            shape=0.923,
            fuzz="soft",
            length=1.07,
            density=2.385,
            sides=48,
            wobble=0.020,
        )
        raw_body = Batting(s, "Body")
        raw_body.bind(core, 0.288, 0.077)
        head = s.track(s.group("Core • head"))
        crown = s.puff(
            "Cream head",
            (0, 0, 0),
            (0.985, 0.789, 0.807),
            CREAM,
            head,
            shape=0.917,
            taper=0.059,
            sides=70,
            fuzz="soft",
            density=2.78,
            length=0.934,
            wobble=0.013,
            selector=face_nap,
        )
        raw_head = Batting(s, "Head", radius=0.783)
        raw_head.bind(crown, 0.415, 0.096)
    with s.layer("04 • Pressing"):
        pen = stylus(s, wood)
    with s.layer("05 • Feet, paws and ears"):
        feet = []
        arms = []
        ears = []
        for side in (-1, 1):
            foot, fn = little_feet(s, side)
            foot.parent = carrier
            feet.append(fn)
            limb, move = arm(s, side)
            limb.parent = carrier
            arms.append(move)
            ears.append(ear(s, head, side))
    with s.layer("06 • Eyes, nose, and heart"):
        expression = face(s, head)
        attach = valentine(s)

    def pose(t):
        i = t * POSES
        travel(i)
        head_in = smooth(4.25, 17.86, i)
        unfurled = 1.0 - smooth(9.0, 17.32, i)
        body_in = smooth(9.5, 20.6, i)
        packed = ratchet(i, HITS, [0.165, 0.222, 0.213, 0.231, 0.169])
        rise = ratchet(i, HITS, [0.014, 0.079, 0.245, 0.386, 0.276], 1.11, 3.88)
        pressing = sum(strike(i, h, 1.65, 2.28) for h in HITS)
        rebound = sum(strike(i, h + 2.45, 1.56, 2.53) for h in HITS)
        wake = smooth(83, 93, i)
        breath = (
            strike(i, 88.6, 4.2, 6.5) + 0.48 * strike(i, 101, 5, 7) - 0.36 * strike(i, 84.3, 1.84, 1.85)
        )
        tilt = settle(i, 86.0, 94, 0.214)
        carrier.location = (
            5.97 * (1 - body_in) + 0.371 * (1 - smooth(19, 29, i)) - 0.103 * strike(i, 21.4),
            0.04 - 0.22 * (1 - body_in),
            0.49 * sin(body_in * pi) + 0.168 * strike(i, 22.4, 1.6, 2.35),
        )
        belly.rotation_euler = (0, -0.451 * (1.0 - body_in) - 0.124 * strike(i, 22.5, 1.78, 3.08), 0)
        belly.location = (0, 0, 0.574 + 0.095 * rise - 0.041 * pressing + 0.017 * breath)
        belly.scale = (
            1.138 - 0.138 * packed + 0.046 * pressing + 0.494 * (1 - body_in),
            1.05 - 0.05 * packed + 0.022 * breath,
            0.767 + 0.233 * rise - 0.081 * pressing - 0.362 * (1 - body_in) + 0.037 * breath,
        )
        raw_body.pose(min(1, packed * 1.18))
        for f in feet:
            f(i)
        for f in arms:
            f(i, breath)
        for f in ears:
            f(i, breath, wake)
        x = (
            -7.343 * (1.0 - head_in)
            - 1.87 * (1 - smooth(0.5, 10.0, i))
            - 0.216 * (1 - smooth(18.0, 31.0, i))
            + 0.159 * strike(i, 17.5, 2.85, 4.0)
        )
        z = (
            0.811
            + 0.974 * rise
            + 0.295 * sin(head_in * pi)
            + 0.121 * strike(i, 18.6, 1.84, 2.11)
            - 0.107 * pressing
            + 0.061 * rebound
            + 0.060 * breath
        )
        head.location = (x, -0.049 - 0.317 * (1 - head_in), z)
        head.rotation_euler = (
            0.04 * strike(i, 76, 7, 7) - 0.026 * breath,
            (0.183 * sin(0.524 * i) - 0.102) * (1.0 - head_in)
            - 0.083 * strike(i, 20.5, 4.1, 5)
            + 0.14 * tilt
            - 0.05 * strike(i, 105, 5, 5),
            0.015 - 0.091 * strike(i, 70, 6.1, 7) + 0.054 * wake,
        )
        head.scale = (
            1.169 - 0.169 * packed + 0.091 * pressing - 0.017 * rebound + 0.766 * unfurled,
            1.093 - 0.093 * packed + 0.057 * pressing - 0.416 * unfurled,
            0.829 + 0.171 * packed - 0.12 * pressing + 0.033 * rebound - 0.518 * unfurled,
        )
        # 5 distinct contacts. The dip and its visual cue share one surface coordinate.
        u = float(np.interp(i, HITS, [-0.39, 0.35, -0.184, 0.474, -0.027]))
        y = -0.096 - 0.068 * cos((i - 22) * pi / 9)
        base = (1 - (abs(u) / 0.985) ** 2.18 - (abs(y) / 0.789) ** 2.18) ** 0.459 * 0.807
        impact = (u, y, base + 0.272 * (1 - packed))
        raw_head.pose(packed, impact, 0.382 * pressing)
        loc = world(head, impact)
        lift = (
            0.729
            + 0.042 * sin(0.691 * i)
            - 1.142 * pressing
            + 2.51 * (1 - smooth(15.95, 20, i))
            + 2.75 * smooth(46.45, 50.12, i)
        )
        pen.location = (loc.x + 0.18 * lift, loc.y + 0.051 * lift, loc.z + lift)
        pen.rotation_euler = (-0.102, 0.164 + 0.242 * u + 0.022 * sin(0.822 * i), 0)
        expression(i)
        attach(i, breath)

    return pose
