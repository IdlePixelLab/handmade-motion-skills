"""Two little visitors. Jointed arms, blinking eyelids and a spare length of red clay."""

from math import sin, cos, pi
from clay import smooth
from knead import grow, pulse
from press import (
    seal,
    flour,
    cream,
    vanilla,
    red,
    gold,
    rasp,
    lemon,
    sky,
    ivory,
    sea,
    sapphire,
    shell,
    night,
    bark,
)

ink = "#351D32"
hair = ["#692D21", "#452233"]
skins = ["#FFB182", "#E98F5C"]


def portrait(s, body, j):
    head = s.track(s.group("Laura" if not j else "Rémi", (0, -0.042, 0.953), body), "rotation_euler")
    s.ball("Hazelnut", (0.0, 0.061, 0.063), (0.44, 0.401, 0.414), hair[j], head, wobble=0.027, shape=0.943)
    s.ball(
        "Face",
        (0, -0.093, -0.013),
        (0.383, 0.346, 0.348),
        skins[j],
        head,
        shape=0.918,
        taper=-0.073,
        wobble=0.011,
    )
    eyes = []
    for d in (-1, 1):
        s.ball("Ear", (d * 0.359, -0.118, -0.03), (0.08, 0.076, 0.086), skins[j], head, sides=18)
        s.ball(
            "Rosy cheeks",
            (d * 0.231, -0.371, -0.101),
            (0.074, 0.021, 0.043),
            "#F46B58" if j else "#F76D70",
            head,
            (0, 0, d * 0.487),
            sides=18,
            wobble=0.015,
        )
        e = s.track(s.group("Eye", (d * 0.147, -0.413, -0.026), head, (0, 0, d * 0.339)), "scale")
        s.ball("One dark dot", (0, -0.01, 0), (0.04, 0.032, 0.057), ink, e, kind="enamel", sides=20)
        s.ball("Catchlight", (-0.009, -0.039, 0.019), 0.012, vanilla, e, kind="light", sides=12)
        eyes.append(e)
        s.cord(
            "Brow",
            [
                (d * (0.095 + 0.106 * u / 6), -0.403 + 0.029 * u / 6, 0.075 + 0.013 * sin(pi * u / 6))
                for u in range(7)
            ],
            0.013,
            hair[j],
            head,
            tapers=[0.25, 0.73, 0.98, 1, 0.925, 0.58, 0.306],
        )
        if not j:
            s.ball(
                "Bunches",
                (0.394 * d, 0.096, -0.118),
                (0.15, 0.141, 0.179),
                hair[j],
                head,
                (0.0, -0.346 * d, 0),
                shape=0.95,
                taper=-0.148,
                sides=19,
            )
            s.ball(
                "Ribbon",
                (0.378 * d, 0.079, -0.008),
                (0.144, 0.128, 0.058),
                red,
                head,
                (0, -0.47 * d, 0),
                sides=16,
            )
            s.ball(
                "Curl",
                (0.356 * d, -0.167, 0.087),
                (0.069, 0.112, 0.171),
                hair[j],
                head,
                (0, -0.205 * d, 0),
                sides=20,
                taper=-0.01,
            )
    for n in range(5):
        u = n - 2
        s.ball(
            "Fringe",
            (0.131 * u, -0.328 + 0.025 * u * u, 0.222 + 0.012 * abs(u)),
            (0.104, 0.084, 0.146 - 0.024 * (n % 2)),
            hair[j],
            head,
            (0.371, -0.159 * u + (-0.381 if j else 0.08), 0.34 * u),
            sides=20,
            taper=0.081,
        )
    s.ball(
        "Nose", (0, -0.434, -0.062), (0.034, 0.023, 0.027), "#F17F55" if j else "#F99468", head, sides=13
    )
    if j:
        s.cord(
            "Little smile",
            [
                (0.068 * sin(u * 0.179), -0.413 + 0.009 * cos(u * 0.179), -0.091 - 0.048 * cos(u * 0.179))
                for u in range(-7, 8)
            ],
            0.013,
            ink,
            head,
            tapers=[0.41] + [1.0] * 13 + [0.47],
        )
        s.ball("Cap", (0, 0.002, 0.289), (0.447, 0.418, 0.257), red, head, shape=0.882, taper=0.165)
        s.ball(
            "Visor",
            (-0.028, -0.309, 0.273),
            (0.387, 0.269, 0.051),
            rasp,
            head,
            (-0.092, 0, -0.32),
            shape=0.765,
        )
        s.ball("Button", (0, 0.021, 0.542), 0.051, lemon, head)
        seal(
            s,
            "Lucky star",
            (0, -0.399, 0.384),
            0.091,
            lemon,
            head,
            depth=0.043,
            rot=(-0.44, 0, -0.126),
            soft=1,
        )
    else:
        s.ball(
            "Smile",
            (0, -0.421, -0.121),
            (0.066, 0.024, 0.047),
            ink,
            head,
            shape=0.881,
            taper=-0.279,
            sides=16,
        )
        s.ball("Smile tip", (0.004, -0.438, -0.137), (0.032, 0.011, 0.017), shell, head, sides=13)
        beret = s.group("Beret", (0, 0.0, 0.348), head, (-0.062, -0.159, -0.04))
        s.ball("Brim", (0, 0.017, -0.116), (0.467, 0.434, 0.09), gold, beret, shape=0.735, sides=28)
        s.ball(
            "Apricot wool",
            (0, 0, -0.007),
            (0.501, 0.466, 0.193),
            "#FFBA22",
            beret,
            shape=0.811,
            taper=0.084,
        )
        s.roller("Nib", (-0.038, 0, 0.115), (0.005, 0.011, 0.251), 0.047, gold, beret, sides=16)
        flour(
            s, (0.264, -0.371, 0.011), 0.13, cream, beret, rot=(-0.161, 0.182, 0.48), eye=rasp, petals=True
        )

    @s.cue
    def look(i):
        vis = smooth(171, 183, i)
        head.rotation_euler = (
            -0.155 - vis * 0.069 - 0.214 * smooth(217, 237, i) + 0.032 * cos(i * 0.437 + j),
            -0.095 * cos(i * 0.179 + j * 1.69) + 0.075 * (1 - j),
            -0.326 + 0.06 * j + 0.113 * sin(i * 0.159 + j) + 0.481 * smooth(206, 239, i),
        )
        t = 1.0 - 0.989 * max(
            [pulse(i, f + 1.367 * j, 1.18, 1.428) for f in (181.67, 207.07, 229.861, 247.213)]
        )
        for eye in eyes:
            eye.scale = (1, 1, max(0.061, t))

    return head


def balloons(s, palm):
    cord = s.track(s.group("A handful of sky", (0.0, -0.008, 0.0), palm), "rotation_euler")
    inflatable = []
    for j, (x, y, z, r, c) in enumerate(
        [
            (0.408, 0.061, 1.589, 0.354, lemon),
            (-0.027, 0.161, 1.92, 0.403, "#23ACCE"),
            (-0.228, -0.136, 1.476, 0.364, rasp),
        ]
    ):
        end = z - r * 1.17
        b = s.track(s.group("Air", (0.0, 0.0, 0.0), cord))
        b.location = (x, y, end)
        pts = []
        for k in range(21):
            t = k / 20
            pts.append(
                (x * t - 0.035 * sin(t * pi + j * 0.57) * sin(pi * t), y * t - 0.037 * sin(pi * t), end * t)
            )
        o = s.cord("String", pts, 0.011, ivory, cord)
        from knead import flow

        flow(s, o, 171.41 + j * 1.42, 181.33 + j * 1.42)
        s.ball(
            "Balloon",
            (0, 0, z - end),
            (r, r * 0.969, r * 1.179),
            c,
            b,
            (0, x * 0.267, 0),
            shape=1.04,
            taper=-0.153,
            kind="enamel",
            wobble=0.02,
            sides=29,
        )
        s.ball("Knot", (0, 0.0, 0), (0.042, 0.042, 0.054), c, b, taper=-0.293, sides=12)
        s.ball(
            "Pin light",
            (-r * 0.408, -r * 0.873, 1.752 * r),
            (0.055, 0.026, 0.096),
            vanilla,
            b,
            (-0.426, 0.223, -0.368),
            sides=14,
        )
        if j != 1:
            seal(
                s,
                "Star",
                (r * 0.087, -r * 0.977, r * 1.16),
                r * 0.407,
                vanilla if j == 2 else "#FF8B3C",
                b,
                angle=-0.266 + j * 0.213,
                depth=0.041,
                soft=1,
            )
        inflatable.append((b, x, y, end, 176.32 + j * 1.42))

    @s.cue
    def wind(i):
        cord.rotation_euler = (
            0.034 * sin(i * 0.219),
            0.097 + 0.073 * sin(i * 0.171),
            0.105 * sin(i * 0.156),
        )
        for b, x, y, end, f in inflatable:
            e = smooth(f - 4.91, f + 5.01, i)
            v = max(0.00001, smooth(f - 4.594, f + 5.36, i) + 0.096 * pulse(i, f + 6.106, 2.24, 2.26))
            b.location = (x * e, y * e, end * e)
            b.scale = (v, v, v)
            b.rotation_euler.y = 0.081 * sin(i * 0.178 + f)


def child(s, loc, j, start):
    g = s.group(
        "A balloon maker" if j else "A wave to the driver", loc, rot=(0, 0, -0.162 if j else -0.026)
    )
    g.scale = (0.928, 0.928, 0.947) if j else (0.973, 0.973, 0.989)
    for d in (-1, 1):
        sneaker = s.group(
            "Seven league shoes", (0.119 * d, -0.064 if d == 1 else -0.169, 0), g, (0, 0, 0.21 * d)
        )
        s.ball("Sole", (0, 0, 0.048), (0.115, 0.171, 0.052), vanilla, sneaker, shape=0.65, sides=18)
        s.ball(
            "Sandal",
            (0, 0, 0.104),
            (0.113, 0.158, 0.097),
            sea if j else red,
            sneaker,
            shape=0.777,
            sides=20,
        )
        s.ball("Laces", (0, -0.038, 0.181), (0.076, 0.031, 0.025), vanilla, sneaker, sides=12)
        s.roller("Leg", (0, 0.051, 0.144), (0, 0.059, 0.411), 0.078, skins[j], sneaker, sides=17)
        s.tablet("Socks", (0, 0.051, 0.123), 0.085, 0.145, cream, sneaker, edge=0.038, sides=16)
        if j:
            s.tablet("Shorts", (0, 0.06, 0.312), 0.121, 0.247, sapphire, sneaker, edge=0.054, sides=18)
    body = s.track(s.group("Body", (0, 0, 0.369), g), "rotation_euler")
    dress = "#1A9EAB" if j else "#F3404C"
    s.lathe(
        "Jacket",
        (0.0, 0, 0.0),
        [
            (0.196, 0.018),
            (0.214, 0.057),
            (0.219, 0.118),
            (0.207, 0.434),
            (0.174, 0.499),
            (0.118, 0.532),
            (0.12, 0.596),
        ],
        dress,
        body,
        sides=24,
        ell=0.873,
    )
    if not j:
        s.lathe(
            "Smock",
            (0, 0, 0),
            [
                (0.259, -0.052),
                (0.297, -0.037),
                (0.309, -0.011),
                (0.273, 0.069),
                (0.198, 0.232),
                (0.179, 0.27),
            ],
            rasp,
            body,
            ell=0.896,
            sides=36,
        )
        for k in range(6):
            a = (k - 2.5) * 0.482
            s.ball("Polka dot", (0.281 * sin(a), -0.248 * cos(a), 0.046), 0.024, cream, body, sides=11)
        for d in (-1, 1):
            s.ball(
                "Collar",
                (0.078 * d, -0.173, 0.459),
                (0.105, 0.056, 0.082),
                cream,
                body,
                (0.0, 0.436 * d, 0),
                sides=18,
            )
        for k in range(2):
            s.ball("Button", (0, -0.177, 0.359 - 0.083 * k), 0.028, lemon, body, sides=12)
    else:
        for k in range(3):
            s.loop("Stripes", (0, 0, 0.119 + k * 0.132), (0.209, 0.18), 0.033, ivory, body, n=28)
        s.cord(
            "Camera strap",
            [
                (-0.148, -0.061, 0.496),
                (-0.134, -0.186, 0.349),
                (0, -0.24, 0.274),
                (0.134, -0.186, 0.349),
                (0.148, -0.061, 0.496),
            ],
            0.018,
            bark,
            body,
        )
        s.block(
            "Pocket camera",
            (0, -0.242, 0.226),
            (0.178, 0.086, 0.117),
            night,
            body,
            (0, 0.137, 0),
            bevel=0.062,
        )
        s.tablet(
            "Lens",
            (0, -0.296, 0.226),
            0.087,
            0.088,
            sky,
            body,
            edge=0.024,
            rot=(pi / 2, 0, 0),
            kind="enamel",
            sides=18,
        )
        s.loop("Copper lens", (0, -0.366, 0.226), 0.085, 0.018, cream, body, axis="y", n=24)
        s.ball("Shutter", (-0.099, -0.24, 0.352), 0.033, gold, body, sides=12)
    for d in (-1, 1):
        wave = d == -1 and j == 0
        holding = d == 1 and j == 1
        a = s.group("Sleeve", (0.171 * d, 0, 0.414), body)
        if wave:
            s.track(a, "rotation_euler")
        end = (
            (d * 0.268, -0.084, 0.165)
            if wave
            else ((d * 0.282, -0.139, 0.111) if holding else (0.128 * d, -0.089, -0.263))
        )
        middle = (d * 0.141, -0.082, 0.025 if wave else -0.079 if holding else -0.141)
        s.sweep("Bent arm", [(0, 0, 0), middle, end], [0.079, 0.076, 0.063], skins[j], a, sides=14, steps=6)
        s.roller("Puff sleeve", (-d * 0.018, 0, 0), middle, 0.104, dress, a, sides=16)
        palm = s.group("Hand", end, a)
        s.ball("Round hand", (0, 0, 0), (0.095, 0.088, 0.097), skins[j], palm, sides=15)
        s.ball(
            "Thumb",
            (-d * 0.061, -0.038, 0.054 if holding or wave else -0.027),
            0.049,
            skins[j],
            palm,
            sides=11,
        )
        if wave:

            @s.cue
            def hello(i, arm=a):
                arm.rotation_euler.y = (
                    0.079
                    + 0.376 * sin(i * 0.669) * smooth(177, 187, i) * (1 - smooth(212, 220, i))
                    + 0.16 * cos(i * 0.276)
                )

        if holding:
            balloons(s, palm)
    head = portrait(s, body, j)
    head.scale = (0.985,) * 3

    # Heads are seated before either figurine is raised.
    @s.cue
    def breathe(i):
        body.rotation_euler = (
            0.021 * sin(i * 0.39),
            -0.024 + 0.041 * sin(i * 0.28 + j),
            -0.066 + 0.059 * sin(i * 0.19 + j),
        )

    grow(
        s,
        g,
        start,
        start + 9.92,
        press=0.139,
        lean=0.193 * sin(j + 0.197),
        twist=(-1) ** j * 0.759,
        foot=0.15,
    )


def guests(s):
    child(s, (1.869, -3.64, 0.022), 0, 158.12)
    child(s, (2.876, -3.331, 0.022), 1, 160.13)
