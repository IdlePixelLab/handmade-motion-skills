"""Sprig, a round penguin chick. Run with felt-stopmotion/scripts/render.py."""

from math import cos, pi, sin, sqrt, tau

import numpy as np
from wool import softened, star2

ASPECT, SEED, POSES = 4 / 3, 31, 12
BLUE, CREAM, ORANGE = "#162F4B", "#FFF3DA", "#F8641C"


def build(s):
    s.loose = 0.45
    with s.layer("01 • Mint seamless paper"):
        run = (
            [(-8, 0)]
            + [(1.6 + 1.5 * sin(i * pi / 32), 1.5 - 1.5 * cos(i * pi / 32)) for i in range(17)]
            + [(3.1, 8)]
        )
        s.mesh(
            "Paper cove",
            [(x, y, z) for y, z in run for x in (-12, 12)],
            [(i, i + 1, i + 3, i + 2) for i in range(0, len(run) * 2 - 2, 2)],
            (0, 0, 0),
            "#B0DFD8",
            kind="plain",
            fuzz=None,
        )
    with s.layer("02 • Sprig"):
        body = s.track(s.group("Weight over feet"), "rotation_euler")
        for d in (-1, 1):
            s.puff(
                "Amber slipper",
                (0.342 * d, -0.349, 0.112),
                (0.265, 0.337, 0.129),
                "#F8A12B",
                rot=(0, 0, 0.31 * d),
                shape=0.81,
                fuzz="wool",
                length=0.66,
            )
        s.puff(
            "Indigo coat",
            (0, 0, 0.807),
            (0.868, 0.722, 0.803),
            "#1B3B57",
            body,
            shape=0.94,
            taper=0.06,
            fuzz="soft",
            density=2.3,
            length=0.76,
            selector=lambda p, n: np.where((p[:, 1] < -0.18) & (np.abs(p[:, 0]) < 0.69), 0, 1.0),
        )
        s.puff(
            "Cream belly",
            (0, -0.282, 0.756),
            (0.714, 0.475, 0.637),
            CREAM,
            body,
            fuzz="soft",
            density=2.2,
            length=0.58,
            wobble=0.008,
            selector=lambda p, n: np.where(
                (p[:, 2] > 0.27) | ((np.abs(p[:, 0]) < 0.46) & (p[:, 2] > -0.31)), 0.02, 1
            ),
        )
        head = s.track(s.group("Cap tilt", (0, -0.012, 1.453), body), "rotation_euler")
        s.puff(
            "Cap",
            (0, 0, 0),
            (0.847, 0.706, 0.78),
            BLUE,
            head,
            fuzz="soft",
            density=3.8,
            length=0.76,
            wobble=0.009,
            selector=lambda p, n: np.where((p[:, 1] < -0.23) & (p[:, 2] < 0.4), 0, 1.0),
        )
        for i, (x, angle) in enumerate([(-0.055, -0.68), (0.012, 0.29)]):
            s.puff(
                "Sprout",
                (x, 0.003, 0.759),
                (0.057, 0.068, 0.147 - 0.02 * i),
                BLUE,
                head,
                (0, angle, 0),
                taper=0.35,
                fuzz="soft",
                density=2,
                length=0.69,
            )

        def chin(x, z):
            return -0.706 * sqrt(max(0.01, 1 - (x / 0.847) ** 2 - (z / 0.78) ** 2))

        side = [
            (0.12, 0.33),
            (0.28, 0.391),
            (0.47, 0.368),
            (0.627, 0.216),
            (0.676, -0.032),
            (0.634, -0.26),
            (0.49, -0.427),
            (0.265, -0.522),
        ]
        mask = s.patch(
            "Heart mask",
            (0, 0, 0),
            [(0, 0.21)] + side + [(0, -0.543)] + [(-x, z) for x, z in reversed(side)],
            0.064,
            CREAM,
            head,
            soften=3,
            dome=0.08,
            fuzz=None,
        )
        for v in mask.data.vertices:
            v.co.y += chin(v.co.x, v.co.z) - 0.007
        mask.data.update()
        s.add_fuzz(
            mask,
            CREAM,
            "soft",
            mult=2.18,
            length=0.55,
            selector=lambda p, n: np.where((np.abs(p[:, 0]) < 0.49) & (p[:, 2] > -0.22), 0.18, 1),
        )
        for d in (-1, 1):
            eye = s.puff(
                "Glass currant",
                (0.324 * d, chin(0.324, 0.005) - 0.044, 0.005),
                (0.084, 0.068, 0.092),
                "#171022",
                head,
                (0, 0, 0.30 * d),
                fuzz=None,
                kind="eye",
                wobble=0,
            )
            s.puff("Window glint", (-0.021, -0.061, 0.03), 0.013, "#FFF9E3", eye, fuzz=None, kind="glow")
            s.puff(
                "Peach cheek",
                (0.454 * d, chin(0.454, -0.149) - 0.039, -0.149),
                (0.108, 0.022, 0.055),
                "#FF9A83",
                head,
                (0.165, 0, 0.53 * d),
                fuzz="pressed",
                length=0.5,
            )
        s.puff(
            "Beak underside",
            (0, -0.751, -0.164),
            (0.112, 0.095, 0.055),
            "#E37421",
            head,
            fuzz="pressed",
            length=0.45,
        )
        s.puff(
            "Corn beak",
            (0, -0.775, -0.11),
            (0.152, 0.147, 0.077),
            "#FFB830",
            head,
            rot=(0.122, 0, 0),
            taper=0.075,
            fuzz="pressed",
            length=0.46,
        )
        for d in (-1, 1):
            pivot = s.group("Flipper pivot", (0.752 * d, -0.14, 0.966), body)
            if d == 1:
                wave = s.track(pivot, "rotation_euler")
            else:
                pivot.rotation_euler.y = 0.535
            s.puff(
                "Padded flipper",
                (0, 0, -0.318),
                (0.202, 0.153, 0.51),
                BLUE,
                pivot,
                taper=0.188,
                bend=0.047 * d,
                fuzz="soft",
                density=2.8,
                length=0.74,
            )
    with s.layer("03 • Tangerine bib"):
        for d in (-1, 1):
            s.sweep(
                "Shoulder tie",
                [
                    (0.337 * d, -0.609, 0.945),
                    (0.534 * d, -0.509, 1.009),
                    (0.676 * d, -0.358, 1.067),
                    (0.776 * d, -0.113, 1.097),
                    (0.719 * d, 0.31, 1.116),
                ],
                [0.078, 0.076, 0.073, 0.067, 0.05],
                ORANGE,
                body,
                flatten=0.77,
                fuzz="wool",
                length=0.66,
            )
        outline = [
            (0, 0.215),
            (0.262, 0.259),
            (0.444, 0.309),
            (0.472, 0.166),
            (0.456, -0.047),
            (0.337, -0.242),
            (0.149, -0.325),
            (0, -0.335),
        ]
        outline += [(-x, z) for x, z in reversed(outline[1:-1])]

        def bib_curve(x, z):
            return -0.282 - 0.475 * sqrt(max(0.01, 1 - (x / 0.714) ** 2 - ((z + 0.001) / 0.637) ** 2))

        bib = s.patch(
            "Persimmon bib", (0, 0, 0.757), outline, 0.082, ORANGE, body, soften=3, dome=0.10, fuzz=None
        )
        for v in bib.data.vertices:
            v.co.y += bib_curve(v.co.x, v.co.z) - 0.012
        bib.data.update()
        s.add_fuzz(bib, ORANGE, "wool", mult=1.7, length=0.69)
        s.stitch(
            "Butter hem",
            [(x * 0.88, bib_curve(x * 0.88, z * 0.86) - 0.057, z * 0.86) for x, z in softened(outline, 3)],
            "#FFE7A3",
            bib,
            closed=True,
            r=0.009,
            step=0.064,
        )
        # Satin stitches span the width of each of the five arms.
        arms = star2(0.218, inner=0.465, tilt=0.095)
        silk = []
        for j in range(0, 10, 2):
            tip = np.array(arms[j])
            a, b = np.array(arms[j - 1]), np.array(arms[(j + 1) % 10])
            for k in range(-4, 11):
                t = k / 11

                def edge(p):
                    return p * (1 + t * 2.33) if k < 0 else p * (1 - t) + tip * t

                u, v = edge(a), edge(b)
                line = []
                for f, h in [(0, -0.006), (0.1, 0.01), (0.5, 0.022), (0.9, 0.01), (1, -0.006)]:
                    x, z = u * (1 - f) + v * f
                    z -= 0.046
                    line.append((x, bib_curve(x, z) - 0.061 - h, z))
                silk.append(line)
        s.cords("Starlight satin", silk, 0.009, "#FFE381", bib, precision=3)
    with s.layer("04 • Softboxes"):
        s.studio_light(0.59, at=(0, 0, 1.08), power=0.82, bg="#DBF3FF", bounce=0.39)
        s.camera((-0.42, -6.5, 2.32), (0.143, 0, 1.114), lens=61, focus=(0, -0.596, 1.27), fstop=3.8)

    def pose(t):
        phase = tau * t
        wave.rotation_euler = (
            0.12 + 0.085 * cos(phase),
            -1.68 - 0.80 * sin(phase),
            -0.15 + 0.11 * cos(phase),
        )
        body.rotation_euler.y = -0.025 * sin(phase - 0.42)
        head.rotation_euler.y = -0.055 - 0.065 * sin(phase - 0.95)
        head.rotation_euler.z = 0.042 + 0.034 * cos(phase - 0.8)

    return pose
