"""A night backing with hanging ornaments and a grounded snowy foreground."""

from math import cos, pi, sin

import bpy
from mathutils import Vector
from sundries import cream, flax, stitch_star
from wool import rand, rgb

FROST = "#E0EDF4"


def fir(s, x, y, k, seed, light=True):
    root = s.group("Blue spruce", (x, y, 0))
    root.scale = (k, k, k)
    gen = rand("fir" + str(seed))
    a = gen.uniform(-0.068, 0.068)
    root.rotation_euler.y = a
    s.lathe("Little trunk", (0, 0, 0.005), [(0.142, 0), (0.127, 0.63)], "#59424A", root, fuzz="pressed")
    for i in range(3):
        z = 0.342 + 0.581 * i
        r = 0.746 - 0.119 * i
        c = ["#113C48", "#184C56", "#24616A"][i]
        s.lathe(
            "Pine felt",
            (0, 0, z),
            [
                (0.66 * r, 0),
                (0.94 * r, 0.044),
                (r, 0.136),
                (0.935 * r, 0.217),
                (0.497 * r, 0.739),
                (0.086, 1.101),
            ],
            c,
            root,
            wobble=0.077,
            fuzz="pressed",
            density=0.411,
            length=0.82,
            sides=28,
        )
        s.lathe(
            "Icing",
            (0, 0, z + 0.195),
            [
                (r * 0.721, 0.058),
                (r * 0.927, 0.103),
                (r * 0.986, 0.167),
                (0.944 * r, 0.235),
                (0.469 * r, 0.734),
                (0.164, 1.015),
                (0.095, 1.109),
                (0.047, 1.144),
            ],
            FROST,
            root,
            wobble=0.126,
            fuzz="wool",
            density=0.43,
            length=0.973,
            sides=27,
        )
        if light:
            for j in range(5 - i):
                theta = -pi + 0.321 + (pi - 0.642) * (j / (4 - i)) + 0.127 * (i % 2)
                s.puff(
                    "Lemon bulb",
                    (
                        cos(theta) * r * 1.016,
                        sin(theta) * r * 1.016,
                        z + 0.176 + gen.uniform(-0.026, 0.037),
                    ),
                    gen.uniform(0.024, 0.049),
                    "#FFB34F" if (i + j) % 3 else "#FA754B",
                    root,
                    fuzz=None,
                    kind="glow",
                    sides=13,
                )
    return root


def moon(s, pos, R=0.501):
    g = s.group("Embroidered crescent", pos, rot=(0.048, -0.297, 0.059))
    pos0 = Vector(pos)
    s.cord(
        "Suspend",
        [(pos0.x - 0.129, pos0.y, pos0.z + R * 0.589), (pos0.x - 0.129, pos0.y, 7)],
        0.009,
        "#C08848",
        kind="brass",
    )

    def polar(u):
        a = 1.041 + 4.185 * u
        return (R * 0.79 * cos(a), 0.0, R * 0.79 * sin(a))

    shape = [polar(j / 18.0) for j in range(19)]
    thick = [R * (0.013 + 0.353 * (sin(pi * i / 18.0) ** 0.827)) for i in range(19)]
    s.sweep(
        "Marigold crescent",
        shape,
        thick,
        "#FFC452",
        g,
        sides=24,
        steps=3,
        flatten=0.714,
        fuzz="wool",
        length=0.649,
    )
    coords = [(x, -thick[i] * 0.718, z) for i, (x, y, z) in enumerate(shape)]
    s.stitch("Moon | chain", coords[1:-1], cream, g, step=0.093, r=0.012)
    stitch_star(s, g, (R * 0.242, -0.082, 0.018), R * 0.269, flax, None)
    mat = s.mat("#FFC452")
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Emission Color"].default_value = rgb("#FFAA20")
    shader.inputs["Emission Strength"].default_value = 0.607
    return g


def night(s):
    w = s.scene.world
    if not w:
        w = bpy.data.worlds.new("Winter")
        s.scene.world = w
    w.use_nodes = True
    sky = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND")
    sky.inputs[0].default_value = rgb("#748FE1")
    sky.inputs[1].default_value = 0.118
    ink = s.mat("#102456", "back")
    g = ink.node_tree
    bs = next(x for x in g.nodes if x.type == "BSDF_PRINCIPLED")
    tex = g.nodes.new("ShaderNodeTexCoord")
    sp = g.nodes.new("ShaderNodeSeparateXYZ")
    ramp = g.nodes.new("ShaderNodeValToRGB")
    tex.location = (-730, 117)
    sp.location = (-480, 137)
    ramp.location = (-151, 136)
    g.links.new(tex.outputs["Generated"], sp.inputs[0])
    g.links.new(sp.outputs["Z"], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = rgb("#376691")
    ramp.color_ramp.elements[0].position = 0.256
    ramp.color_ramp.elements[1].color = rgb("#071332")
    ramp.color_ramp.elements[1].position = 0.781
    ramp.color_ramp.elements.new(0.524).color = rgb("#153265")
    g.links.new(ramp.outputs[0], bs.inputs["Base Color"])
    g.links.new(ramp.outputs[0], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 0.70
    s.block("Prussian sky", (0, 8.2, 3.0), (15, 0.34, 6.0), ink, bevel=0, fuzz=None)
    for j, (x, y, r) in enumerate(
        [
            (-3.891, 4.613, 1.29),
            (1.931, 4.755, 1.04),
            (-0.008, 6.07, 0.81),
            (-2.953, 2.877, 1.539),
            (2.489, 2.901, 1.365),
            (-2.511, 1.284, 1.24),
            (2.224, 1.197, 0.833),
            (-1.934, 3.14, 1.048),
            (1.221, 3.423, 0.579),
        ]
    ):
        fir(s, x, y, r, j, light=(j % 3) != 2)
    for i, (x, y, z, k) in enumerate(
        [(-2.612, 4.313, 4.609, 0.268), (-0.748, 3.573, 4.429, 0.206), (-0.198, 3.75, 4.024, 0.161)]
    ):
        stitch_star(s, None, (x, y, z), k, "#FFB636", cream, (0.052, 0.24 - 0.17 * i, 0.031))
        s.cord("Gold thread", [(x + 0.01, y, z + 0.046), (x + 0.01, y, 7)], 0.007, "#E29E3B", kind="brass")
    moon(s, (1.336, 2.795, 4.585), 0.548)
    for x, y, z, rr in [
        (-1.82, 1.261, -0.151, 2.41),
        (1.211, 1.498, -0.066, 1.269),
        (-0.43, 2.326, 0.009, 1.667),
    ]:
        s.puff(
            "Bank", (x, y, z), (rr, rr * 0.688, 0.241 * rr), FROST, wobble=0.11, fuzz="wool", density=0.219
        )
    gen = rand("Snowfall")
    for i in range(92):
        x = gen.uniform(-4.611, 3.055)
        y = gen.uniform(1.102, 6.432)
        z = gen.uniform(0.41, 6.11)
        r = gen.uniform(0.011, 0.046)
        ink = gen.choice(["#8CABE0", "#ACC2EA", "#FFFFFF"])
        if z > 3.77 and x > 0.32:
            continue
        if z > 3.74 and abs(x + 0.53) < 0.52:
            continue
        s.puff("Snow crystal", (x, y, z), r, ink, fuzz=None, sides=10, kind="back" if i % 3 else "glow")
    for c in ["#FFB34F", "#FA754B"]:
        mm = s.mat(c, "glow")
        next(n for n in mm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[
            "Emission Strength"
        ].default_value = 9.3


def holly(s, loc, sc, turn):
    g = s.group("Holly sprig", loc, rot=(-0.226, 0, turn))
    g.scale = (sc, sc, sc)
    for i in range(3):
        a = -0.79 + i * 0.812
        s.puff(
            "Bay leaf",
            (0.292 * sin(a), 0.031, 0.277 * cos(a)),
            (0.126, 0.063, 0.298),
            ["#365F4B", "#338064", "#265461"][i],
            g,
            (0.361, a, 0),
            taper=0.243,
            fuzz="pressed",
            length=0.64,
        )
        s.cord(
            "Vein",
            [
                (0, -0.016, 0.015),
                (0.282 * sin(a), -0.023, 0.29 * cos(a)),
                (0.411 * sin(a), 0.014, 0.42 * cos(a)),
            ],
            0.014,
            "#95AA61",
            g,
            precision=3,
        )
    for j, (x, y, z) in enumerate(
        [(-0.116, -0.038, 0.176), (0.112, -0.046, 0.169), (0.006, -0.143, 0.321)]
    ):
        s.puff("Rose hip", (x, y, z), 0.119, "#D72D25", g, fuzz="wool", length=0.598)
        s.puff("Tip", (x - 0.014, y - 0.104, z + 0.02), 0.023, "#65152C", g, fuzz=None, sides=11)
    return g


def foreground(s):
    for z, x, y, w, h in [
        (-0.088, -1.788, -2.441, 1.198, 0.336),
        (-0.061, 1.978, -2.375, 1.006, 0.294),
        (0.012, -2.404, -0.185, 0.837, 0.31),
        (-0.039, 0.256, -2.913, 0.974, 0.222),
    ]:
        s.puff(
            "Snow | foreground",
            (x, y, z),
            (w, 0.56 * w, h),
            FROST,
            wobble=0.091,
            fuzz="soft",
            density=0.76,
            length=0.572,
        )
    holly(s, (-1.289, -2.419, 0.139), 0.728, -0.174)
    holly(s, (1.947, -2.311, 0.161), 0.682, -0.686)
    for j, (x, y, z) in enumerate(
        [(-1.404, -2.314, 0.227), (-0.908, -2.399, 0.082), (1.619, -2.155, 0.084), (0.203, -2.191, 0.069)]
    ):
        s.puff("Snowball", (x, y, z), 0.066 * (1.46 if j % 2 else 1.21), FROST, fuzz="wool", length=0.69)
