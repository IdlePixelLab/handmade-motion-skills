"""Workbench objects from the original Felt Stop Motion workshop, scaled for the landscape."""

from math import cos, sin, pi
from wool import T, rgb, ring


def timber(s):
    m = s.mat("#C68448", "plain").copy()
    m.name = "Maple • long grain"
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new

    def node(kind, x, y):
        n = nodes.new("ShaderNode" + kind)
        n.location = (x, y)
        return n

    bs = next(o for o in nodes if o.type == "BSDF_PRINCIPLED")
    tex = node("TexCoord", -960, 88)
    axes = node("VectorMath", -704, 96)
    axes.operation = "MULTIPLY"
    axes.inputs[1].default_value = (0.11, 1.98, 0.53)
    link(tex.outputs["Object"], axes.inputs[0])
    noise = node("TexNoise", -435, 120)
    noise.inputs["Scale"].default_value = 4.58
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.49
    noise.inputs["Distortion"].default_value = 1.7
    link(axes.outputs[0], noise.inputs["Vector"])
    ramp = node("ValToRGB", -171, 130)
    ramp.color_ramp.elements[0].color = rgb("#A85C35")
    ramp.color_ramp.elements[0].position = 0.16
    ramp.color_ramp.elements[1].color = rgb("#F5C080")
    ramp.color_ramp.elements[1].position = 0.84
    link(noise.outputs[0], ramp.inputs["Fac"])
    link(ramp.outputs[0], bs.inputs["Base Color"])
    bump = node("Bump", 112, -130)
    bump.inputs["Strength"].default_value = 0.23
    bump.inputs["Distance"].default_value = 0.023
    link(noise.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], bs.inputs["Normal"])
    return m


def spool(s, material, name, loc, w, h, color, tilt=0):
    root = s.group(name, loc, rot=(0, 0, tilt))
    for i, z in enumerate([0.044, h - 0.054]):
        s.lathe(
            "Carved lip",
            (0, 0, z),
            [
                (w * 0.885, -0.053),
                (w * 0.974, -0.041),
                (w, -0.021),
                (w, 0.045),
                (w * 0.959, 0.071),
                (w * 0.791, 0.08),
            ],
            material,
            root,
            wobble=0.005,
            fuzz=None,
        )
        if i:
            s.puff(
                "Spindle bore",
                (0, 0, z + 0.077),
                (0.228 * w, 0.227 * w, 0.009),
                "#521F13",
                root,
                kind="plain",
                fuzz=None,
            )
    r = w * 0.835
    s.puff(
        "Cotton spool",
        (0, 0, h * 0.502),
        (r, r, h * 0.43),
        color,
        root,
        shape=0.164,
        wobble=0.009,
        fuzz="pressed",
        density=0.72,
        length=0.57,
    )
    count = max(12, round((h - 0.215) / 0.032))
    rings = []
    for j in range(count):
        z = 0.116 + (h - 0.233) * j / (count - 1)
        path = []
        for k in range(49):
            a = k * T / 48
            t = j * 0.2345
            radius = r * (
                0.937
                + 0.032 * sin(j * pi / (count - 1))
                + 0.005 * cos(a * 3 + t)
                + 0.011 * sin(6.435 * j + 1.2)
            )
            path.append((cos(a) * radius, sin(a) * radius, z + 0.018 * sin(a + j * 0.245)))
        rings.append(path)
    s.cords("Wound twist", rings, 0.022, color, root, cyclic=True, roundness=1)
    for j in range(3):
        path = []
        for k in range(60):
            a = k * T / 59
            path.append(
                (
                    cos(a) * r * 1.006,
                    sin(a) * r * 1.006,
                    h * (0.425 + j * 0.114) + h * 0.148 * cos(a + 2 * j + 0.4),
                )
            )
        s.cord("Last turn", path, 0.0165, color, root, cyclic=True, roundness=2)
    return root


def stylus(s, wood):
    pen = s.track(s.group("01 • Felting needle"), "location", "rotation_euler")
    s.lathe(
        "Barbed steel",
        (0, 0, 0),
        [(0.002, 0), (0.014, 0.097), (0.0168, 0.466), (0.022, 0.521), (0.024, 0.999)],
        "#ABB2AE",
        pen,
        sides=16,
        wobble=0,
        kind="brass",
        fuzz=None,
    )
    for z in [0.155, 0.235, 0.319]:
        s.lathe(
            "Tooth",
            (0, 0, z),
            [(0.016, 0), (0.021, 0.021), (0.016, 0.032)],
            "#D6D4CE",
            pen,
            sides=14,
            wobble=0,
            kind="brass",
            fuzz=None,
        )
    s.lathe(
        "Brass ferrule",
        (0, 0, 0),
        [
            (0.036, 0.782),
            (0.081, 0.801),
            (0.091, 0.82),
            (0.093, 0.973),
            (0.111, 0.996),
            (0.109, 1.048),
            (0.093, 1.075),
        ],
        "#DDA552",
        pen,
        wobble=0,
        kind="brass",
        fuzz=None,
    )
    s.lathe(
        "Pearwood",
        (0, 0, 0),
        [
            (0.099, 1.02),
            (0.139, 1.059),
            (0.173, 1.223),
            (0.179, 1.335),
            (0.142, 1.594),
            (0.159, 1.819),
            (0.189, 2.121),
            (0.171, 2.341),
            (0.119, 2.457),
            (0.025, 2.479),
        ],
        wood,
        pen,
        wobble=0.003,
        fuzz=None,
    )
    for z, r in [(1.264, 0.178), (1.349, 0.181), (2.132, 0.191)]:
        s.cord("Enamel bands", ring((0, 0, z), r), 0.021, "#1F7572", pen, kind="ceramic", cyclic=True)
    return pen
