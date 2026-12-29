"""Lamplight | a second brief. Macro night portrait under a hanging moon."""

from math import cos, sin

import bpy
import numpy as np
from pines import foreground, night
from sundries import cream, flax, stitch_star
from wool import T, rgb

SEED = 192
ASPECT = 4 / 5
GINGER = "#D7541E"
RUSSET = "#AC3618"
CIDER = "#FF832D"
TAWNY = "#FFAC4B"
WHITE = "#FFE8BF"
DARK = "#452232"
PLUM = "#5C2F35"
COLLAR = "#177D80"
TURQ = "#28A19E"
SHADOW = "#103B46"
SNOW = "#D5E8F3"


def ears(s, head, d):
    g = s.group("Tufted ear", (0.788 * d, -0.008, 0.423), head, (-0.01, 0.119 * d, 0.186 * d))
    shape = [
        (-0.527, -0.271),
        (-0.384, 0.295),
        (-0.046, 0.829),
        (0.116, 1.023),
        (0.218, 0.851),
        (0.441, 0.351),
        (0.465, -0.312),
    ]

    def lid(k):
        return [(x * d * k, z * k) for x, z in shape]

    s.patch(
        "Fox | ear edge",
        (0, 0, 0),
        lid(1.086),
        0.424,
        PLUM,
        g,
        soften=2,
        dome=0.194,
        fuzz="soft",
        length=0.63,
    )
    s.patch(
        "Fox | ear",
        (0, -0.094, -0.072),
        lid(1.061),
        0.392,
        GINGER,
        g,
        soften=2,
        dome=0.208,
        fuzz="soft",
        length=0.69,
    )
    s.patch(
        "Fox | ear lining",
        (0, -0.244, -0.016),
        lid(0.816),
        0.292,
        RUSSET,
        g,
        soften=2,
        dome=0.27,
        fuzz="wool",
        length=0.68,
    )
    s.patch(
        "Fox | ear tuft",
        (0, -0.305, 0.006),
        lid(0.728),
        0.254,
        "#FFB99D",
        g,
        soften=2,
        dome=0.3,
        fuzz="wool",
        length=0.47,
    )
    for j in range(3):
        s.puff(
            "Down",
            ((0.149 * j - 0.131) * d, -0.47, 0.055 + 0.021 * sin(j)),
            (0.128, 0.068, 0.249 - 0.038 * j),
            WHITE,
            g,
            (0.142, 0.396 * (j - 1) * d, 0.012),
            taper=0.37,
            fuzz="soft",
            length=0.669,
        )


def scarf(s, body):
    neck = s.group("Winter scarf", (0, 0, 1.638), body, (0.064, 0.092, -0.06))
    s.puff(
        "Shadow wrap",
        (0, 0, -0.115),
        (0.85, 0.736, 0.168),
        SHADOW,
        neck,
        shape=0.802,
        fuzz="wool",
        length=0.719,
    )
    s.puff(
        "Twisted cowl",
        (0, -0.008, -0.019),
        (0.913, 0.796, 0.219),
        COLLAR,
        neck,
        shape=0.782,
        fuzz="soft",
        length=0.792,
    )
    stitches = []
    for j in range(47):
        a = T * j / 47

        def st(u, z, d):
            return (0.913 * d * cos(a + u), -0.008 + 0.796 * d * sin(a + u), z)

        for k in (-1, 1):
            stitches.append(
                [
                    st(0.062 * k, 0.131, 0.941),
                    st(0.047 * k, 0.065, 1),
                    st(0.017 * k, -0.054, 1.018),
                    st(0.012 * k, -0.145, 0.926),
                ]
            )
    s.cords("Herringbone", stitches, 0.021, "#25918A", neck, precision=3)
    scarf = s.group("Fringe", (-0.473, -0.51, -0.038), neck, (0.157, 0.267, -0.331))
    s.block(
        "Knitted end",
        (-0.084, -0.041, -0.519),
        (0.241, 0.096, 0.646),
        COLLAR,
        scarf,
        bevel=0.063,
        fuzz="wool",
        length=0.729,
    )
    for j in range(6):
        s.cord(
            "Rib",
            [(-0.268 + 0.073 * j, -0.133, -0.039), (-0.271 + 0.073 * j, -0.139, -1.105)],
            0.011,
            "#208D8D",
            scarf,
        )
    for k in [-0.869, -0.983]:
        s.block(
            "Band",
            (-0.084, -0.043, k),
            (0.242, 0.102, 0.026),
            flax,
            scarf,
            bevel=0.025,
            fuzz="pressed",
            length=0.547,
        )
    s.cords(
        "Fringe",
        [
            [
                (-0.273 + 0.058 * j, -0.036, -1.12),
                (-0.28 + 0.058 * j, -0.035, -1.238),
                (-0.279 + 0.056 * j, -0.058, -1.319 + sin(j) * 0.028),
            ]
            for j in range(8)
        ],
        0.023,
        TURQ,
        scarf,
        precision=3,
    )
    s.puff("Knot", (-0.453, -0.731, -0.039), (0.251, 0.163, 0.221), "#106968", neck, fuzz="wool")
    stitch_star(
        s, neck, (-0.464, -0.912, -0.043), 0.177, "#FFC436", cream, (0, -0.089, -0.26), density=0.48
    )


def fox(s):
    body = s.group("Juniper", (-0.29, 0.14, 0.014), rot=(0, 0, 0.186))
    s.puff(
        "Soft coat",
        (0, 0, 1.035),
        (0.884, 0.742, 1.111),
        GINGER,
        body,
        shape=0.966,
        taper=0.166,
        fuzz="soft",
        length=0.85,
        density=1.38,
    )
    s.puff(
        "Warm belly",
        (0, -0.496, 0.98),
        (0.631, 0.324, 0.704),
        WHITE,
        body,
        fuzz="soft",
        length=0.872,
        density=1.29,
    )
    for d in (-1, 1):
        s.puff(
            "Back paw",
            (0.581 * d, -0.396, 0.241),
            (0.362, 0.451, 0.23),
            PLUM,
            body,
            (0.11, 0.16 * d, 0.154 * d),
            fuzz="soft",
            length=0.862,
        )
        a = s.group("Foreleg", (0.592 * d, -0.426, 1.303), body, (-0.382, 0.15 * d, -0.142 * d))
        s.puff(
            "Sleeve",
            (0, 0, -0.283),
            (0.226, 0.247, 0.442),
            GINGER,
            a,
            taper=-0.05,
            fuzz="soft",
            length=0.817,
        )
        s.puff(
            "Mittens",
            (0, -0.046, -0.681),
            (0.215, 0.239, 0.27),
            DARK,
            a,
            shape=0.848,
            fuzz="soft",
            length=0.79,
        )
    # A swept tapered brush and its overlapping, pale tip.
    g = s.group("Brush", (-0.05, 0, 0), body)
    path = [
        (-0.43, 0.436, 0.474),
        (-1.143, 0.447, 0.554),
        (-1.437, -0.021, 0.612),
        (-1.496, -0.593, 0.558),
        (-1.279, -1.08, 0.493),
        (-0.883, -1.33, 0.406),
        (-0.395, -1.45, 0.391),
        (-0.048, -1.423, 0.372),
        (0.119, -1.376, 0.334),
    ]
    s.sweep(
        "Brush | red",
        path,
        [0.193, 0.315, 0.38, 0.401, 0.418, 0.446, 0.385, 0.264, 0.076],
        GINGER,
        g,
        steps=7,
        sides=41,
        flatten=0.942,
        fuzz="down",
        length=0.81,
        density=1.03,
        wobble=0.054,
    )
    s.sweep(
        "Brush | vanilla",
        [
            (-0.59, -1.379, 0.392),
            (-0.372, -1.46, 0.397),
            (-0.078, -1.48, 0.408),
            (0.245, -1.435, 0.444),
            (0.522, -1.356, 0.501),
            (0.647, -1.298, 0.607),
        ],
        [0.206, 0.396, 0.366, 0.286, 0.122, 0.012],
        WHITE,
        g,
        sides=46,
        steps=8,
        fuzz="down",
        length=0.707,
        density=1.354,
        flatten=0.95,
    )
    for x, y, z in [(-0.468, -1.769, 0.472), (-0.491, -1.558, 0.708), (-0.426, -1.775, 0.284)]:
        s.puff(
            "Vanilla tuft",
            (x, y, z),
            (0.172, 0.071, 0.093),
            WHITE,
            g,
            rot=(0, -0.14, -0.098),
            taper=0.34,
            fuzz="soft",
            density=1.22,
            length=0.68,
        )
    scarf(s, body)
    head = s.group("Head", (0, -0.006, 2.49), body, (0.036, 0.112, 0.159))
    for d in (-1, 1):
        ears(s, head, d)
    s.lathe(
        "Ginger head",
        (0, 0, 0),
        [
            (0.072, -0.824),
            (0.361, -0.789),
            (0.68, -0.703),
            (0.981, -0.564),
            (1.137, -0.417),
            (1.201, -0.246),
            (1.223, -0.088),
            (1.177, 0.149),
            (1.083, 0.365),
            (0.912, 0.591),
            (0.741, 0.725),
            (0.498, 0.829),
            (0.262, 0.883),
            (0.02, 0.896),
        ],
        CIDER,
        head,
        ell=0.771,
        wobble=0.011,
        sides=73,
        fuzz="soft",
        length=0.744,
        density=1.508,
        selector=lambda p, n: np.where(
            (p[:, 1] < -0.661) & (abs(p[:, 0]) < 0.878) & (p[:, 2] < 0.29) & (p[:, 2] > -0.436), 0.183, 1.0
        ),
    )
    s.puff(
        "Soft chin",
        (0, -0.642, -0.544),
        (0.44, 0.254, 0.226),
        WHITE,
        head,
        fuzz="soft",
        density=0.86,
        length=0.56,
    )
    for d in (-1, 1):
        # The pointed cheek fur is tucked into the wider jowl.
        s.puff(
            "Whisker tuft",
            (d * 0.957, -0.386, -0.289),
            (0.397, 0.287, 0.187),
            WHITE,
            head,
            (0.027, -0.292 * d, 0.239 * d),
            fuzz="soft",
            length=0.68,
            taper=0.211,
        )
        s.puff(
            "Jowl",
            (d * 0.581, -0.616, -0.374),
            (0.631, 0.349, 0.353),
            WHITE,
            head,
            (0.028, -0.19 * d, 0.37 * d),
            fuzz="soft",
            length=0.622,
            density=1.36,
        )
        s.puff(
            "Button eye",
            (d * 0.457, -0.859, 0.033),
            (0.104, 0.069, 0.129),
            "#26131C",
            head,
            (0, 0, d * 0.382),
            fuzz=None,
            wobble=0,
            kind="eye",
        )
        s.puff(
            "Catchlight",
            (d * 0.454 + 0.014, -0.927, 0.061),
            0.0167,
            "#FFCE7A",
            head,
            sides=15,
            wobble=0,
            kind="glow",
            fuzz=None,
        )
        s.puff(
            "Brow tuft",
            (d * 0.499, -0.785, 0.306),
            (0.139, 0.05, 0.058),
            TAWNY,
            head,
            (0, 0.124 * d, 0.315 * d),
            fuzz="wool",
            length=0.641,
        )
        s.puff(
            "Cheek",
            (d * 0.751, -0.892, -0.22),
            (0.15, 0.044, 0.094),
            "#F28263",
            head,
            (0, -0.034 * d, 0.524 * d),
            fuzz="pressed",
            length=0.581,
        )
        for j in range(3):
            s.puff(
                "Freckle",
                (d * (0.729 + 0.063 * (j - 1)), -0.937 + 0.023 * (j - 1), -0.215 - 0.044 * (j % 2)),
                0.015,
                "#9F482F",
                head,
                fuzz=None,
                sides=11,
            )
        s.puff(
            "Muzzle",
            (d * 0.139, -0.889, -0.318),
            (0.274, 0.171, 0.191),
            WHITE,
            head,
            fuzz="wool",
            length=0.487,
        )
        s.cord(
            "Smile",
            [
                (0, -1.058, -0.319),
                (0.061 * d, -1.064, -0.366),
                (0.121 * d, -1.053, -0.368),
                (0.168 * d, -1.048, -0.312),
            ],
            0.015,
            PLUM,
            head,
            precision=5,
        )
    s.cord("Smile", [(0, -1.064, -0.194), (0, -1.067, -0.326)], 0.015, PLUM, head)
    s.patch(
        "Truffle",
        (0, -1.087, -0.173),
        [(-0.181, 0.079), (0.188, 0.079), (0.074, -0.087), (0, -0.12), (-0.075, -0.085)],
        0.113,
        "#3B1E21",
        head,
        fuzz="pressed",
        kind="plain",
        length=0.386,
        soften=2,
        dome=0.55,
    )
    for j in range(3):
        s.puff(
            "Crown tuft",
            (-0.194 + 0.115 * j, -0.207, 0.792 + 0.038 * sin(j * 0.9)),
            (0.084, 0.124, 0.227),
            CIDER,
            head,
            (0.342, 0.907 - 0.113 * j, 0.078),
            taper=0.418,
            fuzz="soft",
            length=0.692,
        )
    return body


def lantern(s, loc=(1.284, -1.462, 0.012)):
    g = s.group("Storm lamp", loc, rot=(0, 0, -0.086))
    trim = "#264C51"
    brass = "#C98432"

    def turn(name, p, c, **kw):
        return s.lathe(name, (0, 0, 0), p, c, g, wobble=0.006, **kw)

    turn(
        "Foot",
        [(0.322, 0.023), (0.414, 0.044), (0.421, 0.087), (0.399, 0.156), (0.291, 0.207), (0.289, 0.297)],
        trim,
        fuzz="pressed",
        length=0.623,
    )
    turn(
        "Brass foot",
        [(0.403, 0.107), (0.417, 0.119), (0.411, 0.153), (0.37, 0.169)],
        brass,
        fuzz=None,
        kind="brass",
    )
    turn(
        "Base",
        [(0.288, 0.241), (0.358, 0.258), (0.363, 0.319), (0.299, 0.35)],
        brass,
        fuzz="pressed",
        length=0.6,
    )
    glass = s.mat("#FFB331", "glow")
    bs = next(n for n in glass.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nodes = glass.node_tree.nodes
    link = glass.node_tree.links.new
    tex = nodes.new("ShaderNodeTexCoord")
    tex.location = (-911, -114)
    distance = nodes.new("ShaderNodeVectorMath")
    distance.operation = "DISTANCE"
    distance.location = (-692, -87)
    distance.inputs[1].default_value = (0.5, 0.5, 0.443)
    link(tex.outputs["Generated"], distance.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-344, -18)
    cr = ramp.color_ramp
    cr.elements[0].color = rgb("#FFF884")
    cr.elements[0].position = 0.337
    cr.elements[1].color = rgb("#AE2304")
    cr.elements[1].position = 0.743
    cr.elements.new(0.527).color = rgb("#FFAC26")
    link(distance.outputs["Value"], ramp.inputs[0])
    link(ramp.outputs[0], bs.inputs["Emission Color"])
    link(ramp.outputs[0], bs.inputs["Base Color"])
    bs.inputs["Emission Strength"].default_value = 5.941
    globe = turn(
        "Amber glass",
        [(0.205, 0.297), (0.27, 0.333), (0.315, 0.412), (0.322, 0.503), (0.292, 0.734), (0.243, 1.021)],
        glass,
        fuzz=None,
    )
    globe.visible_shadow = False
    for d in (-1, 1):
        s.cord(
            "Lantern cage",
            [
                (d * 0.26, 0, 0.165),
                (d * 0.409, 0, 0.227),
                (d * 0.441, 0, 0.504),
                (d * 0.419, 0, 1.043),
                (d * 0.249, 0, 1.102),
            ],
            0.047,
            trim,
            g,
            precision=6,
        )
        s.puff("Rivet", (d * 0.408, -0.038, 0.941), 0.068, brass, g, kind="brass", fuzz=None)
        s.cord(
            "Diagonal brass",
            [
                (d * 0.202, -0.211, 0.33),
                (d * 0.183, -0.315, 0.435),
                (0, -0.381, 0.627),
                (-d * 0.153, -0.313, 0.821),
                (-d * 0.217, -0.213, 0.977),
            ],
            0.014,
            brass,
            g,
            precision=6,
            kind="brass",
        )
    turn(
        "Cap",
        [(0.282, 0.962), (0.383, 0.999), (0.356, 1.071), (0.197, 1.147), (0.161, 1.25)],
        trim,
        fuzz="pressed",
        length=0.58,
    )
    turn(
        "Lip",
        [(0.349, 1.015), (0.39, 1.023), (0.384, 1.058), (0.323, 1.072)],
        brass,
        fuzz=None,
        kind="brass",
    )
    turn(
        "Burner",
        [(0.099, 1.208), (0.182, 1.248), (0.196, 1.303), (0.106, 1.356), (0.037, 1.366)],
        brass,
        fuzz=None,
        kind="brass",
    )
    s.cord(
        "Bail",
        [
            (-0.41, 0, 0.969),
            (-0.437, 0, 1.291),
            (-0.318, 0, 1.675),
            (0, 0, 1.806),
            (0.318, 0, 1.675),
            (0.437, 0, 1.291),
            (0.41, 0, 0.969),
        ],
        0.021,
        brass,
        g,
        precision=8,
        kind="brass",
    )
    stitch_star(s, g, (0, -0.328, 0.648), 0.135, "#E77E2F", None, (0, -0.061, 0), density=0.142)
    if s.shot == "no-spill":
        return g  # Photograph the emitting shade alone before shaping the pool of light.
    wash = bpy.data.lights.new("Pool on snow", "POINT")
    wash.energy = 74.8
    wash.shadow_soft_size = 0.464
    wash.color = rgb("#FF922F")[:3]
    s.obj("Warm spill", wash, (-0.333, -0.316, 0.743), g)
    lamp = bpy.data.lights.new("Lantern | warm pool", "POINT")
    lamp.energy = 76
    lamp.color = rgb("#FFAC52")[:3]
    lamp.shadow_soft_size = 0.31
    s.obj("Amber light", lamp, (0, 0, 0.668), g)
    near = bpy.data.lights.new("Lamplight in the eye", "POINT")
    near.energy = 41
    near.color = rgb("#FFAF4A")[:3]
    near.shadow_soft_size = 0.57
    s.obj("Upper glow", near, (-0.623, -0.567, 1.293), g)
    return g


def build(s):
    with s.layer("01 • Night"):
        s.block(
            "Snowdrift",
            (0, 0, -0.636),
            (9.0, 8.0, 0.694),
            SNOW,
            bevel=0.3,
            fuzz="wool",
            density=0.425,
            length=0.658,
        )
        night(s)
        foreground(s)
    with s.layer("02 • Juniper"):
        fox(s)
    with s.layer("03 • Oil lantern"):
        lantern(s)
    with s.layer("04 • Cold rim & bounce"):
        s.area("Halo", (-2.707, 1.62, 4.082), (0, 0, 1.9), 367, 2.704, "#9BC6FF")
        s.area("Window", (-3.72, -3.938, 6.41), (0, 0, 1.6), 341, 5.02, "#FFE7D6")
        s.area("Night rim", (1.722, 1.397, 5.866), (0, 0.18, 1.942), 589, 3.207, "#A2BDFF")
        s.area("Bounce", (4.25, -3.03, 2.76), (0, 0, 1.74), 72, 4.007, "#91ACFF")
        s.camera((1.872, -13.068, 3.86), (0, 0, 2.18), lens=99, focus=(-0.24, -0.776, 2.318), fstop=0.702)
        s.scene.view_settings.exposure = -0.277
