"""Close-up calibration tile. The same clay, impressed, incised, pinched and coiled."""

from math import sin, cos, pi
from clay import rgb, star2


def build(s):
    s.scene.view_settings.exposure = 0.15
    s.block("Worktop", (0, 0, -0.19), (14, 14, 0.18), "#F7DDD0", kind="stage")
    s.area("A soft window", (-4.93, -3.72, 6.1), (0, 0, 0), 840, 4.65, "#FFE7CB")
    s.area("Bounce", (4.43, -1.92, 4.1), (0, 0, 0), 369, 4.89, "#E0EDFF")
    s.area("Edge", (1.93, 3.184, 5.55), (0, 0, 0), 685, 3.65, "#FFEFDD")
    s.camera((0.146, -7.72, 4.543), (0, 0, 0.52), lens=58.1, fstop=0.61)
    s.ball(
        "Ball",
        (-1.62, 0.22, 0.61),
        (0.704, 0.756, 0.69),
        "#EF7783",
        wobble=0.049,
        shape=0.89,
        bend=0.12,
        sides=79,
    )
    s.tablet("A wafer", (-0.11, 0.26, -0.025), 0.825, 0.537, "#FFAE63", edge=0.167, wobble=0.035, sides=87)
    s.patch(
        "A cut star",
        (-0.11, 0.228, 0.524),
        star2(0.79, 0.54),
        0.156,
        "#FFE5A6",
        rot=(-pi / 2, 0, -0.22),
        soften=2,
    )
    s.lathe(
        "Pinched point",
        (1.521, 0.34, -0.027),
        [
            (0.43, 0),
            (0.576, 0.02),
            (0.639, 0.07),
            (0.66, 0.136),
            (0.641, 0.27),
            (0.6, 0.39),
            (0.512, 0.517),
            (0.428, 0.659),
            (0.382, 0.823),
            (0.335, 1.02),
            (0.28, 1.245),
            (0.18, 1.516),
            (0.13, 1.6),
            (0.087, 1.65),
            (0.026, 1.665),
        ],
        "#3964B5",
        lean=-0.184,
        wobble=0.037,
        sides=72,
    )
    pts = [
        (-0.29 + 0.12 * t * cos(t), -1 + 0.096 * t * sin(t), 0.092)
        for t in [0.56 + j * 0.088 for j in range(98)]
    ]
    pts = [(-0.342 + (x + 0.29) * 0.69, -1 + (y + 1) * 0.61, z) for x, y, z in pts]
    s.cord(
        "Coil",
        pts,
        0.144,
        "#48BDA6",
        roundness=5,
        tapers=[min(1, 0.38 + 0.159 * i, 0.25 + 0.215 * (len(pts) - i - 1)) for i in range(len(pts))],
    )
    for x, y, q, c in [
        (-1.63, -0.817, 0.177, "#E53C3D"),
        (-1.859, -1.185, 0.21, "#FCE1D1"),
        (1.664, -1.214, 0.114, "#FFBC21"),
        (1.136, -0.806, 0.265, "#6FAD29"),
    ]:
        s.ball(
            "Confetti", (x, y, q * 0.74), (q, q * 1.023, q * 0.873), c, shape=0.876, wobble=0.071, sides=48
        )
    s.scene.world = s.scene.world or __import__("bpy").data.worlds.new("Day")
    s.scene.world.color = rgb("#677484")[:3]
