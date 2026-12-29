"""An original mail rabbit. Breath, ears, eyelids, scarf and one sleeve each have a pivot."""

from math import cos, sin

import numpy as np
from sundries import blanket, button, cream, envelope, flax, honey, scarlet, stitch_star
from wool import T, smooth, softened

MILK = "#F9E4C6"
OAT = "#EEC9A3"
PETAL = "#ED9484"
NOSE = "#81383C"
JET = "#211724"
COAT = "#267482"
EDGE = "#174961"
SLEEVE = "#2F8290"
SATCHEL = "#D2762E"


def rabbit(s, loc=(0, 0, 0), yaw=-0.28, size=1):
    R = s.group("Pip • mail carrier", loc, rot=(0, 0, yaw))
    R.scale = (size,) * 3
    for d in (-1, 1):
        f = s.group("Boot & foot", (0.278 * d, -0.094, 0.168), R, (0, 0, 0.143 * d))
        s.puff(
            "Sole", (0, 0, -0.044), (0.233, 0.329, 0.136), EDGE, f, shape=0.77, fuzz="pressed", length=0.68
        )
        s.puff(
            "Copper shoe",
            (0, -0.003, 0.013),
            (0.233, 0.338, 0.176),
            "#A64B2E",
            f,
            shape=0.875,
            fuzz="wool",
            length=0.68,
        )
        s.puff(
            "Folded cuff",
            (0, 0.062, 0.154),
            (0.221, 0.247, 0.093),
            "#7A3829",
            f,
            shape=0.71,
            fuzz="pressed",
        )
        blanket(s, f, (0, 0, -0.04), 0.232, 0.333, "#F6C97F", r=0.0093, step=0.084)
    torso = s.track(s.group("Coat pivot", (0, 0, 0.27), R), "rotation_euler", "location")
    s.puff("Pom tail", (0.28, 0.318, 0.301), (0.255, 0.244, 0.242), MILK, torso, fuzz="down", length=0.92)
    s.puff(
        "Jade coat",
        (0, 0, 0.489),
        (0.545, 0.424, 0.598),
        COAT,
        torso,
        shape=0.908,
        taper=0.118,
        fuzz="soft",
        length=0.70,
    )
    s.puff(
        "Coat facing",
        (0, -0.001, 0.177),
        (0.515, 0.413, 0.152),
        EDGE,
        torso,
        shape=0.70,
        fuzz="pressed",
        length=0.61,
    )
    blanket(s, torso, (0, 0, 0.167), 0.516, 0.415, "#F0C074", step=0.086, r=0.0103)
    s.cord(
        "Coat seam",
        [(0, -0.403, 0.124), (0, -0.438, 0.44), (0, -0.421, 0.626), (0, -0.354, 0.871)],
        0.018,
        EDGE,
        torso,
        precision=3,
    )
    for y, z in [(-0.419, 0.332), (-0.434, 0.561), (-0.386, 0.763)]:
        button(s, torso, (0, y - 0.017, z), 0.055, honey, EDGE)
    # One continuous shoulder strap, stitched by arc length.
    strap = softened(
        [
            (-0.409, -0.157, 0.94),
            (-0.353, -0.29, 0.80),
            (-0.224, -0.396, 0.661),
            (-0.06, -0.460, 0.538),
            (0.17, -0.431, 0.391),
            (0.366, -0.323, 0.266),
            (0.51, -0.201, 0.217),
        ],
        2,
        False,
    )
    s.cord("Leather strap", strap, 0.064, "#833D28", torso)
    s.stitch(
        "Strap seam", [(x, y - 0.061, z) for x, y, z in strap], flax, torso, step=0.071, r=0.009, cover=0.55
    )
    bag = s.group("Mail satchel", (0.609, -0.368, 0.289), torso, (0.018, -0.13, 0.163))
    s.block(
        "Leather sides",
        (0, 0, -0.013),
        (0.299, 0.123, 0.238),
        "#9B4528",
        bag,
        bevel=0.085,
        fuzz="pressed",
        length=0.65,
    )
    s.block(
        "Ochre flap",
        (0, -0.073, 0.045),
        (0.302, 0.105, 0.176),
        SATCHEL,
        bag,
        bevel=0.076,
        fuzz="pressed",
        length=0.54,
    )
    s.stitch(
        "Bag seam",
        softened(
            [
                (-0.249, -0.183, 0.182),
                (-0.249, -0.183, -0.089),
                (0.258, -0.183, -0.089),
                (0.258, -0.183, 0.182),
            ],
            2,
            False,
        ),
        "#FFE6A4",
        bag,
        step=0.066,
        r=0.0085,
    )
    envelope(s, bag, (0.003, -0.194, 0.057), 0.312, -0.08)
    waving = None
    for d in (-1, 1):
        g = s.group("Shoulder", (0.382 * d, -0.024, 0.836), torso)
        if d < 0:
            waving = s.track(g, "rotation_euler")
        else:
            g.rotation_euler = (-0.455, -0.949, -0.125)
        s.puff(
            "Sleeve",
            (0, 0, -0.238),
            (0.177, 0.178, 0.333),
            SLEEVE,
            g,
            shape=0.914,
            taper=0.04,
            fuzz="wool",
            length=0.66,
        )
        s.puff("Sleeve cuff", (0, 0, -0.46), (0.191, 0.192, 0.092), EDGE, g, shape=0.73, fuzz="pressed")
        blanket(s, g, (0, 0, -0.454), 0.193, 0.195, "#F7DB85", step=0.069, r=0.0093)
        s.puff("Paw", (0, -0.019, -0.606), (0.156, 0.154, 0.202), MILK, g, fuzz="soft", length=0.70)
        if d < 0:
            s.puff(
                "Paw pad",
                (0, -0.166, -0.645),
                (0.086, 0.022, 0.082),
                "#EFA78B",
                g,
                fuzz="pressed",
                length=0.3,
            )
    # Knitted scarf with a slightly canted ribbed collar and two loose tongues.
    scarf = s.group("Persimmon scarf", (0, 0, 0.95), torso, (0.069, 0.052, 0))
    s.puff(
        "Deep fold",
        (0, 0, -0.067),
        (0.564, 0.471, 0.144),
        "#AA2731",
        scarf,
        shape=0.78,
        fuzz="wool",
        length=0.72,
    )
    s.puff(
        "Double wrap",
        (0, -0.016, 0.02),
        (0.578, 0.49, 0.151),
        scarlet,
        scarf,
        shape=0.77,
        fuzz="soft",
        length=0.73,
    )
    ribs = []
    for i in range(49):
        a = i * T / 49.0
        ribs.append(
            [
                (0.578 * k * cos(a + 0.042 * z), -0.016 + 0.491 * k * sin(a + 0.042 * z), 0.005 + z * 0.127)
                for z, k in [(-1, 0.878), (-0.66, 0.983), (0, 1.018), (0.65, 0.993), (1, 0.90)]
            ]
        )
    s.cords("Scarf • ribs", ribs, 0.013, "#E74533", scarf, precision=3, roundness=2)
    s.puff(
        "Knot", (0.362, -0.351, -0.075), (0.186, 0.13, 0.173), "#D32D2C", scarf, fuzz="soft", length=0.57
    )
    tails = []
    for i in range(2):
        t = s.track(s.group("Flutter", (0.41, -0.269, -0.045), scarf), "rotation_euler")
        tails.append(t)
        length = (0.773, 1.026)[i]
        s.block(
            "Scarf end",
            (length * 0.445, 0, 0),
            (length * 0.505, 0.051, 0.14),
            ("#BD2337", "#EB432E")[i],
            t,
            bevel=0.047,
            fuzz="wool",
            length=0.66,
        )
        for u in (length - 0.224, length - 0.148):
            s.block(
                "Ivory rib",
                (u, -0.001, 0),
                (0.021, 0.053, 0.141),
                cream,
                t,
                bevel=0.016,
                fuzz="pressed",
                length=0.41,
            )
        s.cords(
            "Tassels",
            [
                [
                    (length * 0.92, 0, k * 0.046),
                    (length, -0.02, k * 0.049),
                    (length + 0.084, 0.009 * sin(k), k * 0.052 + 0.014 * sin(k * 3)),
                ]
                for k in range(-2, 3)
            ],
            0.021,
            scarlet,
            t,
            precision=3,
        )
    # The cheek curves and embroidered mouth sit on top of a compressed blank.
    head = s.track(s.group("Neck", (0, -0.039, 1.122), torso), "rotation_euler")
    s.puff(
        "Biscuit head",
        (0, 0, 0.382),
        (0.724, 0.610, 0.637),
        MILK,
        head,
        taper=0.071,
        shape=0.962,
        fuzz="soft",
        density=1.75,
        length=0.634,
        wobble=0.012,
        selector=lambda p, n: np.where(
            (p[:, 1] < -0.284) & (abs(p[:, 0]) < 0.592) & (p[:, 2] > -0.277) & (p[:, 2] < 0.156), 0.075, 1.0
        ),
    )
    ears = []
    eyes = []
    for d in (-1, 1):
        ear = s.track(s.group("Ear base", (0.278 * d, 0.005, 0.818), head), "rotation_euler")
        ears.append(ear)
        s.puff(
            "Long ear",
            (0, 0, 0.493),
            (0.193, 0.146, 0.656),
            MILK,
            ear,
            taper=-0.085,
            wobble=0.018,
            shape=0.957,
            fuzz="soft",
            length=0.68,
            density=1.52,
            selector=lambda p, n: np.where((p[:, 1] < -0.097) & (abs(p[:, 0]) < 0.123), 0.12, 1.0),
        )
        s.puff(
            "Suede inset",
            (0, -0.108, 0.528),
            (0.114, 0.052, 0.479),
            PETAL,
            ear,
            taper=-0.112,
            shape=0.979,
            fuzz="pressed",
            density=1.3,
            length=0.49,
        )
        s.stitch(
            "Ear seam",
            [
                (0.088 * sin(t), -0.145 + 0.028 * abs(cos(t)), 0.54 + 0.396 * cos(t))
                for t in np.linspace(0, T, 51)
            ],
            "#FFCAB0",
            ear,
            step=0.085,
            r=0.0086,
            cover=0.61,
            closed=True,
        )
        socket = s.track(s.group("Blink", (0.279 * d, -0.559, 0.393), head, (0, 0, 0.31 * d)), "scale")
        eyes.append(socket)
        s.puff(
            "Glass bead",
            (0, 0, 0),
            (0.068, 0.052, 0.082),
            JET,
            socket,
            fuzz=None,
            kind="eye",
            sides=30,
            wobble=0.0,
        )
        s.puff(
            "Pin light",
            (-0.018, -0.048, 0.026),
            0.0127,
            "#FFFCDA",
            socket,
            fuzz=None,
            kind="glow",
            sides=12,
        )
        s.puff(
            "Blush",
            (0.419 * d, -0.483, 0.239),
            (0.117, 0.027, 0.066),
            "#F69C89",
            head,
            (0.14, 0.02, 0.56 * d),
            fuzz="pressed",
            density=1.18,
            length=0.39,
            wobble=0.033,
        )
        s.puff(
            "Muzzle",
            (0.086 * d, -0.565, 0.249),
            (0.127, 0.054, 0.09),
            "#FCE7CE",
            head,
            fuzz="pressed",
            length=0.39,
        )
        s.cord(
            "Smile",
            [
                (0, -0.63, 0.243),
                (d * 0.024, -0.626, 0.211),
                (d * 0.063, -0.624, 0.210),
                (d * 0.093, -0.619, 0.243),
            ],
            0.0108,
            NOSE,
            head,
            precision=5,
            roundness=3,
        )
    s.cord("Snout", [(0, -0.633, 0.242), (0, -0.635, 0.288)], 0.0114, NOSE, head)
    s.patch(
        "Nose",
        (0, -0.642, 0.303),
        [(-0.079, 0.032), (0.078, 0.032), (0, -0.059)],
        0.056,
        NOSE,
        head,
        soften=2,
        fuzz="pressed",
        length=0.22,
    )
    if s.shot != "bare":
        cap = s.group("Post office cap", (-0.094, -0.198, 0.913), head, (0.095, -0.109, -0.09))
        s.puff(
            "Peak",
            (-0.028, -0.207, -0.061),
            (0.413, 0.316, 0.055),
            "#183552",
            cap,
            (0.131, 0.0, 0.0),
            fuzz="pressed",
            length=0.47,
        )
        s.lathe(
            "Cap ribbon",
            (0, 0, 0),
            [
                (0.365, -0.092),
                (0.405, -0.081),
                (0.416, -0.044),
                (0.419, 0.045),
                (0.404, 0.069),
                (0.32, 0.083),
            ],
            "#163655",
            cap,
            ell=0.92,
            fuzz="pressed",
            length=0.54,
        )
        s.puff(
            "Post blue",
            (0, 0, 0.109),
            (0.488, 0.419, 0.179),
            "#175478",
            cap,
            taper=0.04,
            shape=0.812,
            fuzz="wool",
            length=0.61,
        )
        blanket(s, cap, (0, 0, -0.026), 0.42, 0.388, "#FFB13C", step=0.058, r=0.0093)
        s.puff(
            "Badge", (0, -0.403, 0.069), (0.122, 0.029, 0.106), "#0F344F", cap, fuzz="pressed", length=0.4
        )
        stitch_star(s, cap, (0, -0.44, 0.069), 0.106, "#FFB127", None, (0, 0.084, 0), density=0.25)
        s.puff("Knob", (0, 0, 0.293), (0.072, 0.069, 0.038), honey, cap, fuzz="pressed", length=0.33)

    def pose(t):
        a = t * T
        wave = smooth(0.082, 0.205, t) * (1 - smooth(0.605, 0.765, t))
        sway = sin(a * 2 - 0.37)
        torso.rotation_euler = (0.014 * cos(a * 3), -0.04 * wave + 0.024 * sway, 0.038 * cos(a))
        torso.location.z = 0.269 + 0.011 * cos(a * 3)
        waving.rotation_euler = (
            -0.384,
            0.53 + wave * (1.507 + 0.272 * sin(5 * a + 0.95)),
            -0.11 + 0.045 * cos(5 * a),
        )
        head.rotation_euler = (
            0.024 + 0.058 * sin(2 * a) - 0.075 * wave,
            -0.104 + 0.068 * wave + 0.04 * cos(a * 2),
            -0.008 + 0.145 * cos(a + 0.63) - 0.078 * wave,
        )
        for j, ear in enumerate(ears):
            d = 2 * j - 1
            ear.rotation_euler = (
                0.10 + 0.067 * sin(3 * a + j),
                d * ((0.14, 0.28)[j] + 0.043 * sin(3 * a - j) + (0.13 if j == 1 else 0.017) * wave),
                d * 0.07,
            )
        for j, k in enumerate(tails):
            k.rotation_euler = (
                0.15,
                -(-0.59 + 0.48 * j + 0.10 * sin(3 * a - 0.62 * j)),
                0.48 + 0.13 * j + 0.071 * cos(2 * a),
            )
        blink = 1.0
        for b0 in (0.115, 0.522, 0.884):
            delta = abs(t - b0)
            if delta < 0.018:
                blink = min(blink, 0.068 + 0.932 * smooth(0.004, 0.018, delta))
        for eye in eyes:
            eye.scale.z = blink
            eye.scale.x = 1.0 + 0.147 * (1.0 - blink)

    return R, pose
