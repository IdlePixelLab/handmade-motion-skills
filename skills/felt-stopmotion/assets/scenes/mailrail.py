"""Curved track, soft toy locomotive, coupling rods and parcels. Motion in arc length."""

import math
from math import atan2, cos, pi, sin

import numpy as np
from mathutils import Vector
from sundries import button, cherry, cream, envelope, flax, honey, stitch_star
from wool import T, ring, smooth

BLOB = "#FFF2D8"
TEAL = "#0D5060"
OCEAN = "#233B56"
RED = "#DE3028"
WARM = "#FA7750"
RIM = "#F5AE3B"
DARK = "#562C36"


def ry(x):
    return -2.092 - 1.26 * cos((x + 1.19) * 0.447) + 0.544 * math.tanh((x - 2.55) / 2.39)


class Rail:
    def __init__(self):
        self.X = np.linspace(-22.0, 22.0, 6001)
        self.Y = np.asarray([ry(x) for x in self.X])
        self.ds = np.r_[0.0, np.cumsum(np.sqrt(np.diff(self.X) ** 2 + np.diff(self.Y) ** 2))]
        self.ds -= np.interp(-2.623, self.X, self.ds)

    def at(self, u, r=0):
        x = float(np.interp(u, self.ds, self.X))
        y = ry(x)
        a = atan2(ry(x + 0.012) - ry(x - 0.012), 0.024)
        return (x - r * sin(a), y + r * cos(a), a)

    def lay(self, s):
        for d in [-1, 1]:
            rail = [(*self.at(t, d * 0.472)[:2], 0.123) for t in np.linspace(-10.3, 13.48, 172)]
            s.cord("Timber rail", rail, 0.059, "#76503A", precision=2)
            s.cord(
                "Rail • highlight", [(x, y, z + 0.032) for x, y, z in rail], 0.038, "#C4874D", precision=2
            )
        for u in np.arange(-9.22, 13.41, 0.391):
            x, y, a = self.at(u)
            group = s.group("Rail tie", (x, y, 0.046), rot=(0, 0, a))
            s.block(
                "Cross tie",
                (0, 0, 0),
                (0.094, 0.621, 0.047),
                "#77432F" if u % 0.82 < 0.4 else "#9F6241",
                group,
                bevel=0.028,
                fuzz="pressed",
                density=0.17,
                length=0.64,
            )
            for d in [-1, 1]:
                s.puff(
                    "Tack",
                    (0, d * 0.557, 0.046),
                    (0.033, 0.034, 0.022),
                    flax,
                    group,
                    sides=12,
                    fuzz=None,
                    kind="brass",
                )
        points = [(*self.at(t, -0.774)[:2], 0.015) for t in np.linspace(-9, 13, 190)]
        s.stitch("Walk border", points, "#F8D896", normal=(0, 0, 1), r=0.018, step=0.185)


def wheel(s, body, x, d, r=0.329, big=False):
    base = s.group("Axle", (x, d * 0.467, 0.17 + r), body)
    # The tyre is symmetrical. Revolve the spokes, pin and centre instead of updating every tuft.
    s.puff(
        "Tyre",
        (0, 0, 0),
        (r, 0.099, r),
        OCEAN,
        base,
        shape=0.951,
        wobble=0.006,
        fuzz="pressed",
        length=0.56,
    )
    s.puff("Rim", (0, d * 0.066, 0), (0.849 * r, 0.055, 0.849 * r), RIM, base, fuzz="pressed", length=0.41)
    s.puff(
        "Nave",
        (0, d * 0.101, 0),
        (0.702 * r, 0.032, 0.702 * r),
        RED if big else TEAL,
        base,
        fuzz="pressed",
        length=0.34,
    )
    root = s.track(s.group("Crank", (0, d * 0.143, 0), base), "rotation_euler")
    cords = []
    for i in range(7 if big else 6):
        a = T * i / (7 if big else 6)
        cords.append(
            [(0.05 * sin(a), 0, 0.05 * cos(a)), (0.701 * r * sin(a), -d * 0.018, 0.701 * r * cos(a))]
        )
    s.cords("Cotton spokes", cords, 0.016, cream, root, roundness=1)
    s.puff("Hub", (0, 0, 0), (0.341 * r, 0.04, 0.341 * r), DARK, root, fuzz=None)
    button(s, root, (0, d * 0.037, 0), r * 0.246, honey, RED)
    s.puff("Eccentric pin", (0.428 * r, 0, 0), (0.049, 0.043, 0.049), cream, root, fuzz=None, kind="plain")
    return root


def car(s):
    g = s.track(s.group("The little engine"), "location", "rotation_euler")
    s.block("Engine • deck", (0, 0, 0.765), (1.399, 0.523, 0.139), DARK, g, bevel=0.067, fuzz="pressed")
    s.block("Engine • rail", (0, 0, 0.827), (1.425, 0.528, 0.062), RED, g, bevel=0.04, fuzz="pressed")
    for d in [-1, 1]:
        s.stitch(
            "Running board",
            [(-1.309, d * 0.529, 0.831), (1.321, d * 0.529, 0.831)],
            flax,
            g,
            step=0.12,
            r=0.013,
            normal=(0, d, 0),
        )
    # Cab window, deep hem and quilted roof.
    s.block(
        "Cab • side",
        (-0.813, 0, 1.318),
        (0.506, 0.478, 0.542),
        RED,
        g,
        bevel=0.085,
        fuzz="wool",
        length=0.80,
    )
    s.block("Cab stripe", (-0.809, 0, 1.042), (0.517, 0.487, 0.061), cherry, g, bevel=0.046, fuzz="pressed")
    for d in [-1, 1]:
        for i, (w, h, col) in enumerate(
            [(0.364, 0.299, flax), (0.311, 0.256, TEAL), (0.259, 0.214, "#7FCFCC")]
        ):
            s.block(
                "Cab pane",
                (-0.808, d * (0.461 + 0.022 * i), 1.457),
                (w, 0.059, h),
                col,
                g,
                bevel=0.059,
                fuzz="pressed",
                length=0.44,
            )
        s.cord("Divider", [(-0.818, d * 0.57, 1.245), (-0.818, d * 0.57, 1.675)], 0.027, cream, g)
        s.stitch(
            "Cab piping",
            [(-1.247, d * 0.481, 1.09), (-1.247, d * 0.481, 1.774)],
            cream,
            g,
            step=0.098,
            r=0.013,
            normal=(0, d, 0),
        )
        s.stitch(
            "Cab piping",
            [(-0.371, d * 0.481, 1.09), (-0.371, d * 0.481, 1.774)],
            cream,
            g,
            step=0.098,
            r=0.013,
            normal=(0, d, 0),
        )
        s.block(
            "Front cabin", (-0.31, d * 0.271, 1.602), (0.028, 0.138, 0.141), flax, g, bevel=0.027, fuzz=None
        )
        s.block(
            "Forward pane",
            (-0.282, d * 0.271, 1.606),
            (0.032, 0.104, 0.106),
            TEAL,
            g,
            bevel=0.032,
            fuzz=None,
        )
    s.block(
        "Velvet roof • binding",
        (-0.806, 0, 1.842),
        (0.617, 0.592, 0.072),
        honey,
        g,
        bevel=0.059,
        fuzz="pressed",
    )
    s.block(
        "Velvet roof",
        (-0.806, 0, 1.936),
        (0.626, 0.618, 0.114),
        TEAL,
        g,
        bevel=0.107,
        fuzz="wool",
        length=0.8,
    )
    s.stitch(
        "Scrolled roof",
        [(-1.325, -0.619, 1.921), (-0.277, -0.619, 1.921)],
        "#9FD2C1",
        g,
        step=0.09,
        r=0.016,
    )
    # Boiler and brass facings.
    boiler = s.group("Boiler • long", (0.387, 0, 1.206), g, (0, pi / 2, 0))
    s.lathe(
        "Boiler casing",
        (0, 0, 0),
        [(0.328, -0.772), (0.397, -0.718), (0.403, -0.611), (0.403, 0.566), (0.394, 0.659), (0.322, 0.707)],
        RED,
        boiler,
        fuzz="wool",
        wobble=0.008,
        length=0.7,
    )
    for i, j in enumerate([-0.551, -0.413, 0.204, 0.538]):
        s.lathe(
            "Gold bands",
            (0, 0, j),
            [(0.389, -0.045), (0.414, -0.036), (0.418, 0.036), (0.389, 0.045)],
            honey if i != 1 else cherry,
            boiler,
            fuzz="pressed",
            length=0.6,
            wobble=0.005,
        )
    g0 = s.group("Shield", (1.055, 0, 1.212), g, (0, 0, pi / 2))
    for j, (r, c) in enumerate([(0.421, RIM), (0.385, OCEAN), (0.32, TEAL)]):
        s.puff(
            "Boiler plate",
            (0, -0.071 * j, 0),
            (r, 0.102, r),
            c,
            g0,
            shape=0.722,
            fuzz="pressed",
            length=0.587,
        )
    s.stitch("Bolts", ring((0, -0.194, 0), 0.338, 40, "y"), honey, g0, closed=True, step=0.138, r=0.016)
    stitch_star(s, g0, (0, -0.246, 0), 0.243, "#FFC344", cream, (0, 0.14, 0))
    chimney = s.group("Stack", (0.816, 0, 1.545), g)
    s.lathe(
        "Stack body",
        (0, 0, 0),
        [(0.201, -0.042), (0.181, 0.044), (0.142, 0.286), (0.166, 0.412), (0.255, 0.547), (0.238, 0.59)],
        TEAL,
        chimney,
        fuzz="wool",
        length=0.655,
    )
    s.lathe(
        "Cornice",
        (0, 0, 0),
        [(0.227, 0.506), (0.251, 0.516), (0.251, 0.601), (0.223, 0.615)],
        RIM,
        chimney,
        fuzz="pressed",
    )
    s.puff("Stack top", (0, 0, 0.604), (0.204, 0.205, 0.024), DARK, chimney, fuzz=None)
    s.puff(
        "Whistle", (0.108, 0, 1.677), (0.185, 0.182, 0.201), honey, g, shape=0.78, fuzz="wool", length=0.631
    )
    s.cord("Whistle brass", ring((0.108, 0, 1.583), 0.20), 0.032, "#D58532", g, cyclic=True)
    s.puff("Lamp shell", (1.194, 0, 1.638), (0.129, 0.131, 0.127), DARK, g, fuzz=None)
    s.puff("Light", (1.279, 0, 1.638), (0.081, 0.103, 0.103), "#FFB837", g, fuzz=None, kind="glow")
    # Mail mark on the open red band.
    envelope(s, g, (0.262, -0.414, 1.222), 0.412, 0.031)
    for d in [-1, 1]:
        s.puff("Bumper", (1.436, d * 0.346, 0.696), (0.12, 0.119, 0.114), OCEAN, g, fuzz="pressed")
    s.block(
        "Pilot",
        (1.408, 0, 0.46),
        (0.123, 0.591, 0.104),
        "#B52A26",
        g,
        rot=(0, 0.12, 0),
        bevel=0.053,
        fuzz="pressed",
    )
    for y in np.linspace(-0.415, 0.415, 5):
        s.cord("Cowcatcher", [(1.514, y, 0.415), (1.512, y, 0.544)], 0.023, flax, g)
    wheels = []
    bars = []
    for d in (-1, 1):
        for x, r in [(-0.861, 0.358), (0.119, 0.358), (0.932, 0.241)]:
            wheels.append((wheel(s, g, x, d, r, True), r))
        bar = s.track(s.group("Coupling", (0, d * 0.691, 0), g), "location")
        s.block(
            "Crank arm",
            (0, 0, 0),
            (0.552, 0.029, 0.038),
            "#CD8A40",
            bar,
            bevel=0.023,
            fuzz=None,
            kind="brass",
        )
        for x in (-0.49, 0.49):
            s.puff("Crank knot", (x, 0.018 * d, 0), (0.049, 0.044, 0.049), cream, bar, fuzz=None)
        bars.append((d, bar))
    return g, wheels, bars


def carriage(s, number):
    g = s.track(s.group("Mail wagon " + str(number)), "location", "rotation_euler")
    col = [TEAL, "#468479"][number]
    s.block("Wagon", (0, 0, 0.816), (0.937, 0.49, 0.246), col, g, bevel=0.076, fuzz="wool", length=0.69)
    s.block("Box trim", (0, 0, 1.034), (0.96, 0.511, 0.049), honey, g, bevel=0.039, fuzz="pressed")
    s.block("Box trim", (0, 0, 0.626), (0.95, 0.513, 0.057), DARK, g, bevel=0.046, fuzz="pressed")
    s.stitch("Wagon piping", [(-0.863, -0.491, 0.712), (0.843, -0.491, 0.712)], flax, g, step=0.11, r=0.014)
    stitch_star(s, g, (0, -0.492, 0.859), 0.185, "#FFBB37", None)
    for d in (-1, 1):
        s.cord("Pinstripe", [(0.211 * d, -0.504, 0.848), (0.786 * d, -0.504, 0.848)], 0.021, cream, g)
    if number == 0:
        for j, (x, z, r) in enumerate([(-0.49, 1.39, -0.235), (0.036, 1.431, 0.031), (0.47, 1.327, 0.201)]):
            envelope(s, g, (x, -0.127 * (j - 1), z), 0.927, r)
    else:
        for j, (x, z, h, c, accent) in enumerate(
            [(-0.494, 1.29, 0.309, "#EE806C", cream), (0.333, 1.381, 0.438, "#EFB334", cherry)]
        ):
            o = s.group("Soft parcel", (x, 0, z), g, (0, [0.079, -0.048][j], 0.035))
            s.block("Box", (0, 0, 0), (0.38, 0.358, h), c, o, bevel=0.066, fuzz="wool", length=0.62)
            s.block("Ribbon", (0, 0, 0), (0.065, 0.369, h + 0.009), accent, o, bevel=0.031, fuzz="pressed")
            s.block("Ribbon", (0, 0, 0), (0.39, 0.366, 0.043), accent, o, bevel=0.023, fuzz="pressed")
            for d in (-1, 1):
                s.cord(
                    "Bow",
                    [(0, 0, h), (0.27 * d, 0.017, h + 0.024), (0.182 * d, -0.018, h + 0.235), (0, 0, h)],
                    0.031,
                    accent,
                    o,
                    precision=5,
                )
    wheels = []
    for d in (-1, 1):
        for x in (-0.63, 0.63):
            wheels.append((wheel(s, g, x, d, 0.271), 0.271))
    return g, wheels


def railway(s):
    rail = Rail()
    rail.lay(s)
    loc, wheels, bars = car(s)
    wagons = [carriage(s, j) for j in [0, 1]]
    joins = []
    for k in range(2):
        g = s.track(s.group("Flexible drawbar"))
        s.cord("Drawbar", [(-0.5, 0, 0), (0.5, 0, 0)], 0.053, DARK, g)
        joins.append(g)
    clouds = []
    for i in range(4):
        g = s.track(s.group("Puff " + str(i)))
        for k, (dx, dy, dz, r) in enumerate(
            [
                (0, 0, 0, 0.197),
                (0.124, 0.053, -0.017, 0.137),
                (-0.14, -0.021, -0.027, 0.132),
                (-0.048, 0.007, 0.118, 0.119),
            ]
        ):
            s.puff(
                "Steam",
                (dx, dy, dz),
                (r * 1.05, r, r * 0.89),
                BLOB,
                g,
                fuzz="down",
                density=1.024,
                length=0.813,
                wobble=0.075,
            )
        clouds.append(g)

    def offset(t):
        v = ((t + 0.358) % 1) - 0.358
        return 26.98 * v - 14.08 * sin(T * v) / T

    def drive(t, wind=None):
        D = offset(t)

        def route(rig, d):
            # Use the chord through the contact axles, not the tangent under the centre.
            # Three axles share a compromise chord. Wagon axles sit directly on it.
            a = 0.664 if rig == loc else 0.63
            x0, y0, _ = rail.at(d - a)
            x1, y1, _ = rail.at(d + a)
            rig.location = ((x0 + x1) / 2, (y0 + y1) / 2, 0)
            rig.rotation_euler.z = atan2(y1 - y0, x1 - x0)

        route(loc, D)
        for w, r in wheels:
            w.rotation_euler.y = D / r
        for d, b in bars:
            a = D / 0.358
            b.location = (-0.371 + 0.428 * 0.358 * cos(a), d * 0.641, 0.528 - 0.428 * 0.358 * sin(a))
        prev = loc
        for i, ((g, pairs), bar) in enumerate(zip(wagons, joins)):
            dist = D - 2.674 - 2.156 * i
            route(g, dist)
            for w, r in pairs:
                w.rotation_euler.y = dist / r
            last = prev.location + Vector((-cos(prev.rotation_euler.z), -sin(prev.rotation_euler.z), 0)) * (
                1.319 if not i else 0.83
            )
            first = g.location + Vector((cos(g.rotation_euler.z), sin(g.rotation_euler.z), 0)) * 0.82
            delta = last - first
            bar.location = (last + first) * 0.5 + Vector((0.0, 0.0, 0.721))
            bar.rotation_euler.z = atan2(delta.y, delta.x)
            bar.scale.x = delta.length + 0.08
            prev = g
        if wind is not None:
            t = wind
        for i, h in enumerate(clouds):
            q = (t * 4 + 0.127 + i * 0.25) % 1.0
            x, y, a = rail.at(D + 0.825 - 1.67 * q**1.34)
            h.location = (x, y + 0.027 + 0.13 * sin(T * q), 2.176 + 1.349 * q + 0.122 * sin(pi * q))
            h.rotation_euler.z = 0.34 * sin(t * T * 3 + i)
            sz = (0.48 + 0.831 * q) * smooth(0, 0.156, q) * (1 - smooth(0.724, 1, q))
            h.scale = (max(0.003, sz),) * 3

    return drive
