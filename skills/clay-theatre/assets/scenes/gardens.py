"""Pressing small leaves, fluting topiaries, rolling roses and planting the garden."""

from math import cos, sin, pi
from clay import rand
from knead import grow, peg
from press import (
    flour,
    twist,
    cream,
    vanilla,
    red,
    gold,
    rasp,
    lemon,
    aqua,
    rose,
    pale,
    violet,
    sea,
    sage,
    olive,
    lime,
    bark,
    blush,
    shell,
)
from moat import lantern

leaf = "#42A066"
pear = "#89C82E"
hedge = "#257954"
fern = "#56C382"
peach = "#FC7154"
willow = "#1C9E82"
lichen = "#CDE452"


def fir(s, loc, height, width, begin, family=0, bend=0.0):
    # Each rounded, fluted tier is squeezed from a small cone.
    g = s.group("Topiary · fir", loc)
    s.roller("Bark", (0, 0, 0), (0, 0, 0.512), 0.094, bark, g, sides=12)
    colors = [[hedge, willow, fern], [olive, sage, pear], ["#11616D", sea, aqua]][family % 3]
    for k in range(3):
        z = 0.17 + 0.211 * k
        w = 0.486 - 0.071 * k
        o = s.lathe(
            "Pinched bough",
            (0, 0, z),
            [
                (w * 0.783, -0.036),
                (w * 0.94, -0.021),
                (w, 0.012),
                (w, 0.073),
                (w * 0.933, 0.119),
                (w * 0.725, 0.202),
                (w * 0.564, 0.269),
                (w * 0.289, 0.371),
                (w * 0.121, 0.418),
                (w * 0.036, 0.431),
            ],
            colors[k],
            g,
            lean=bend * (k + 1) * 0.38,
            sides=37,
            wobble=0.061,
            twist=0.375,
            ell=0.93,
        )
        for v in o.data.vertices:
            x, y, zv = v.co
            from math import atan2

            a = atan2(y, x)
            r = 1 + 0.073 * cos(a * 7 + zv * 2)
            v.co.x *= r
            v.co.y *= r
            v.co.z += 0.0185 * cos(7 * a + zv * 2)
        for j in range(4):
            t = (j - 1.54) * 0.668 + (k % 2) * 0.247
            s.ball(
                "Rolled sprout",
                (0.938 * w * sin(t), -0.891 * w * cos(t), z + 0.101 + 0.011 * sin(j)),
                (0.032, 0.03, 0.039),
                [lichen, cream, lemon, sea][(j + k) % 4],
                g,
                sides=10,
            )
    g.scale = (width, width, height / 1.015)
    grow(s, g, begin, begin + 9.26, foot=0.143, lean=-bend, twist=bend * 0.88, press=0.13, release=0.162)
    return g


def cloudtree(s, loc, h, style, begin):
    R = rand(("Topiary", loc))
    w = [[leaf, pear, lime], [shell, rose, blush], [willow, fern, "#86DC96"], [olive, sage, pear]][
        style % 4
    ]
    g = s.group("Pompon tree", loc)
    s.lathe(
        "Trunk",
        (0, 0, -0.031),
        [(0.106, 0), (0.116, 0.049), (0.088, 0.134), (0.055, 0.372), (0.049, 0.541)],
        bark,
        g,
        sides=16,
        lean=0.052,
        wobble=0.086,
    )
    for d in (1, -1):
        s.roller("Fork", (0, 0.0, 0.239), (0.193 * d, 0.0, 0.536), 0.043, bark, g, sides=12)
    cap = s.group("Crown", (0, 0.0, 0.339), g)
    for k, (x, y, z, r, c) in enumerate(
        [
            (0.01, 0.001, 0.298, 0.294, 0),
            (0.172, 0.024, 0.246, 0.182, 1),
            (-0.167, -0.005, 0.243, 0.211, 1),
            (0.011, -0.032, 0.431, 0.239, 2),
            (0.081, -0.168, 0.281, 0.172, 1),
        ]
    ):
        s.ball(
            "A ball of leaves",
            (x, y, z),
            (r, r * 0.957, r * 1.034),
            w[c],
            cap,
            sides=24,
            wobble=0.061,
            shape=0.906,
        )
    for i, (x, y, z) in enumerate(
        [
            (0.096, -0.267, 0.46),
            (-0.265, -0.185, 0.288),
            (0.278, -0.134, 0.254),
            (-0.111, -0.292, 0.229),
            (0.156, -0.308, 0.283),
            (-0.072, -0.241, 0.535),
        ]
    ):
        if i % 2 == 0:
            flour(s, (x, y, z), 0.053, cream if style != 1 else pale, cap, tilt=-0.336, angle=i * 1.23)
        else:
            s.ball("Berry", (x, y, z), 0.034, red if style != 1 else gold, cap, sides=11)
    g.scale = (h * 0.882, h * 0.882, h)
    grow(s, g, begin, begin + 9.426, foot=0.092, lean=R.uniform(-0.42, 0.42), press=0.086, release=0.148)
    peg(s, cap, begin + 4.22, begin + 10.68, from_offset=(0.0, 0.025, 0.276), twist=0.335)


def cypress(s, loc, h, begin, style=0, wide=0.182):
    g = s.group("Cypress", loc)
    c = [willow, pear, olive, leaf][style % 4]
    s.ball(
        "Flame tree",
        (0, 0, 0.476),
        (wide, wide, 0.522),
        c,
        g,
        shape=1.15,
        taper=0.337,
        sides=24,
        wobble=0.071,
        bend=0.024,
    )
    for j in range(5):
        v = j / 5
        for d in (-1, 1):
            x = d * wide * 0.389 * (1 - v * 0.417)
            y = -wide * (0.24 + 0.77 * sin(pi * (0.22 + 0.729 * v))) * (1 - v * 0.201)
            s.ball(
                "Leaf pinch",
                (x, y, 0.146 + v * 0.774),
                (0.024, 0.031, 0.057),
                [fern, lichen, lime, pear][style % 4],
                g,
                (0.297, d * 0.575, 0.0),
                sides=11,
                taper=0.053,
            )
    g.scale = (1, 1, h)
    grow(s, g, begin, begin + 7.21, foot=0.106, twist=0.318, lean=0.162 * cos(begin))


def bush(s, loc, r, begin, palette=0, bloom=True):
    R = rand(("Spring", loc))
    g = s.group("Clump", loc)
    colors = [[hedge, leaf, sage], [willow, fern, leaf], [olive, pear, sage], [leaf, "#65B02B", "#95C94B"]][
        palette % 4
    ]
    for j in range(3):
        x = (j - 1) * 0.429
        w = [0.532, 0.686, 0.507][j]
        s.ball(
            "Soft hedge",
            (x, 0.05 if j != 1 else 0, w * 0.397),
            (w, w * 0.902, w * 0.869),
            colors[j],
            g,
            sides=16,
            wobble=0.057,
            shape=0.897,
        )
    for j in range(5):
        a = (j - 2) * 0.367
        x = sin(a) * 0.926
        z = 0.295 - 0.221 * abs(x)
        s.ball(
            "Leaf",
            (x, -0.448 * cos(a) - 0.078, z),
            (0.167, 0.113, 0.317),
            colors[(2 * j) % 3] if j % 2 else lime,
            g,
            (-0.492, a + 0.409 * sin(j * 4), 0.0),
            sides=11,
            wobble=0.087,
            taper=0.308,
        )
    if bloom:
        for j in range(3):
            x = (j - 1) * 0.557 + 0.036 * R.random()
            y = -0.446 + 0.082 * abs(x)
            ang = R.uniform(-0.639, 0.641)
            z = [0.463, 0.674, 0.534][j] + R.uniform(-0.09, 0.067)
            w = [0.185, 0.276, 0.21][j]
            c = [
                [vanilla, gold, lemon],
                [peach, rasp, blush],
                [rose, cream, rasp],
                [lemon, peach, vanilla],
            ][palette % 4][j]
            if j == 1 and palette % 2:
                s.ball("Rose", (x, y + 0.081, z), (w, 0.235, w), c, g, sides=19, shape=0.797)
                twist(
                    s,
                    "Folded heart",
                    (x, y - 0.094, z + 0.105),
                    w,
                    blush if c == rasp else gold,
                    g,
                    angle=ang,
                    tilt=-0.429,
                    loops=1.749,
                    tube=0.144,
                )
            else:
                flour(s, (x, y, z), w, c, g, angle=ang, tilt=-0.475, petals=(j == 1 and r > 0.44))
    g.scale = (r, r * 0.943, r)
    grow(s, g, begin, begin + 6.891, foot=r * 0.595, press=0.159, lean=0.206 * sin(begin), release=0.189)
    return g


def fleur(s, pos, r, begin, palette=0, stripe=0):
    g = s.group("Enameled flower", pos)
    c = [peach, lemon, rasp, cream, shell, violet][palette % 6]
    s.ball("Button", (0, 0.01, 0.07), (0.232, 0.228, 0.097), olive, g, sides=12)
    for j in (-1, 1):
        s.ball(
            "Pinched leaf",
            (j * 0.116, 0, 0.162),
            (0.067, 0.087, 0.169),
            fern if j == -1 else sage,
            g,
            (-0.119, j * 0.878, 0),
            taper=0.276,
            sides=13,
        )
    if stripe:
        for j in range(3):
            a = (j - 1) * 0.683
            s.ball(
                "Tulip",
                (0.07 * sin(a), -0.054 * cos(a), 0.288 + 0.035 * cos(a)),
                (0.086, 0.08, 0.134),
                c if j != 1 else blush if palette != 1 else gold,
                g,
                (-0.311, a * 0.667, 0.0),
                sides=13,
                taper=0.178,
            )
    else:
        flour(s, (0, -0.064, 0.239), 0.176, c, g, tilt=-0.879, angle=r * 0.789, petals=True)
    g.scale = (r,) * 3
    grow(s, g, begin, begin + 5.88, foot=r * 0.216, twist=0.447, lean=0.36, release=0.196)


def plant(s):
    R = rand("Garden plan")
    # Cross a distant ridge of taller trees, leaving the centre and clock face clear.
    for j, (x, y, h, w, f) in enumerate(
        [
            (-4.84, 2.989, 2.624, 1.296, 2),
            (-4.15, 3.394, 3.252, 1.347, 1),
            (-3.267, 3.762, 2.647, 1.179, 0),
            (-2.68, 4.026, 3.761, 1.531, 2),
            (-1.873, 4.198, 2.53, 1.292, 0),
            (2.226, 3.987, 3.122, 1.592, 0),
            (3.361, 3.681, 2.991, 1.312, 2),
            (4.009, 3.195, 3.973, 1.443, 0),
            (5.714, 2.654, 2.251, 1.085, 1),
            (6.625, 1.991, 1.87, 0.974, 2),
        ]
    ):
        fir(s, (x, y, 0.011), h, w, 120.4 + 22 * R.random(), f, R.uniform(-0.184, 0.184))
    for j, (x, y, h, p) in enumerate(
        [
            (-5.535, 2.407, 1.975, 1),
            (-3.859, 2.393, 1.682, 3),
            (4.947, 2.422, 2.86, 1),
            (4.265, 2.169, 2.019, 2),
            (-6.532, 1.905, 1.668, 3),
            (-6.45, -1.073, 1.575, 0),
            (5.161, -1.839, 1.107, 2),
        ]
    ):
        cloudtree(s, (x, y, 0.023), h, p, 133.9 + j * 2.246)
    for j, (x, y, h, w, p) in enumerate(
        [
            (-6.983, -0.799, 1.236, 0.716, 2),
            (-4.629, -0.715, 1.219, 0.581, 0),
            (-4.987, -1.186, 0.71, 0.464, 1),
            (5.853, -1.698, 0.87, 0.61, 0),
            (4.603, -1.225, 1.315, 0.752, 1),
            (-4.225, 1.427, 1.48, 0.734, 0),
        ]
    ):
        fir(s, (x, y, 0.014 if j != 5 else 0.379), h, w, 144.76 + j * 1.468, p, 0.089)
    for d in (-1, 1):
        for j, (x, y, h, p) in enumerate(
            [
                (3.492, 0.087, 1.081, 0),
                (2.184, -0.507, 0.91, 2),
                (1.037, -0.99, 0.659, 0),
                (3.123, -0.073, 0.625, 1),
            ]
        ):
            cypress(s, (x * d, y, 0.384), h, 124.216 + j * 2.81 + d * 2.41, p)
        for j, (x, y, r) in enumerate(
            [
                (1.443, -1.115, 0.276),
                (1.839, -0.99, 0.226),
                (2.277, -0.893, 0.34),
                (2.733, -0.698, 0.23),
                (3.096, -0.489, 0.337),
                (3.455, -0.233, 0.263),
                (3.859, 0.079, 0.286),
                (4.124, 0.331, 0.221),
            ]
        ):
            bush(s, (x * d, y, 0.361), r, 134.26 + j * 1.48 + d * 1.64, (j + 1) % 4, j % 3 != 0)
        for j, (x, y, r) in enumerate(
            [
                (1.247, -3.654, 0.382),
                (1.718, -3.317, 0.332),
                (2.147, -3.101, 0.411),
                (2.641, -2.972, 0.357),
                (3.054, -2.653, 0.362),
                (3.49, -2.51, 0.477),
                (3.924, -2.286, 0.403),
                (4.434, -2.036, 0.548),
                (4.827, -1.736, 0.425),
                (5.264, -1.851, 0.492),
                (5.729, -1.548, 0.376),
                (6.231, -1.278, 0.497),
                (6.629, -0.95, 0.379),
                (6.97, -0.749, 0.469),
                (7.127, -0.197, 0.348),
            ]
        ):
            if d == 1 and 1 <= j <= 4:
                continue
            bush(
                s,
                (x * d, y, 0.036),
                r,
                148.412 + j * 0.93 + d * 1.931,
                (j + int(d)) % 4,
                j not in (2, 5, 9, 11),
            )
        for j, (x, y, w, m) in enumerate(
            [
                (1.09, -4.071, 0.773, 0),
                (1.55, -3.99, 0.741, 1),
                (1.94, -3.771, 0.97, 0),
                (2.36, -3.644, 0.776, 1),
                (2.826, -3.429, 1.131, 1),
                (3.13, -3.208, 0.746, 0),
                (3.51, -3.175, 1.049, 0),
                (4.029, -2.93, 1.216, 0),
                (4.384, -2.741, 0.734, 1),
                (4.851, -2.517, 0.837, 0),
                (5.287, -2.526, 0.969, 1),
                (5.861, -2.219, 0.857, 0),
                (6.352, -1.874, 0.716, 0),
            ]
        ):
            if d == 1 and 1 <= j <= 5:
                continue
            fleur(s, (d * x, y, 0.027), w, 160.136 + j * 0.867 + d * 1.421, (j + int(d)) % 5, m)
        for j in range(20):
            a = 0.122 + 0.979 * R.random()
            x = d * 6.895 * sin(a)
            y = -4.781 * cos(a) + R.uniform(0.037, 0.372)
            if d == 1 and x < 3.552:
                continue
            t = R.uniform(0.033, 0.099)
            o = s.ball(
                "Dropped sweet",
                (x, y, 0.047),
                (t, t * 0.946, t * 0.563),
                [lichen, lemon, cream, leaf][j % 4],
                shape=0.789,
                sides=10,
            )
            peg(s, o, 161.811 + j * 0.584, 166.514 + j * 0.584, from_offset=(0, 0, 0.342), vertical=True)
    for ix, (x, y, r) in enumerate(
        [(-4.356, -1.735, 0.959), (4.99, -1.864, 0.877), (-6.811, -0.917, 0.7), (6.683, -1.13, 0.74)]
    ):
        o = lantern(s, (x, y, 0.031), None, r)
        grow(s, o, 146.678 + ix * 2.47, 154.71 + ix * 2.42, press=0.04, lean=0.237 * sin(ix))
