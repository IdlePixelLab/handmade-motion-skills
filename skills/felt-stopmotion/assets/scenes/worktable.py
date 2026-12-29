"""The softly lit workbench. Z=0 is the top of the needle mat."""

from math import cos, pi, sin

from sundries import button
from wool import T, look, rand, rgb, ring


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


def cushion(s, wood, loc):
    root = s.group("Tomato pincushion", loc, rot=(0, 0, -0.25))
    s.lathe(
        "Enamel tin",
        (0, 0, 0),
        [(0.552, 0.001), (0.6, 0.06), (0.639, 0.123), (0.656, 0.172), (0.657, 0.225)],
        "#E9A042",
        root,
        fuzz=None,
        kind="ceramic",
    )
    s.cord("Gold tin edge", ring((0, 0, 0.211), 0.665), 0.031, "#FFB94A", root, kind="brass", cyclic=True)
    s.puff(
        "Tomato", (0, 0, 0.54), (0.764, 0.764, 0.479), "#C7422C", root, fuzz="wool", length=0.75, shape=0.90
    )
    for j in range(8):
        a = T * j / 8
        s.puff(
            "Red lobe",
            (0.375 * cos(a), 0.375 * sin(a), 0.568),
            (0.444, 0.321, 0.431),
            "#DE4630" if j % 2 else "#DF4936",
            root,
            rot=(0, 0, a),
            shape=0.87,
            fuzz="wool",
            length=0.75,
        )
        b = a + pi / 8
        s.puff(
            "Leaf",
            (0.222 * cos(b), 0.222 * sin(b), 0.982),
            (0.264, 0.092, 0.044),
            "#376144" if j % 2 else "#529053",
            root,
            (0, 0.122, b),
            fuzz="pressed",
        )
    s.puff("Stem", (0, 0, 1.021), (0.096, 0.091, 0.086), "#3E6644", root)
    for i, (x, y, h, tilt, c) in enumerate(
        [
            (-0.407, -0.024, 0.669, -0.36, "#FECA68"),
            (-0.21, 0.19, 0.876, -0.105, "#EBFBF3"),
            (0.333, -0.1, 0.759, 0.305, "#50BECE"),
            (0.488, 0.091, 0.55, 0.588, "#E98772"),
        ]
    ):
        pin = s.group("Glass pin", (x, y, 0.869), root, (0.10 * sin(i), tilt, 0))
        s.cord("Needle metal", [(0, 0, -0.116), (0, 0, h)], 0.013, "#E1D8BC", pin, kind="brass")
        s.puff("Pinned glass", (0, 0, h), 0.083, c, pin, kind="eye", fuzz=None)
    return root


def background(s, wood):
    s.block("Wallpaper", (0, 6.75, 3), (18, 0.22, 5.8), "#377873", kind="plain", fuzz=None)
    for x in [-10, -5.82, -0.9, 3.93]:
        s.block("Morning pane", (x, 6.389, 4.55), (2.4, 0.096, 4.1), "#8CC8B4", kind="back", fuzz=None)
    g = rand("April outside")
    for k in range(105):
        x = g.uniform(-8.0, 7)
        z = g.uniform(0.3, 4)
        r = g.uniform(0.3, 1.15)
        c = g.choice(["#567F58", "#77A078", "#C1D588", "#7EADA0", "#70B3AB", "#8BBEBA", "#70AC86"])
        s.puff(
            "Garden",
            (x, 6.071 - 0.12 * sin(3 * k), z),
            (r, 0.13, r * 0.95),
            c,
            kind="back",
            sides=13,
            fuzz=None,
        )
    for k in range(32):
        x = g.uniform(-7, 6)
        z = g.uniform(0.27, 4.8)
        r = g.uniform(0.045, 0.185)
        s.puff(
            "Sunlit gap",
            (x, 5.759, z),
            (r, 0.048, r),
            "#FFECA6" if k % 4 else "#E5FEED",
            kind="glow",
            fuzz=None,
            sides=12,
        )
    for x in (-4.922, -2.402, 2.515, 4.976):
        s.block("Mullion", (x, 5.492, 3), (0.108, 0.161, 5), "#F6DEBB", fuzz=None, kind="plain")
    s.block("Sill", (0, 5.206, 0.283), (12, 0.385, 0.187), wood, bevel=0.031, fuzz=None)
    s.block("Window bar", (0, 5.46, 3.4), (12, 0.19, 0.083), "#FFEAC9", fuzz=None, kind="plain")
    for side in [-1, 1]:
        root = s.group("Plants", (0.02 + side * 4.561, 3.72, -0.269))
        s.lathe(
            "Hand thrown plant pot",
            (0, 0, 0),
            [(0.477, 0), (0.553, 0.057), (0.724, 1.154), (0.74, 1.246), (0.68, 1.317)],
            "#E9BC77" if side < 0 else "#A4B0AF",
            root,
            fuzz=None,
            kind="ceramic",
        )
        s.cord("Pot lip", ring((0, 0, 1.24), 0.726), 0.044, "#EEE3BA", root, cyclic=True, kind="ceramic")
        for i in range(11):
            a = T * i / 11
            s.puff(
                "Sprout",
                (0.47 * sin(a), 0.36 * cos(a), 1.695 + 0.20 * cos(7 * a)),
                (0.16 + 0.115 * abs(cos(a)), 0.128, 0.989),
                ["#2B644C", "#4D9456", "#8BB74C", "#5DA364"][i % 4],
                root,
                (0.91 * cos(a), 0.78 * sin(a), 0),
                taper=0.24,
                sides=16,
                kind="plain",
                fuzz=None,
            )
    for x, h, c in [(3.76, 1.48, "#206670"), (-3.606, 1.629, "#ECC275")]:
        s.lathe(
            "Studio jar",
            (x, 2.93, -0.252),
            [
                (0.429, 0.05),
                (0.493, 0.115),
                (0.528, 1.076),
                (0.504, h - 0.14),
                (0.38, h - 0.072),
                (0.383, h),
            ],
            c,
            kind="ceramic",
            fuzz=None,
        )
        for i in range(5):
            a = 4.31 * i
            g = s.group(
                "Tools",
                (x + 0.178 * cos(a), 2.93 + 0.186 * sin(a), h - 0.37),
                rot=(0.12 * cos(a), 0.135 * sin(a), 0),
            )
            s.cord(
                "Tool shaft",
                [(0, 0, -0.17), (0, 0, 1.047 + sin(i * 4.942) * 0.57)],
                0.068,
                wood,
                g,
                kind="plain",
            )
    return


def table(s, wood):
    s.block("Honeysuckle wood", (0, 0, -0.552), (11, 10, 0.259), wood, bevel=0.123, fuzz=None)
    for y in (-1.76, 0.378, 2.39):
        s.cord("Table seam", [(-10, y, -0.294), (10, y, -0.294)], 0.009, "#965D37", kind="plain")
    s.lathe(
        "Lower mat",
        (0, 0, 0),
        [(2.61, -0.29), (2.68, -0.273), (2.737, -0.204), (2.747, -0.145), (2.702, -0.095), (2.65, -0.05)],
        "#23635E",
        ell=0.675,
        sides=131,
        wobble=0.002,
        fuzz="wool",
        length=0.68,
        density=0.76,
    )
    s.lathe(
        "Needle mat",
        (0, 0, 0),
        [
            (2.64, -0.148),
            (2.71, -0.129),
            (2.752, -0.082),
            (2.738, -0.046),
            (2.721, -0.024),
            (2.658, -0.006),
            (2.611, -0.001),
            (2.514, 0),
            (1.91, 0),
            (1.13, 0),
            (0.452, 0),
        ],
        "#448D82",
        ell=0.675,
        sides=140,
        wobble=0,
        fuzz="pressed",
        density=1.9,
        length=0.72,
    )
    s.cord("Velvet piping", ring((0, 0, -0.12), (2.744, 1.853), 112), 0.025, "#60AEA0", cyclic=True)
    s.stitch(
        "Embroidered outline",
        ring((0, 0, 0.002), (2.573, 1.718), 140),
        "#F0DB9A",
        normal=(0, 0, 1),
        closed=True,
        r=0.0145,
        step=0.135,
    )
    s.stitch(
        "Edge blanket",
        ring((0, 0, -0.182), (2.741, 1.853), 141),
        "#E4CE86",
        normal=lambda p: (p.x / 2.741**2, p.y / 1.853**2, 0),
        closed=True,
        r=0.0113,
        step=0.161,
        cover=0.56,
        loop=-0.093,
    )
    spool(s, wood, "Carmine", (-3.193, 0.828, -0.286), 0.589, 1.927, "#BD2634", -0.5)
    spool(s, wood, "Marigold", (-3.965, 1.71, -0.285), 0.5, 2.147, "#EEA543", 0.35)
    spool(s, wood, "Blue", (-2.526, 1.923, -0.282), 0.429, 1.257, "#227788", 0.1)
    cushion(s, wood, (3.104, 0.782, -0.283))
    # A short end of the red spool resting beside the pad.
    s.cord(
        "Red thread",
        [
            (-3.39, 0.396, 1.03),
            (-3.63, 0.31, 0.75),
            (-3.84, 0.146, 0.268),
            (-3.93, -0.145, -0.184),
            (-3.786, -0.346, -0.284),
            (-3.21, -0.526, -0.272),
            (-3.02, -0.674, -0.27),
            (-2.803, -1.27, -0.268),
            (-3.26, -1.50, -0.272),
            (-3.49, -1.161, -0.272),
            (-2.435, -1.06, -0.27),
            (-2.142, -1.318, -0.261),
            (-2.199, -1.67, -0.271),
        ],
        0.019,
        "#E23728",
        precision=12,
    )
    for j, (x, y, r, c) in enumerate(
        [
            (-2.779, -0.551, 0.16, "#F6AA25"),
            (-3.384, -0.646, 0.22, "#196968"),
            (2.705, -0.729, 0.229, "#FDB82B"),
            (3.187, -0.629, 0.152, "#E55030"),
        ]
    ):
        g = button(s, None, (x, y, -0.291 + r * 0.34 + 0.007), r, c, thread="#F7E1AD")
        g.rotation_euler = (-pi / 2, 0.018 * (-1) ** j, -0.38 + j)
    for j, (x, y, r, c) in enumerate(
        [
            (-1.904, -0.785, 0.115, "#E0B348"),
            (-2.115, -0.382, 0.076, "#F9E1AF"),
            (2.031, -0.461, 0.105, "#EB7150"),
            (1.836, -0.894, 0.063, "#F1B22F"),
        ]
    ):
        for k in range(5):
            a = k * T / 5 + 0.31 * j
            s.puff(
                "Flax petal",
                (x + r * cos(a), y + r * sin(a), 0.024),
                (r * 0.75, r * 0.395, 0.032),
                "#E9E3BA" if j % 2 == 0 else "#FFD275",
                rot=(0, 0.066, a),
                fuzz="pressed",
                length=0.42,
                sides=14,
            )
        s.puff(
            "Sunflower", (x, y, 0.045), (0.534 * r, 0.538 * r, 0.052), c, fuzz="wool", length=0.39, sides=15
        )


def stage(s):
    wood = timber(s)
    with s.layer("01 • Outside the window"):
        background(s, wood)
    with s.layer("02 • Sewing room"):
        table(s, wood)
    with s.layer("09 • Window, muslin and camera"):
        lights = s.studio_light(0.794, at=(0, 0, 0.98), power=0.892, bounce=0.174)
        lights[0].location = (-4.986, -3.342, 6.523)
        look(lights[0], (0, 0, 0.807))
        lights[0].data.size = 4.631
        lights[0].data.color = rgb("#FFE2BF")[:3]
        lights[1].data.energy *= 0.62
        lights[1].data.color = rgb("#E2F4FF")[:3]
        lights[2].location = (1.848, 2.666, 5.134)
        look(lights[2], (0, -0.253, 1.257))
        lights[2].data.energy *= 0.893
        lights[2].data.size = 3.591
        lights[2].data.color = rgb("#FFE6B8")[:3]
        s.camera((0.756, -15.1, 5.22), (0, 0, 1.594), lens=63.1, focus=(0, -0.632, 1.476), fstop=0.198)
        s.scene.view_settings.exposure = 0.056
    return wood
