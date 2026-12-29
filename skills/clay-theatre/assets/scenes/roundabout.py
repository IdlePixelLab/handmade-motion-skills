"""Six pocket ponies on an articulated merry-go-round. Canopy built wedge by wedge."""

from math import pi, sin, cos
from clay import T
from press import (
    seal,
    cream,
    vanilla,
    ochre,
    gold,
    lemon,
    red,
    rasp,
    rose,
    shade,
    blue,
    plum,
    sea,
    ivory,
    violet,
    ribbon,
    rivet,
    loaf,
)
from knead import sculpt, grow, peg, throw


def horse(s, parent, accent, hair, i):
    # A high-stepping pony, looking along the local X axis.
    q = s.group("Porcelain pony %d" % (i + 1), (0, 0, 0), parent)
    body = vanilla if i % 3 != 1 else "#FFDEA0"
    s.ball("Haunch", (-0.076, 0, 0), (0.391, 0.159, 0.183), body, q, (0, -0.052, 0), shape=0.94, taper=0.04)
    s.sweep(
        "Arched neck",
        [(0.014, 0, 0.004), (0.173, 0, 0.087), (0.242, 0, 0.236), (0.297, 0, 0.366), (0.338, 0, 0.41)],
        [0.12, 0.169, 0.151, 0.118, 0.084],
        body,
        q,
        sides=16,
        steps=3,
    )
    s.sweep(
        "Muzzle",
        [(0.261, 0, 0.352), (0.335, 0, 0.356), (0.415, 0, 0.312), (0.517, 0, 0.228), (0.574, 0, 0.219)],
        [0.063, 0.133, 0.122, 0.077, 0.023],
        body,
        q,
        sides=16,
        steps=4,
    )
    for d in (-1, 1):
        s.ball(
            "Ear",
            (0.315, d * 0.056, 0.469),
            (0.048, 0.036, 0.122),
            body,
            q,
            (0, 0.264, d * 0.075),
            taper=0.396,
            sides=13,
        )
        s.ball(
            "Brown eye", (0.402, d * 0.104, 0.345), (0.033, 0.018, 0.033), plum, q, sides=12, kind="enamel"
        )
        s.ball("Cheek", (0.35, d * 0.13, 0.285), (0.041, 0.011, 0.024), rose, q, sides=11)
        s.cord(
            "Strap",
            [(0.419, d * 0.087, 0.286), (0.252, d * 0.142, 0.104), (0.057, d * 0.138, 0.123)],
            0.014,
            accent,
            q,
            precision=2,
            roundness=1,
        )
        s.ball("Buckle", (0.437, d * 0.087, 0.274), 0.026, gold, q, sides=11, kind="foil")
    s.ball(
        "Noseband",
        (0.502, 0, 0.235),
        (0.039, 0.087, 0.088),
        accent,
        q,
        (0, 0.568, 0),
        shape=0.592,
        sides=16,
    )
    s.sweep(
        "Flaxen mane",
        [
            (0.397, 0.008, 0.427),
            (0.266, 0, 0.474),
            (0.168, 0.008, 0.367),
            (0.129, 0.011, 0.236),
            (0.017, 0.016, 0.125),
            (-0.051, 0, 0.158),
        ],
        [0.028, 0.073, 0.085, 0.091, 0.067, 0.013],
        hair,
        q,
        steps=3,
        sides=15,
    )
    s.sweep(
        "Streaming tail",
        [
            (-0.309, 0.014, 0.055),
            (-0.476, 0, 0.055),
            (-0.545, 0.015, -0.127),
            (-0.641, 0.011, -0.198),
            (-0.713, 0, -0.141),
        ],
        [0.031, 0.086, 0.107, 0.055, 0.009],
        hair,
        q,
        steps=4,
        sides=14,
    )
    for j in range(3):
        s.ball(
            "Curl",
            (0.191 - 0.053 * j, -0.017, 0.336 - 0.083 * j),
            (0.079, 0.075, 0.059),
            hair,
            q,
            (0, 0.397, 0),
            sides=13,
        )
    s.ball("Saddlecloth", (-0.055, 0, 0.107), (0.181, 0.191, 0.106), accent, q, shape=0.642)
    s.ball("Saddle", (-0.058, 0, 0.161), (0.163, 0.173, 0.084), shade, q, shape=0.773)
    for d in (-1, 1):
        seal(s, "Saddle star", (-0.066, d * 0.188, 0.094), 0.086, lemon, q, soft=1, kind="foil")
    for j, (x, steps) in enumerate(
        [
            (0.118, [(0.262, -0.103), (0.397, -0.099), (0.353, -0.241)]),
            (0.134, [(0.18, -0.197), (0.127, -0.283), (0.104, -0.393)]),
            (-0.28, [(-0.25, -0.185), (-0.386, -0.206), (-0.446, -0.351)]),
            (-0.262, [(-0.215, -0.189), (-0.203, -0.297), (-0.117, -0.363)]),
        ]
    ):
        v = 0.091 * (1 if j % 2 else -1)
        s.sweep(
            "Leg",
            [(x, v, 0)] + [(X, v, z) for X, z in steps],
            [0.071, 0.069, 0.047, 0.041],
            body,
            q,
            sides=14,
            steps=3,
        )
        xx, zz = steps[-1]
        s.ball("Toffee hoof", (xx + 0.009, v, zz), (0.066, 0.063, 0.054), ochre, q, shape=0.711, sides=13)
    q.rotation_euler.y = -0.083 if i % 2 == 0 else 0.076
    return q


def tent(s, parent):
    # Bulging wedge sections instead of a printed radial map.
    w = 1.85
    parts = 14
    rows = [
        (0.003, 1.079),
        (0.118, 1.046),
        (0.181, 0.941),
        (0.271, 0.803),
        (0.398, 0.663),
        (0.597, 0.491),
        (0.834, 0.348),
        (1.073, 0.239),
        (1.367, 0.131),
        (1.628, 0.075),
        (1.773, 0.041),
        (1.819, 0.006),
        (1.813, -0.049),
        (1.775, -0.086),
        (1.536, -0.093),
        (0.989, 0.023),
        (0.513, 0.229),
        (0.061, 0.411),
        (0.003, 0.46),
    ]
    m = 9
    for j in range(parts):
        offset = (j - 0.5) * T / parts
        c = "#E62745" if j % 2 else "#FFF1CC"
        vs = []
        fs = []
        for k, (r, h) in enumerate(rows):
            for b in range(m):
                a = b / (m - 1)
                ang = offset + (a * 1.012 - 0.006) * T / parts
                bump = sin(a * pi) ** 0.61
                z = (
                    h
                    + bump * 0.057 * (r / w) ** 0.5 * (1 if k < 10 else 0.361)
                    + 0.013 * sin(ang * 3.3) * r / w
                )
                rr = r * (1 + 0.0124 * bump)
                vs.append((rr * sin(ang), -rr * cos(ang), z))
                if k * b:
                    n = k * m + b
                    fs.append((n - m - 1, n - 1, n, n - m))
        for a in (0, m - 1):
            indices = [a + m * i for i in range(len(rows))]
            fs.append(tuple(indices[::-1] if a == 0 else indices))
        s.mesh("Pinched canopy gore", vs, fs, (0, 0, 0), c, parent)
        a = offset
        s.cord(
            "Gold piping",
            [(r * sin(a), -r * cos(a), h + 0.025) for r, h in rows[1:12]],
            0.022,
            gold,
            parent,
            roundness=2,
            precision=3,
            kind="foil",
        )
        a = T * j / parts
        pt = (1.793 * sin(a), -1.793 * cos(a), -0.123)
        s.ball(
            "Piped scallop",
            pt,
            (0.412, 0.086, 0.189),
            "#CD243C" if j % 2 else "#F2B425",
            parent,
            rot=(0, 0.01 * cos(j), a),
            shape=0.883,
            sides=19,
        )
        for scale, col in [(1, cream), (0.767, "#167E9A")]:
            s.ball(
                "Fabergé oval",
                (
                    (1.872 if scale == 1 else 1.908) * sin(a),
                    -(1.872 if scale == 1 else 1.908) * cos(a),
                    -0.131,
                ),
                (0.152 * scale, 0.061 * scale, 0.121 * scale),
                col,
                parent,
                rot=(0, 0, a),
                sides=16,
            )
        seal(
            s,
            "Carousel star",
            (1.957 * sin(a), -1.957 * cos(a), -0.124),
            0.089,
            lemon,
            parent,
            (0, 0, a),
            soft=1,
            kind="light",
        )
        s.ball(
            "Drop light",
            (1.79 * sin(a), -1.79 * cos(a), -0.303),
            0.064,
            "#FFD268",
            parent,
            kind="light",
            sides=13,
        )
    for z, r, c in [(-0.044, 0.048, ochre), (0.017, 0.049, lemon)]:
        s.loop("Canopy trim", (0, 0, z), 1.82, r, c, parent, n=88, kind="foil")
    s.tablet("Ceiling", (0, 0, -0.177), 1.707, 0.179, "#F39C59", parent, edge=0.045, wobble=0.006)
    s.ball("Strawberry", (0.0, 0, 1.004), (0.248, 0.247, 0.191), gold, parent, taper=0.151, kind="foil")
    s.loop("Fez band", (0, 0, 0.927), 0.251, 0.051, red, parent)
    s.roller("Flagstaff", (0, 0, 1.091), (0, 0, 1.721), 0.034, gold, parent, sides=16, kind="foil")
    ribbon(s, "Flag", (0.01, 0, 1.48), 0.657, 0.23, "#D72952", parent)
    seal(s, "Spark at the top", (0, 0, 1.715), 0.148, lemon, parent, kind="foil")


def ride(s):
    stand = s.group("Le carrousel", (5.92, 0.33, -0.014))
    stand.scale = (0.887, 0.887, 1.003)
    # Heavy plinth first, then turned shaft and ponies, finally the striped roof.
    g = s.group("Roundabout foot", (0, 0, 0), stand)
    sculpt(
        s,
        "Wheel of clay",
        (0, 0, 0),
        loaf(1.926, 0.264, b=0.109),
        ivory,
        g,
        127.3,
        140.65,
        sides=78,
        wobble=0.009,
        style="press",
        stretch=0.317,
        keep_marks=False,
    )
    throw(s, g, 120.8, 127.113, (1.631, 0.781, 0.378), 0.446, -0.46)
    for j, (r, h, z, c) in enumerate(
        [
            (1.971, 0.112, 0.042, "#E88A43"),
            (1.855, 0.119, 0.207, "#338CA0"),
            (1.76, 0.119, 0.293, "#F0785A"),
            (1.683, 0.087, 0.395, "#FFD48F"),
        ]
    ):
        b = s.tablet("Painted rim", (0, 0, z), r, h, c, stand, edge=0.052, wobble=0.008, sides=72)
        peg(s, b, 136.32 + j * 0.65, 141.238 + j * 0.731, (0, 0, -z), vertical=True, release=0.04)
    line = s.group("Gilt rim", (0, 0, 0.276), stand)
    s.loop("Foundation rim", (0, 0, 0), 1.847, 0.023, lemon, line, n=72, kind="foil")
    rivet(s, "Old gold", (0, 0, -0.003), 1.866, 30, 0.037, gold, line, axis="z")
    grow(s, line, 140.747, 144.26, wide=0.716, release=0.03)
    shaft = s.group("Fluted spindle", (0, 0, 0.38), stand)
    grow(s, shaft, 136.918, 146.67, press=0.166)
    s.tablet("Pillar", (0, 0, 0), 0.467, 1.821, "#FFB23E", shaft, edge=0.119)
    for j in range(8):
        a = j * pi / 4
        s.ball(
            "Mirror",
            (sin(a) * 0.441, -cos(a) * 0.441, 0.853),
            (0.161, 0.101, 0.573),
            cream,
            shaft,
            (0, 0, a),
            shape=0.428,
        )
        s.ball(
            "Panel",
            (sin(a) * 0.473, -cos(a) * 0.473, 0.849),
            (0.131, 0.083, 0.524),
            "#318C9A",
            shaft,
            (0, 0, a),
            shape=0.583,
            kind="glaze",
        )
        seal(
            s,
            "Mirror star",
            (0.553 * sin(a), -0.553 * cos(a), 0.867),
            0.129,
            lemon,
            shaft,
            (0, 0, a),
            points=4,
        )
    for z, r in [(0.061, 0.676), (0.2, 0.575), (1.447, 0.576), (1.6, 0.688)]:
        s.tablet("Collar", (0, 0, z), r, 0.15, rasp, shaft, edge=0.055)
        s.loop("Gold edge", (0, 0, z + 0.082), r, 0.026, cream, shaft)
    rotor = s.track(s.group("Horse rotor", (0, 0, 0), stand), "rotation_euler")
    canopy = s.group("Striped tent", (0, 0, 2.329), stand)
    tent(s, canopy)
    grow(s, canopy, 143.77, 156.074, wide=0.81, foot=0.251, twist=-0.377, release=0.169)
    ponies = []
    for j in range(6):
        a = j * T / 6
        pole = s.group("Brass pole", (1.253 * sin(a), -1.253 * cos(a), 0.429), rotor, (0, 0, a))
        grow(s, pole, 138.571 + j * 0.499, 146.733 + j * 0.39, foot=0.092)
        s.tablet(
            "Stick", (0, 0, 0), 0.031, 1.785, gold, pole, sides=16, edge=0.019, kind="foil", wobble=0.015
        )
        for z in (0.064, 1.545):
            s.ball("Pearl", (0, 0, z), (0.066, 0.066, 0.103), lemon, pole, sides=15)
        mount = s.track(s.group("Gallop", (0, 0, 0.793), pole), "location", "rotation_euler")
        h = horse(
            s,
            mount,
            [blue, rasp, sea, violet, rasp, blue][j],
            [gold, "#D96931", rasp, blue, ochre, gold][j],
            j,
        )
        peg(
            s,
            h,
            144.143 + j * 0.893,
            149.517 + j * 0.918,
            (0, 0, -0.441),
            twist=0.437,
            vertical=True,
            release=0.18,
        )
        ponies.append((mount, j))
    s.track(canopy, "rotation_euler")

    @s.cue
    def pose(i):
        q = max(0, i - 151.47)
        turns = q * 0.0389 - 0.129 * (1 - 2.71828 ** (-q * 0.308))
        rotor.rotation_euler.z = 0.228 + turns
        canopy.rotation_euler.z += 0.173 * sin(turns * 0.61)
        for o, k in ponies:
            o.location.z = 0.837 + 0.145 * cos(3.776 * turns + k * pi)
            o.rotation_euler.y = 0.092 * sin(3.77 * turns + k * pi + 0.49)

    return stand
