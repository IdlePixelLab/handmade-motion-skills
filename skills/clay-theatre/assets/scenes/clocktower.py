"""Royal icing town of geometric façades, a clock sun and a turning windmill."""

from math import cos, sin, pi
from clay import smooth, T
from knead import grow, peg
from press import (
    seal,
    solid,
    ribbon,
    cream,
    vanilla,
    red,
    gold,
    rasp,
    lemon,
    sky,
    ciel,
    aqua,
    plum,
    blue,
    rose,
    violet,
    ivory,
    sea,
)
from citadel import plate


def cut(s, name, x, z, w, h, c, root, y=-0.041, d=0.088, angle=0):
    return s.block(
        name, (x, y, z), (w * 0.5, d * 0.5, h * 0.5), c, root, (0, angle, 0), bevel=min(0.045, h * 0.18)
    )


def face(s, root):
    clock = s.group("Grand clock", (0, -0.438, 2.36), root)
    rays = s.group("Sunbeams", (0, 0, 0.0), clock)
    seal(
        s,
        "Sunburst",
        (0, 0, 0),
        1.047,
        lemon,
        rays,
        points=16,
        inside=0.71,
        soft=1,
        depth=0.11,
        kind="foil",
    )
    for j, (r, c) in enumerate(
        [(0.758, red), (0.706, ivory), (0.657, blue), (0.557, gold), (0.518, cream)]
    ):
        s.tablet(
            "Round clock",
            (0, -0.083 * j - 0.029, 0),
            r,
            0.129,
            c,
            clock,
            edge=0.053,
            rot=(pi / 2, 0, 0),
            wobble=0.014,
        )
    for k in range(12):
        t = k * pi / 6
        col = rasp if k % 3 == 0 else plum
        s.ball(
            "Hour",
            (0.424 * sin(t), -0.501, 0.424 * cos(t)),
            (0.031, 0.026, 0.071 if k % 3 == 0 else 0.042),
            col,
            clock,
            (0, t, 0),
            shape=0.666,
            sides=15,
        )
        s.ball(
            "Clock bulb",
            (0.606 * sin(t), -0.336, 0.606 * cos(t)),
            0.042,
            "#FFCE60",
            clock,
            kind="light",
            sides=14,
        )
    hands = []
    for j, (h, c) in enumerate(((0.286, plum), (0.388, rasp))):
        hand = s.track(s.group("Clock hand", (0, -0.539 - j * 0.055, 0), clock), "rotation_euler")
        s.roller("Indicator", (0, 0, -0.103), (0, 0, h), 0.034 if j == 0 else 0.024, c, hand, sides=14)
        s.ball("Lozenge", (0, 0, h - 0.042), (0.057, 0.037, 0.094), c, hand, taper=0.26, sides=14)
        hands.append(hand)
    s.ball("Cap", (0, -0.626, 0), (0.077, 0.076, 0.079), gold, clock, kind="foil")
    peg(s, clock, 134.132, 143.549, (0, 0.4, -0.49), twist=1.64, release=0.235)

    @s.cue
    def tick(i):
        t = min(max(i - 146, 0), 107)
        shift = (t // 4 + smooth(2.0, 3.64, t % 4)) * T / 60
        hands[0].rotation_euler.y = -1.166 + shift / 12
        hands[1].rotation_euler.y = 0.341 + shift


def steeple(s, o, x, foot, w, h, c, pattern, k):
    base = s.group("Lantern village", (x, -0.005, foot), o)
    s.block("A slab", (0.0, 0.299, h * 0.5), (w * 0.5, 0.398, h * 0.5), c, base, bevel=0.078)
    for d in [-1, 1]:
        cut(s, "Cream corner", d * (w * 0.5 - 0.061), h * 0.5, 0.081, h - 0.039, cream, base, y=-0.117)
    for j in range(4):
        seal(
            s,
            "Coloured tile",
            ((j % 2 - 0.5) * w * 0.39, -0.171, h * (0.44 + 0.144 * (j // 2))),
            w * 0.124,
            lemon if j % 2 else rose,
            base,
            points=4,
            soft=1,
            angle=0.176 * (j % 2),
        )
    for j in range(2):
        plate(
            s,
            base,
            "Toy window",
            ((j - 0.5) * w * 0.349, -0.116, h * 0.109),
            w * 0.189,
            h * 0.243,
            0.075,
            plum,
            edge=0.023,
        )
        plate(
            s,
            base,
            "Lit slit",
            ((j - 0.5) * w * 0.349, -0.152, h * 0.123),
            w * 0.1,
            h * 0.176,
            0.044,
            "#F9AB49",
            edge=0.015,
            kind="light",
        )
    cut(s, "Base", 0, h * 0.063, w * 1.064, 0.151, ivory, base, y=-0.094, d=0.326)
    cut(s, "Cornice", 0, h - 0.096, w * 1.15, 0.212, ivory, base, y=0.169, d=0.796)
    cut(s, "Cornice", 0, h - 0.143, w * 1.194, 0.064, gold, base, y=0.136, d=0.885)
    if pattern == 0:
        # Stacked slices of a bulb dome.
        s.lathe(
            "Mango dome",
            (0, 0.226, h),
            [
                (w * r, w * z)
                for r, z in [
                    (0.4, 0),
                    (0.55, 0.156),
                    (0.571, 0.312),
                    (0.515, 0.465),
                    (0.37, 0.61),
                    (0.161, 0.794),
                    (0.062, 0.945),
                    (0.009, 1.02),
                ]
            ],
            gold,
            base,
            wobble=0.027,
        )
        for j in range(6):
            a = T * j / 6
            pts = [
                (w * r * sin(a), 0.226 - w * r * cos(a), h + w * z)
                for r, z in [
                    (0.457, 0.051),
                    (0.557, 0.169),
                    (0.561, 0.369),
                    (0.525, 0.491),
                    (0.361, 0.628),
                    (0.142, 0.839),
                    (0.029, 0.989),
                ]
            ]
            s.cord("Peel", pts, 0.03, lemon, base, precision=2)
        s.ball("Top", (0, 0.226, h + w * 1.031), 0.068, rasp, base)
    else:
        h0 = w * 0.736
        solid(
            s,
            "Triangle",
            (0, 0.23, h - 0.004),
            [(-w * 0.62, 0), (w * 0.62, 0), (0, h0)],
            0.741,
            rasp if pattern == 1 else sea,
            base,
            0.047,
        )
        seal(s, "Small jewel", (0, -0.146, h + 0.244 * w), w * 0.181, lemon, base, points=4, soft=1)
        s.roller(
            "High needle", (0, 0.23, h + h0 - 0.075), (0, 0.23, h + h0 + 0.341), 0.024, gold, base, sides=14
        )
        ribbon(
            s,
            "Little streamer",
            (0, 0.231, h + h0 + 0.264),
            0.476,
            0.154,
            blue if pattern == 1 else red,
            base,
        )
    grow(
        s,
        base,
        123.097 + 1.558 * k,
        135.784 + 1.52 * k,
        foot=0.099,
        lean=0.266 * cos(k * 3.94),
        twist=0.116 * sin(k * 2.08),
    )
    return base


def village(s):
    g = s.group("La ville de midi", (-5.742, 0.85, -0.006), rot=(0, 0, 0.243))
    # Keep the clock's flat planes different from the central round castle.
    pedestal = s.group("Quay", (0, 0, 0), g)
    grow(s, pedestal, 117.471, 130.972, wide=0.624)
    s.block("Pool wall", (0, -0.18, 0.148), (1.879, 1.072, 0.15), "#D48A61", pedestal, bevel=0.137)
    s.block("Panel", (0, -0.211, 0.266), (1.856, 1.083, 0.082), cream, pedestal, bevel=0.066)
    s.block("Canal", (0, -0.421, 0.318), (1.741, 0.825, 0.058), aqua, pedestal, bevel=0.054, kind="glaze")
    g2 = s.group("Chiming hall", (0, -0.192, 0.314), g)
    s.block("Sugar tower", (0, 0.074, 1.124), (0.815, 0.527, 1.147), "#5DBDAF", g2, bevel=0.089)
    for d in (-1, 1):
        cut(s, "Inlaid column", 0.699 * d, 1.208, 0.106, 1.967, vanilla, g2, y=-0.471, d=0.079)
        for q in range(5):
            s.ball(
                "Bead", (0.698 * d, -0.516, 0.469 + q * 0.22), 0.041, rasp if q % 2 else blue, g2, sides=14
            )
    for j, (w, h, c) in enumerate(
        [(1.296, 1.477, cream), (1.166, 1.361, "#FFCB40"), (1.036, 1.286, blue), (0.929, 1.211, plum)]
    ):
        plate(s, g2, "Boat tunnel", (0, -0.437 - j * 0.05, 0), w, h, 0.114, c, 0.046, point=0.556)
    seal(s, "North star", (0, -0.681, 0.826), 0.278, lemon, g2, points=8, inside=0.49, soft=1, kind="light")
    for k in range(5):
        x = (k - 2) * 0.178
        cut(s, "Water level", x, 0.102 + 0.05 * cos(k), 0.221, 0.055, sky, g2, y=-0.68)
    grow(s, g2, 119.693, 134.643, foot=0.136, press=0.217, wide=0.498, twist=0.163)
    for d in (-1, 1):
        steeple(
            s,
            g,
            1.238 * d,
            0.339,
            0.731,
            1.657 if d < 0 else 1.31,
            "#E86593" if d < 0 else violet,
            0 if d > 0 else 1,
            1 if d < 0 else 4,
        )
        steeple(s, g, 1.671 * d, 0.33, 0.35, 1.147, "#36ADBB", 2 if d > 0 else 0, 5 if d < 0 else 3)
    # Two hidden, higher buildings, making an asymmetric horizon.
    for j, d in enumerate((-1, 1)):
        grp = s.group("A second row", (0.798 * d, 0.59, 0.319), g)
        steeple(
            s,
            grp,
            0,
            0.0,
            0.512,
            2.349 if j == 0 else 2.035,
            sky if not j else "#FF9F78",
            0 if j == 0 else 2,
            2 + j,
        )
    face(s, g2)
    fan = s.group("Windmill", (-1.27, -0.202, 2.314), g)
    wheel = s.track(s.group("Hands of the windmill", (0, 0, 0), fan), "rotation_euler")
    for j in range(4):
        a = T * j / 4
        blade = s.group("Blade", (0, 0, 0), wheel, (0, a, 0))
        s.roller("Spoke", (0, 0, 0), (0, 0, 0.671), 0.033, cream, blade, sides=16)
        solid(
            s,
            "Mint blade",
            (0, -0.038, 0),
            [(0, 0.066), (0, 0.635), (-0.172, 0.492), (-0.135, 0.282)],
            0.073,
            sky if j % 2 else gold,
            blade,
            0.025,
        )
    s.ball("Hub", (0, -0.065, 0), 0.095, rasp, wheel)
    peg(s, fan, 136.873, 145.21, (0, 0.364, -0.132))

    @s.cue
    def rotating(i):
        wheel.rotation_euler.y = 0.717 + max(0, i - 143) * 0.048

    # Small excursion boat at the exit.
    skiff = s.group("Toy boat", (0, -0.976, 0.381), g)
    s.ball("Hull", (0, 0, 0.036), (0.47, 0.181, 0.116), rasp, skiff, shape=0.743)
    s.ball("Rim", (0, 0, 0.079), (0.454, 0.179, 0.067), gold, skiff, shape=0.789)
    for j in range(3):
        s.ball("Parcel", ((j - 1) * 0.211, 0, 0.158), (0.088, 0.11, 0.129), [lemon, rose, ciel][j], skiff)
    peg(s, skiff, 140.6, 147.747, (0, 0.061, 0.412), vertical=True)
    g.scale = (0.857, 0.88, 1.018)
    return g
