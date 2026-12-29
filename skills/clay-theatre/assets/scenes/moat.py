"""Mint-blue coil, drawn bridge and tiny water lilies."""

from math import pi, sin, cos
from clay import T, smooth, lerp, rand
from press import (
    loaf,
    flour,
    solid,
    arch,
    vanilla,
    gold,
    cream,
    red,
    sea,
    sky,
    lemon,
    shade,
    plum,
    lime,
    sage,
)
from knead import grow, peg, flow, throw, sculpt


def table(s):
    k = s.group("Piped water")
    # Draw the path out of the centre like a spiral of clay rope laid by hand.
    turns = 3.153

    def place(t):
        a = T * turns * t - 0.013
        r = 0.159 + 4.712 * t
        return (sin(a) * r, 0.488 - cos(a) * r * 0.621, 0.20 + 0.021 * sin(2 * a))

    line = [place(j / 302) for j in range(303)]
    rope = s.cord(
        "Wet turquoise",
        line,
        0.508,
        "#2DBCCD",
        k,
        roundness=5,
        tapers=[0.33 + 0.666 * smooth(0, 0.22, j / 302) for j in range(303)],
    )
    # Blender uses control point order for a POLY bevel. Draw a round moving end.
    rope.data.bevel_factor_mapping_end = "RESOLUTION"
    tip = s.ball("Soft end", (0, 0, 0), (0.533, 0.516, 0.492), "#24B7C7", k, wobble=0.05)
    s.track(rope.data, "bevel_factor_end")
    s.track(tip)
    s.track(k, "location", "scale")
    # The water is physically flattened and tucked into a low, wide section.
    water = s.tablet(
        "Turquoise moat",
        (0, 0.5, -0.066),
        5.482,
        0.193,
        "#16B9C9",
        edge=0.093,
        ell=0.645,
        wobble=0.013,
        sides=135,
        kind="glaze",
    )
    s.track(water, "scale", "location")

    @s.cue
    def pipe(i):
        q = smooth(29.2, 47.7, i)
        u = q**0.798
        drop = smooth(44.33, 51.63, i)
        arrive = smooth(27.26, 32.72, i)
        rope.data.bevel_factor_end = max(0.0001, u)
        tip.location = place(u)
        m = 1 - smooth(46, 49.2, i)
        b = 0.686 + 0.314 * smooth(0, 0.047, u)
        tip.scale = (b, b, m * 0.42 + 0.46)
        tip.rotation_euler = (i * 0.3, 0, i * 0.96)
        k.location = (0, 0, -0.363 * drop - 0.693 * (1.0 - arrive))
        k.scale = (0.001 + 0.999 * arrive, 0.001 + 0.999 * arrive, 0.001 + (0.569 - 0.442 * drop) * arrive)
        rr = smooth(35.21, 48.77, i)
        water.scale = (0.0001 + 0.9999 * rr, 0.0001 + 0.9999 * rr, 0.1 + 0.9 * rr)
        water.location.z = -0.122 + 0.072 * rr

    island = s.group("Hills of marzipan", (0, 0.887, 0.125))
    sculpt(
        s,
        "Pistachio island",
        (0, 0, 0),
        loaf(4.552, 0.278, b=0.122, n=7, mid=8),
        "#87B93D",
        island,
        47,
        61.39,
        sides=119,
        ell=0.512,
        wobble=0.011,
        ratio=0.627,
        spread=0.772,
        stretch=0.167,
        style="push",
        keep_marks=False,
    )
    throw(s, island, 40.95, 46.975, (-3.992, 3.582, 0.718), 1.126, angle=-0.116, lead=0.69, smash=0.065)
    edge = s.group("A ring around the water")
    for j, (c, rr, r) in enumerate([("#7EECE1", 5.463, 0.052), ("#E9CE82", 5.552, 0.046)]):
        pts = [
            (rr * sin(a) + 0.038 * sin(4 * a), 0.5 - rr * 0.645 * cos(a), 0.082 + 0.024 * sin(5 * a))
            for a in [T * i / 195 for i in range(196)]
        ]
        cord = s.cord("Slip trim", pts, r, c, edge, roundness=3)
        flow(s, cord, 46.24, 57.29 + j)
    # Small ripples have two tapered ends, as if rolled under a fingertip.
    R = rand("Candy ripples")
    watermarks = s.group("Wake", (0.0, 0, 0))
    for j in range(31):
        a = R.uniform(-2.44, 2.44)
        x = 4.94 * sin(a)
        y = 0.516 - 3.11 * cos(a)
        if abs(x) < 0.86:
            continue
        x += R.uniform(-0.25, 0.19)
        y += R.uniform(-0.16, 0.21)
        L = R.uniform(0.101, 0.354)
        s.cord(
            "Ripple",
            [(x + L * t / 5, y + 0.013 * cos(j + t * 0.97), 0.154 + 0.004 * t / 4) for t in range(-5, 6)],
            0.027 if j % 2 == 0 else 0.018,
            sky if j % 3 else vanilla,
            watermarks,
            tapers=[0.12, 0.34, 0.78, 0.92, 0.95, 1, 1, 0.85, 0.67, 0.26, 0.04],
        )
    for j, (x, y, r) in enumerate(
        [
            (-3.527, -1.472, 0.25),
            (-3.355, -1.665, 0.16),
            (2.553, -1.747, 0.204),
            (2.829, -1.711, 0.139),
            (-1.646, -2.356, 0.176),
            (4.231, -0.749, 0.218),
            (-4.47, -0.77, 0.137),
            (1.46, -2.334, 0.158),
        ]
    ):
        s.ball(
            "Lily pad",
            (x, y, 0.168),
            (r, r * 0.86, 0.039),
            [lime, sage, "#398D60"][j % 3],
            watermarks,
            shape=0.71,
        )
        if j % 2 == 0:
            flour(
                s,
                (x, y, 0.223),
                r * 0.613,
                "#FF88A1" if j else cream,
                watermarks,
                tilt=-pi / 2,
                n=7,
                petals=True,
            )
    s.track(watermarks, "location")

    @s.cue
    def details(i):
        watermarks.location.z = -0.352 * (1 - smooth(56, 64, i)) - 0.94 * (1 - smooth(34, 46, i))


def lantern(s, pt, parent, small=1.0):
    o = s.group("Victorian lantern", pt, parent)
    o.scale = (small,) * 3
    for ix, (r, z, h, c) in enumerate(
        [
            (0.153, 0, 0.13, plum),
            (0.115, 0.091, 0.064, gold),
            (0.071, 0.133, 0.51, plum),
            (0.101, 0.49, 0.052, gold),
            (0.142, 0.616, 0.061, plum),
        ]
    ):
        s.tablet("Post", (0, 0, z), r, h, c, o, edge=0.036, sides=18)
    s.ball("Honey lantern", (0, 0, 0.814), (0.155, 0.155, 0.196), "#FFBC42", o, shape=0.875, kind="light")
    s.loop("Globe ring", (0, 0, 0.966), 0.109, 0.024, gold, o, kind="foil")
    s.ball("Cap", (0, 0, 0.996), (0.13, 0.13, 0.069), plum, o, taper=0.382, sides=14)
    s.ball("Light point", (0, 0, 1.082), 0.041, lemon, o)
    return o


def bridge(s):
    bridge = s.group("Pont des Fleurs", (0, -0.463, 0))

    def level(t):
        return lerp(0.426, 0.076, t) + 0.107 * sin(pi * t)

    under = s.group("Viaduct", (0, -1.497, 0), bridge)
    for side in (-1, 1):
        # One arched opening in each cheek, cut through the clay.
        edge = arch(1.37, 0.256, 0, feet=-0.12, n=18)
        edge = [(x + 0.08, 0.097 + (z + 0.584) * 0.37) if z > -0.1 else (x + 0.08, -0.077) for x, z in edge]
        pts = [(-1.443, -0.08), (1.437, -0.08)] + [
            (1.437 - 2.883 * t / 14, level(t / 14) - 0.052) for t in range(15)
        ]
        solid(
            s,
            "Pink stonework",
            (side * 0.565, 0, 0),
            pts,
            0.23,
            "#CE7759",
            under,
            bevel=0.027,
            rot=(0, 0, pi / 2),
        )
        s.cord(
            "Lower trim",
            [(0.688 * side, 1.42 - 2.851 * t / 21, level(t / 21) - 0.066) for t in range(22)],
            0.036,
            cream,
            under,
            roundness=2,
        )
    grow(s, under, 53.277, 60.68, foot=0.301, wide=0.92)
    for j in range(12):
        t = j / 11.315
        p = s.block(
            "Rolled slab",
            (0, -0.121 - j * 0.249, level(t)),
            (0.721, 0.132, 0.059),
            ["#EA986C", "#FFC58E", "#FFB77A", "#FFD59D"][j % 4],
            bridge,
            rot=(0.123 - 0.11 * cos(pi * t), 0.015 * sin(j), 0),
            bevel=0.044,
        )
        peg(
            s,
            p,
            55.16 + j * 0.769,
            59.05 + j * 0.769,
            (0, 0.151, -0.324),
            0.083 * (-1 if j % 2 else 1),
            vertical=True,
            release=0.178,
        )
    for side in (-1, 1):
        for j in range(7):
            t = 0.034 + j * 0.151
            z = level(t)
            x = side * 0.661
            a = 61.933 + j * 0.813
            g = s.group("Pink post", (x, -t * 2.982, z), bridge)
            w = 0.085 if j % 3 else 0.107
            s.tablet(
                "Abutment", (0, 0, 0), w, 0.263, shade if j % 3 else "#ED7D68", g, edge=0.023, sides=16
            )
            s.tablet("Finial", (0, 0, 0.222), 1.16 * w, 0.087, cream, g, edge=0.031, sides=16)
            s.ball("Crown", (0, 0, 0.329), w * 0.866, gold, g, kind="foil")
            grow(s, g, a, a + 4.187, foot=0.17)
        rail = s.cord(
            "Banister",
            [
                (side * 0.662, -2.978 * t, level(t) + 0.246)
                for t in [0.032 + 0.914 * k / 39 for k in range(40)]
            ],
            0.065,
            "#E4836B",
            bridge,
        )
        flow(s, rail, 64.484, 71.386)
        o = lantern(s, (side * 0.926, -2.851, 0.048), bridge, 0.864)
        grow(s, o, 68.248 + side * 0.922, 75.36 + side * 0.922, foot=0.195)
    # Interlocking compass in the plaza at the foot of the bridge.
    plaza = s.group("Compass rose", (0, -3.747, 0.021))
    for j, (r, c) in enumerate(
        [(0.897, "#E58D57"), (0.827, "#FFF1BD"), (0.706, "#FAB44C"), (0.658, cream)]
    ):
        s.tablet(
            "Coin", (0, 0, j * 0.013), r, 0.039, c, plaza, edge=0.014, wobble=0.005, ell=0.769, sides=58
        )
    for j in range(8):
        a = j * pi / 4 + 0.117
        r = 0.516 if j % 2 == 0 else 0.351
        s.ball(
            "Ray",
            (0.506 * r * sin(a), 0.506 * r * cos(a), 0.094),
            (0.084, r * 0.511, 0.028),
            red if j % 2 else sea,
            plaza,
            (0, 0, -a),
            taper=0.746,
            shape=0.949,
            sides=16,
        )
    s.ball("Centre", (0.0, 0, 0.116), (0.177, 0.173, 0.051), gold, plaza, kind="foil")
    peg(s, plaza, 64.343, 75.16, (0, 0, -0.278), vertical=True, release=0.043)
    return bridge
