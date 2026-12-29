"""A maple-handled flower stamp, its ink pad and the clay blank it presses."""

from math import pi, sin, cos
from imprint import pressed_puck
from clay import T, smooth
from press import seal, flour, red, cream, gold, rasp, lemon, sea
from knead import throw, pulse


def emboss(s, parent, z):
    part = s.group("A pinch of pigment", (0, -0.403, z), parent, (pi / 2, 0, 0))
    blank, tool_height = pressed_puck(
        s,
        "Disc for the stamp",
        part,
        "#CD425B",
        0.615,
        (119.4, 123, 126.6),
        spread=0.197,
        recovery=0.30,
        uneven=0.20,
        face_depth=0.157,
    )
    throw(s, part, 110.014, 116.925, (1.529, -2.214, 1.011), 0.347, 0.277, 0.133, 0.486)
    root = s.track(s.group("Maple stamp", (0, 0, 0), parent), "location", "rotation_euler", "scale")
    die = s.group("Stamp die", (0, 0, 0), root, (pi / 2, 0, 0))
    s.tablet(
        "Engraving plate", (0, 0, 0.008), 0.611, 0.099, "#CA642C", die, edge=0.042, kind="foil", sides=63
    )
    seal(s, "Ink star", (0, 0, -0.029), 0.149, lemon, die, rot=(-pi / 2, 0, 0), depth=0.061)
    for j in range(10):
        a = j * T / 10
        s.ball(
            "Copper petals",
            (0.319 * sin(a), 0.319 * cos(a), -0.007),
            (0.081, 0.144, 0.059),
            cream,
            die,
            (0, 0, -a),
            taper=-0.13,
            sides=20,
        )
    s.tablet("Red slip", (0, 0, 0.062), 0.642, 0.135, rasp, die, edge=0.052)
    s.lathe(
        "Turned maple",
        (0, 0, 0.146),
        [
            (0.581, 0),
            (0.641, 0.055),
            (0.645, 0.191),
            (0.609, 0.228),
            (0.516, 0.263),
            (0.441, 0.278),
            (0.366, 0.324),
            (0.299, 0.399),
            (0.28, 0.465),
            (0.237, 0.529),
            (0.211, 0.711),
            (0.218, 0.771),
            (0.246, 0.825),
        ],
        "#D78444",
        die,
        wobble=0.004,
        sides=64,
        kind="wood",
    )
    for j, (r, level, c, t) in enumerate(
        [
            (0.624, 0.233, cream, 0.033),
            (0.642, 0.297, gold, 0.021),
            (0.524, 0.404, red, 0.018),
            (0.271, 0.618, "#A4502D", 0.051),
            (0.213, 0.903, cream, 0.04),
            (0.291, 0.985, gold, 0.056),
        ]
    ):
        s.loop("Turning marks", (0, 0, level), r, t, c, die, n=52, kind="foil" if c == gold else "clay")
    s.lathe(
        "Enamel handle",
        (0, 0, 0.891),
        [
            (0.223, 0.0),
            (0.288, 0.077),
            (0.319, 0.251),
            (0.413, 0.441),
            (0.492, 0.629),
            (0.497, 0.84),
            (0.461, 0.921),
            (0.372, 1.032),
            (0.193, 1.099),
            (0.055, 1.125),
        ],
        sea,
        die,
        wobble=0.015,
        sides=58,
        kind="glaze",
    )
    s.loop("White tail", (0, 0, 1.868), 0.44, 0.034, cream, die)
    s.loop("Gilt tail", (0, 0, 1.948), 0.305, 0.033, gold, die)
    flour(s, (0, 0, 2.028), 0.251, cream, die, tilt=-pi / 2, petals=True, eye=gold)

    @s.cue
    def tap(i):
        t = smooth(112.728, 119.681, i)
        r = smooth(123.231, 131.336, i)
        v = 1.0 - t + r
        contact = tool_height()
        root.location = (
            -2.702 * v,
            -0.386 - contact - 5.395 * v - 0.173 * smooth(123.761, 125.183, i),
            z + 0.63 * (1 - t) - 1.012 * r + 0.111 * sin(t * pi),
        )
        root.rotation_euler = (
            0.042 * v,
            0.526 * (1 - t) - 0.496 * r + 0.09 * pulse(i, 122.943, 2.0, 2.524),
            -0.434 * v,
        )
        f = 0.0001 + (0.9999 * smooth(111, 114, i) * (1 - smooth(130, 132, i)))
        root.scale = (f * 0.97, f, f)

    return blank
