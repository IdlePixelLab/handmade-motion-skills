"""Morning in the park. Sky, a balloon sewn in gores, gardens, bridge and foreground."""

from math import cos, pi, sin

import numpy as np
from mailrail import ry
from sundries import cherry, cream, honey, scarlet, stitch_star, wool_cloud
from wool import T, lerp, rand, rgb, ring, smooth

SKY = "#7ACDE3"
MINT = "#69AE7A"
PINE = "#1B674F"
BUSH = "#488A41"
LIME = "#89B344"
BARK = "#8A492F"
PUNCH = "#FA5F67"


def sky_mat(s):
    m = s.mat(SKY, "back")
    g = m.node_tree
    bs = next(x for x in g.nodes if x.type == "BSDF_PRINCIPLED")
    q = g.nodes.new("ShaderNodeTexCoord")
    q.location = (-945, 115)
    xyz = g.nodes.new("ShaderNodeSeparateXYZ")
    xyz.location = (-736, 206)
    g.links.new(q.outputs["Generated"], xyz.inputs[0])
    ramp = g.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-476, 200)
    g.links.new(xyz.outputs["Z"], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = rgb("#F6EAC3")
    ramp.color_ramp.elements[0].position = 0.157
    a = ramp.color_ramp.elements.new(0.381)
    a.color = rgb("#95D9E2")
    a = ramp.color_ramp.elements.new(0.612)
    a.color = rgb("#54B6DC")
    ramp.color_ramp.elements[-1].color = rgb("#358BC2")
    n = g.nodes.new("ShaderNodeTexNoise")
    n.location = (-677, -164)
    g.links.new(q.outputs["Object"], n.inputs["Vector"])
    n.inputs["Scale"].default_value = 4.0
    n.inputs["Detail"].default_value = 5
    mix = g.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.location = (-92, 139)
    mix.inputs[0].default_value = 0.194
    g.links.new(n.outputs[0], mix.inputs[2])
    g.links.new(ramp.outputs[0], mix.inputs[1])
    g.links.new(mix.outputs[0], bs.inputs["Base Color"])
    g.links.new(mix.outputs[0], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 0.752
    return m


def hotair(s, loc, size=1):
    g = s.track(s.group("Lantern balloon", loc), "location", "rotation_euler")
    g.scale = (size,) * 3
    phases = 14

    def surface(u, a, b=0.0):
        r = (0.837 * sin(pi * u) ** 0.755) * (0.668 + 0.613 * u) + 0.17 * (1.0 - u) ** 2
        r *= 1 + 0.023 * sin(pi * a) ** 2
        r += b
        t = a * T / phases
        return (r * cos(t), r * sin(t), -1.051 + 2.086 * u)

    for i in range(phases):
        vs = []
        fs = []
        for j in range(29):
            for k in range(9):
                vs.append(surface((j + 0.035) / 28.08, i + k / 8))
                if k * j:
                    q = j * 9 + k
                    fs.append((q - 10, q - 9, q, q - 1))
        s.mesh(
            "Balloon | lobe",
            vs,
            fs,
            (0, 0, 0),
            [scarlet, "#FFF0BC", "#F8A12D", cream, scarlet, "#FFD770", cream][i % 7],
            g,
            fuzz="wool",
            density=0.612,
            length=0.88,
        )
        seam = [surface(0.095 + j * 0.864 / 39, i, 0.011) for j in range(40)]
        s.cord("Gore | piping", seam, 0.014, "#DA6439", g)
        if i >= 7:
            s.stitch(
                "Gore | running stitch",
                [surface(0.21 + j * 0.702 / 38, i + 0.11, 0.008) for j in range(39)],
                cream if i % 2 else "#A84935",
                g,
                step=0.102,
                r=0.012,
                normal=lambda p: (p.x, p.y, 0.018),
            )
    s.puff("Crown", (0, 0, 1.039), (0.114, 0.114, 0.083), "#C7492D", g, fuzz="pressed")
    s.puff("Throat", (0, 0, -1.04), (0.203, 0.203, 0.061), cherry, g, shape=0.77, fuzz="pressed")
    for d in (-1, 1):
        for q in (-1, 1):
            s.cord(
                "Basket | tie",
                [(d * 0.146, q * 0.083, -1.056), (d * 0.195, q * 0.171, -1.346)],
                0.016,
                "#87472F",
                g,
            )
    s.block("Basket", (0, 0, -1.465), (0.218, 0.191, 0.137), "#B55D25", g, bevel=0.076, fuzz="wool")
    s.block(
        "Basket | binding", (0, 0, -1.348), (0.249, 0.198, 0.042), honey, g, bevel=0.042, fuzz="pressed"
    )
    stitch_star(s, g, (0, -0.213, -1.46), 0.078, cream, None)
    return g


def sky(s):
    s.block("Clear morning", (0, 14.32, 5.5), (23, 0.25, 8), sky_mat(s), bevel=0, fuzz=None)
    for i, (x, y, z, size) in enumerate(
        [
            (-6.90, 9.63, 4.522, 1.784),
            (-3.42, 10.71, 5.518, 0.793),
            (1.81, 10.59, 5.771, 1.297),
            (8.186, 10.79, 5.056, 1.432),
        ]
    ):
        wool_cloud(s, None, (x, y, z), size, "#FFF5D8", seed=i + 47, fuzz="wool")
    balloon = hotair(s, (4.965, 7.422, 5.128), 0.994)
    # The back row is bluish, and the second has a stitched running line.
    for j, (x, y, r, h, c) in enumerate(
        [
            (-10.41, 9.82, 4.6, 3.097, "#3A9198"),
            (-5.261, 9.34, 4.37, 3.213, "#579CA0"),
            (-0.71, 9.2, 4.25, 2.62, "#6DB4B0"),
            (4.128, 9.18, 4.319, 2.822, "#5198A0"),
            (9.54, 8.475, 4.41, 3.326, "#3A8989"),
            (-8.59, 5.64, 4.12, 2.115, "#479874"),
            (-4.62, 6.16, 3.55, 2.224, "#60AB7F"),
            (3.81, 6.34, 3.976, 2.267, "#73AC70"),
            (8.16, 5.94, 3.71, 2.714, "#34926B"),
        ]
    ):
        s.puff(
            "Folded hills",
            (x, y, -0.354),
            (r, 1.483, h + 0.354),
            c,
            fuzz="fleck",
            wobble=0.04,
            density=0.21,
            sides=48,
        )
        if j >= 5:
            pts = [
                (x + 0.946 * r * cos(a), y - 0.494, -0.361 + 0.946 * (h + 0.354) * sin(a))
                for a in np.linspace(0.12, pi - 0.12, 71)
            ]
            s.stitch("Hill | seam", pts, "#ADC560", step=0.189, r=0.026)
    return balloon


def blossom(s, g, pos, scale, col, spin=0.0, rounder=1.0, fuzz=False, lean=-0.387):
    flower = s.group("Blossom", pos, g, (lean, spin, 0.145 * sin(spin)))
    for i in range(5):
        a = T * i / 5
        s.puff(
            "Petal",
            (0.612 * scale * sin(a), 0, 0.612 * scale * cos(a)),
            (0.368 * scale * rounder, 0.264 * scale, 0.47 * scale),
            col,
            flower,
            (0, a, 0),
            sides=13,
            wobble=0.03,
            taper=-0.157,
            fuzz="pressed" if fuzz else None,
            density=0.58,
            length=0.44,
        )
    s.puff(
        "Pollen",
        (0, -0.235 * scale, 0),
        (0.359 * scale, 0.213 * scale, 0.359 * scale),
        "#F5AD32",
        flower,
        sides=14,
        fuzz=None,
    )
    return flower


def tree(s, x, y, k=1.0, seed=4, coral=True):
    g = s.group("Cherry" if coral else "Pear", (x, y, 0))
    g.scale = (k,) * 3
    u = rand("tree" + str(seed))
    col = (
        ["#EE7782", "#FF9C9B", "#ED667B", "#F9ABA0"]
        if coral
        else ["#70A046", "#528E33", "#ACC648", "#7CA736"]
    )
    s.lathe(
        "Trunk",
        (0, 0, 0),
        [(0.376, -0.04), (0.242, 0.191), (0.186, 0.664), (0.172, 1.24), (0.169, 1.642), (0.108, 2.44)],
        BARK,
        g,
        wobble=0.086,
        lean=0.155,
        fuzz="wool",
        density=0.53,
        length=0.725,
        sides=27,
    )
    for d in (-1, 1):
        s.cord(
            "Twig",
            [(0.047, 0, 0.761), (0.085, 0, 1.263), (0.654 * d, 0.081, 1.579), (0.796 * d, 0, 2.047)],
            0.166,
            BARK,
            g,
            precision=4,
            tapers=[0.95, 0.812, 0.653, 0.34],
        )
    for t in (0.321, 0.452, 0.75, 0.931):
        s.cord(
            "Bark",
            [(-0.077, -0.175, t - 0.01), (0.031, -0.201, t), (0.106, -0.179, t + 0.023)],
            0.021,
            "#AE6C37",
            g,
            precision=3,
        )
    masses = [
        (-0.73, 0.008, 2.376, 0.781),
        (0.812, 0.014, 2.357, 0.839),
        (-0.047, 0.148, 3.069, 0.932),
        (-0.233, -0.413, 2.346, 0.851),
        (0.551, -0.288, 2.826, 0.683),
        (-0.694, -0.219, 2.951, 0.576),
        (0.126, 0.10, 3.568, 0.541),
    ]
    for j, (cx, cy, cz, r) in enumerate(masses):
        s.puff(
            "Wool crown",
            (cx, cy, cz),
            (r, r * 0.884, r * 0.926),
            col[(j + seed) % 4],
            g,
            wobble=0.087,
            sides=35,
            fuzz="soft",
            density=0.473,
            length=1.13,
        )
    for j, (cx, cy, cz, r) in enumerate(masses):
        if j == 2:
            continue
        a = 1.38 + j * 2.255 + seed * 0.713
        b = 0.693 + 0.024 * j
        pos = (cx + r * cos(a) * sin(b), cy - r * 0.891 * cos(b), cz + r * sin(a) * sin(b))
        sprig = s.group("Crown • sprays", pos, g, (-0.12, a - 0.27, 0))
        for d in (-1, 1):
            s.puff(
                "Leaf",
                (0.133 * d, -0.024, 0.079),
                (0.084, 0.045, 0.204),
                ["#80AD49", "#659842"][int(d > 0)],
                sprig,
                rot=(0, d * 1.174, 0),
                taper=0.337,
                fuzz="pressed",
                length=0.44,
                sides=14,
            )
        blossom(
            s,
            sprig,
            (0, -0.101, -0.032),
            0.156,
            "#FFDFB7" if j % 3 == 0 else "#DC485F",
            spin=0.461 * j,
            lean=-0.018,
            fuzz=True,
        )
        for h in (0, 1):
            a = u.uniform(0, T)
            b = u.uniform(0.227, 0.745)
            pos = (cx + r * cos(a) * sin(b), cy - r * 0.932 * cos(b), cz + r * sin(a) * sin(b))
            if h == 0 or cx < 0.077:
                blossom(
                    s,
                    g,
                    pos,
                    u.uniform(0.124, 0.177),
                    u.choice(["#FFDFBB", "#FFF3E1", "#DE3F5A"] if coral else ["#FEF2C2", honey]),
                    spin=a,
                    lean=-0.163,
                )
            else:
                s.puff(
                    "Leaf",
                    pos,
                    (0.088, 0.056, 0.196),
                    u.choice(["#659744", "#9EBC54"]),
                    g,
                    rot=(-0.186, sin(a) * 0.974, 0.046),
                    taper=0.289,
                    fuzz="pressed",
                    length=0.77,
                    sides=18,
                )
    return g


def spruce(s, x, y, k, c, seed=0, z=0.0):
    g = s.group("Topiary", (x, y, z))
    g.scale = (k,) * 3
    s.lathe("Trunk", (0, 0, 0), [(0.134, -0.005), (0.098, 0.583)], BARK, g, sides=16, fuzz="pressed")
    for i in range(3):
        r = 0.568 - i * 0.122
        s.lathe(
            "Rounded bough",
            (0, 0, 0.256 + 0.427 * i),
            [
                (r * 0.69, 0),
                (r * 0.95, 0.062),
                (r, 0.143),
                (0.946 * r, 0.234),
                (r * 0.64, 0.505),
                (0.127, 0.766),
                (0.053, 0.872),
                (0.015, 0.88),
            ],
            c if i % 2 == 0 else "#438963",
            g,
            wobble=0.062,
            lean=0.076 * sin(seed + i),
            sides=27,
            fuzz="wool",
            length=0.813,
            density=0.607,
        )
        if k > 0.85:
            s.stitch(
                "Hem",
                ring((0, 0, 0.419 + 0.427 * i), r * 1.005, 42),
                "#9CC46A",
                g,
                r=0.012,
                step=0.109,
                normal=lambda p: (p.x, p.y, 0),
                closed=True,
            )


def tuft(s, g, x, y, z, r, c, detail=25, density=0.47):
    return s.puff(
        "Hedge",
        (x, y, z),
        (r * 1.098, r * 0.93, r * 0.861),
        c,
        g,
        wobble=0.071,
        fuzz="wool",
        length=1.07,
        density=density,
        sides=detail,
    )


def little_garden(s, origin, w, count, seed, high=0.68, bg=False):
    g = s.group("Border", origin)
    u = rand("garden " + str(seed))
    C = ["#548A45", "#6FA631", "#206851", "#94B939", "#2C7B54"]
    for k in range(count + 2):
        x = u.uniform(-w * 0.596, w * 0.587)
        y = u.uniform(-0.033, 0.257)
        r = u.uniform(0.201, 0.393) * high
        tuft(s, g, x, y, r * 0.39, r, u.choice(C), 17, 0.55)
    for j in range(count):
        x = w * ((j + 0.45) / count - 0.5) + u.uniform(-0.084, 0.084)
        y = -u.uniform(0.073, 0.206)
        r = u.uniform(0.107, 0.181) * high
        tall = high * u.uniform(0.325, 0.747)
        turn = u.uniform(-0.233, 0.233)
        s.cord(
            "Stem",
            [(x, y, 0.02), (x + 0.084 * turn, y, tall * 0.62), (x + 0.375 * turn, y, tall)],
            r * 0.135,
            PINE,
            g,
            precision=3,
        )
        for d in (-1, 1):
            s.puff(
                "Leaf",
                (x + d * r * 0.53, y - 0.016, tall * 0.409),
                (r * 0.45, r * 0.276, r * 0.94),
                u.choice(C),
                g,
                rot=(0, 0.675 * d, 0),
                taper=0.254,
                fuzz=None if bg else "pressed",
                sides=13,
                length=0.55,
            )
        blossom(
            s,
            g,
            (x + 0.375 * turn, y - 0.033, tall),
            r,
            u.choice([cream, "#FFF1D8", PUNCH, "#FF7A39", "#F64B6B", honey, "#FFE3B4"]),
            spin=u.uniform(-0.524, 0.524),
            fuzz=not bg,
        )
    return g


def gardens(s):
    for i, (x, y, k) in enumerate(
        [
            (-7.97, 3.21, 1.813),
            (-5.297, 3.1, 1.429),
            (-4.544, 4.39, 1.537),
            (2.624, 4.232, 1.49),
            (3.672, 2.998, 0.787),
            (6.035, 3.092, 1.569),
            (7.747, 3.56, 2.03),
            (-7.174, 1.476, 1.107),
            (4.961, 2.144, 0.893),
        ]
    ):
        spruce(s, x, y, k, "#257762" if i % 2 else "#548E56", i)
    tree(s, -7.13, 1.537, 1.108, 3, True)
    tree(s, 7.328, 1.615, 1.075, 1, True)
    for j, (x, y, k) in enumerate(
        [
            (-5.376, 0.486, 0.642),
            (-4.161, 0.573, 0.529),
            (-2.993, 0.572, 0.488),
            (0.958, 0.65, 0.437),
            (2.229, 0.568, 0.598),
            (5.781, 1.36, 0.668),
        ]
    ):
        spruce(s, x, y, k, "#316544", j, 0.132)
    u = rand("avenue")
    for i in range(43):
        x = u.uniform(-8, 8)
        if -2.2 < x < 0.181:
            continue
        r = u.uniform(0.187, 0.493)
        y = 0.38 + (0.04 if abs(x) < 3.09 else 0.17) + u.uniform(-0.096, 0.147)
        if x > 2.89:
            y += 0.806
        tuft(
            s,
            None,
            x,
            y,
            0.267 + r * 0.172,
            r,
            u.choice(["#428C54", "#7BA532", "#558650", "#A6BC33", "#387342"]),
            21,
        )
    for j, (x, y, w, n, h) in enumerate(
        [
            (-6.92, -0.329, 1.646, 7, 0.94),
            (-4.129, 0.13, 2.525, 8, 0.776),
            (1.272, 0.326, 1.803, 6, 0.856),
            (5.811, 0.771, 2.09, 6, 0.914),
        ]
    ):
        little_garden(s, (x, y, 0.14), w, n, j, high=h, bg=True)
    little_garden(s, (-5.974, -4.777, -0.018), 2.916, 8, 100, high=1.234)
    little_garden(s, (6.139, -4.466, 0.007), 2.444, 8, 200, high=1.162)
    little_garden(s, (2.337, -4.129, 0.009), 0.794, 3, 316, high=0.838)
    little_garden(s, (-2.284, -5.98, 0.016), 2.005, 6, 811, high=0.837)
    little_garden(s, (5.541, -2.419, 0.031), 1.106, 4, 713, high=0.883)
    # Small paired leaves, kept away from the sleepers.
    for i in range(66):
        x = u.uniform(-7, 7)
        y = u.uniform(-5.606, 0.293)
        if abs(y - ry(x)) < 0.80 or -0.096 > y > -2.31 or (2.5 < x < 4.971 and -4.14 < y < -2.54):
            continue
        t = u.uniform(0.057, 0.127)
        for d in (-1, 1):
            s.puff(
                "Grass",
                (x + d * t * 0.47, y, 0.028),
                (0.046, 0.051, t),
                u.choice(["#66942B", "#517733", "#B8CE54"]),
                rot=(0.057, d * 0.64, 0.009),
                fuzz=None,
                sides=12,
                wobble=0.036,
                taper=0.12,
            )


def stream(s):
    # Bordered, slightly uneven felt strips that follow the bank, with ivory stitches in the water.
    def banks(x):
        lo = -1.806 + 0.264 * sin(x * 1.33) + 0.491 * cos(x * 0.81 + 0.211)
        hi = 0.023 + 0.284 * sin(x * 0.791)
        cut = smooth(1.29, 3.26, x)
        left = smooth(-4.49, -6.331, x)
        return (lerp(lerp(lo, -0.512, left), 0.192, cut), lerp(hi, 0.579, cut))

    def fabric(scale, offset, c):
        vs = []
        fs = []
        N = 96
        for i, x in enumerate(np.linspace(-7.757, 3.747, N)):
            a, b = banks(x)
            r = 0.5 * (b - a) * scale
            m = (a + b) * 0.5
            for k, (u, zz) in enumerate(
                [
                    (-1, -0.055),
                    (-1, 0.006),
                    (-0.979, 0.023),
                    (0, 0.031),
                    (0.979, 0.023),
                    (1, 0.005),
                    (1, -0.055),
                ]
            ):
                vs.append((x, m + r * u, zz + offset))
                if k * i:
                    j = i * 7 + k
                    fs.append((j - 8, j - 1, j, j - 7))
        s.mesh("Water • felt strip", vs, fs, (0, 0, 0), c, fuzz="pressed", length=0.47, density=0.43)

    fabric(1.112, 0.038, "#478D6B")
    fabric(1.004, 0.062, "#82DAC7")
    fabric(0.9, 0.086, "#22A8C4")
    s.stitch(
        "Current",
        [(x, banks(x)[0] + 0.139, 0.122) for x in np.linspace(-6.77, 2.81, 120)],
        cream,
        normal=(0, 0, 1),
        r=0.018,
        step=0.159,
        cover=0.54,
    )
    u = rand("Flecks")
    for i in range(37):
        x = u.uniform(-6.94, 2.536)
        a, b = banks(x)
        if -2.142 < x < 0.105:
            continue
        y = u.uniform(a + 0.156, b - 0.14)
        s.puff(
            "Wavelet",
            (x, y, 0.123),
            (u.uniform(0.09, 0.24), 0.042, 0.017),
            u.choice(["#98E4DA", "#C4F8EC", "#258DBC"]),
            fuzz=None,
            wobble=0.021,
            sides=16,
        )
    g = s.group("Star bridge", (-1.018, -0.975, 0))
    s.block(
        "Underlay",
        (0, 0.047, 0.125),
        (0.987, 0.988, 0.119),
        "#A54A3D",
        g,
        bevel=0.064,
        fuzz="pressed",
        density=0.64,
    )
    for j in range(9):
        y = j * 0.221 - 0.862
        s.block(
            "Plank",
            (0, y, 0.214 + 0.109 * cos(y * 1.81)),
            (1.054, 0.117, 0.073),
            "#F99D65" if j % 2 == 0 else "#F2B471",
            g,
            bevel=0.053,
            fuzz="pressed",
            density=0.57,
            length=0.63,
        )
    for d in (-1, 1):
        for y in (-0.838, -0.281, 0.281, 0.838):
            z = 0.676 + 0.102 * cos(y * 1.81)
            s.lathe(
                "Post",
                (d * 0.946, y, 0.176),
                [(0.097, -0.01), (0.074, 0.122), (0.076, z - 0.202), (0.098, z - 0.129)],
                "#C04E47",
                g,
                fuzz="pressed",
                sides=16,
            )
            s.puff("Cap", (d * 0.946, y, z + 0.083), 0.114, honey, g, fuzz="pressed", length=0.57)
        s.cord(
            "Handrail",
            [(d * 0.943, t, 0.65 + 0.118 * cos(t * 1.81)) for t in np.linspace(-0.91, 0.91, 23)],
            0.058,
            cherry,
            g,
            precision=2,
        )
    for j in range(4):
        s.puff(
            "Paver",
            (-1.002 + 0.446 * (j % 2 - 0.5), -2.116 - 0.228 * (j // 2), 0.02),
            (0.249, 0.201, 0.062),
            "#EAD188",
            fuzz="pressed",
            length=0.38,
        )
    u = rand("Waterlilies")
    for j, x in enumerate([-3.028, -3.22, 1.246, 1.563, -5.236]):
        a, b = banks(x)
        y = (a + b) * 0.5 + u.uniform(-0.162, 0.158)
        s.puff("Pad", (x, y, 0.126), (0.178, 0.129, 0.031), "#4C9354", fuzz="pressed", length=0.4)
        if j % 2 == 0:
            blossom(s, None, (x, y, 0.173), 0.106, "#F8889B", spin=0.145, lean=-1.04)
