"""The hand-stitched skyline of the toy park."""

from math import cos, sin

from sundries import blanket, button, cream, flax, honey, midnight, scarlet, stitch_star
from wool import T, lerp, ring, softened

PINK = "#EA7D93"
SHELL = "#FFB3A7"
PETAL = "#F699A2"
BERRY = "#AB4262"
BLUE = "#25518C"
ROYAL = "#2E70B3"
DENIM = "#174079"
ICE = "#88D1DC"
CREAM = "#FFE2AA"


def lancet(width, height, point=0.63):
    x = width * 0.5
    z = height * 0.5
    return [
        (-x, -z),
        (x, -z),
        (x, 0.12 * z),
        (x, 0.49 * z),
        (0.63 * x, 0.736 * z),
        (0, z * 1.07),
        (-0.63 * x, 0.736 * z),
        (-x, 0.49 * z),
        (-x, 0.12 * z),
    ]


def window(s, parent, pos, h=0.41, angle=0, lit=True):
    a = s.group("Arch | little", pos, parent, (0, 0, angle))
    w = 0.48 * h
    for i, (k, c) in enumerate([(1.22, cream), (1.04, BERRY), (0.81, "#FFCB61" if lit else "#295087")]):
        s.patch(
            "Arch | inset",
            (0, -0.027 * i, 0),
            lancet(w * k, h * k),
            0.062,
            c,
            a,
            soften=2,
            fuzz="pressed" if i == 0 else None,
            length=0.48,
        )
    s.cords(
        "Window cross",
        [
            [(0, -0.101, -0.391 * h), (0, -0.101, 0.37 * h)],
            [(-0.198 * h, -0.099, 0.015), (0.198 * h, -0.099, 0.015)],
        ],
        0.019 * h,
        cream if not lit else "#B66945",
        a,
    )
    s.puff(
        "Sill",
        (0, -0.036, -0.515 * h),
        (0.334 * h, 0.10 * h, 0.071 * h),
        cream,
        a,
        fuzz="pressed",
        length=0.4,
        sides=16,
    )


def hank(s, root, z, r, w, c):
    return s.lathe(
        "Coiled welt",
        (0, 0, z),
        [
            (r * 0.866, -w),
            (r * 0.97, -w * 0.92),
            (r * 1.009, -w * 0.34),
            (r * 1.009, w * 0.41),
            (r * 0.97, w * 0.92),
            (r * 0.868, w),
        ],
        c,
        root,
        sides=38,
        wobble=0.009,
        fuzz="pressed",
        length=0.55,
        density=0.76,
    )


def hat(s, root, z, r, h, c=ROYAL, bands=3, flag=False, finial=False, k=0):
    # Rolled, overlapping hems, each making a soft shadow on the crown underneath.
    for j in range(bands):
        t = j / bands
        u = (j + 1) / bands
        bot = r * (1 - t) ** 0.89 * (1.082 if j else 1.0)
        top = 0.046 if j + 1 == bands else r * (1 - u) ** 0.89 * 0.96
        L = h / bands
        profile = [
            (bot * 0.849, -0.027),
            (bot * 0.976, 0),
            (bot, 0.062 * L),
            (bot * 0.978, 0.127 * L),
            (lerp(bot, top, 0.356), L * 0.30),
            (lerp(bot, top, 0.683), L * 0.685),
            (top, L * 1.071),
        ]
        s.lathe(
            "Cobalt felt | shingle",
            (0, 0, z + h * t),
            profile,
            (
                c,
                (BLUE if c == ROYAL else ROYAL)
                if c in (ROYAL, BLUE)
                else ("#F4B93E" if c != "#3394B4" else ROYAL),
                c,
                DENIM,
            )[j],
            root,
            wobble=0.024,
            sides=48,
            fuzz="wool",
            density=0.82,
            length=0.72,
        )
        if j == 0 or r > 0.68:
            blanket(
                s,
                root,
                (0, 0, z + h * t + L * 0.073),
                bot,
                bot,
                flax if j == 0 else ICE,
                r=min(0.014, 0.019 * r + 0.003),
                step=0.135 if j == 0 else 0.112,
                turn=0.038,
            )
    if r > 0.52:
        for j in (-1, 0, 1):
            theta = j * 0.779
            rr = r * 0.668
            g = s.group(
                "Sky pin", (sin(theta) * rr, -cos(theta) * rr, z + 0.311 * h / bands), root, (0, 0, theta)
            )
            stitch_star(
                s,
                g,
                (0, -r * 0.208, 0),
                min(0.094, 0.134 * r),
                flax,
                None,
                (-0.316, 0.16 * j, 0),
                density=0.21,
            )
    top = z + h
    s.puff(
        "Brass point", (0, 0, top + 0.056), (0.081, 0.081, 0.10), honey, root, fuzz="pressed", length=0.54
    )
    if flag:
        high = 0.378 if r > 0.53 else 0.314
        s.cord(
            "Pennant • pin", [(0, 0, top), (0, 0, top + high + 0.027)], 0.023, "#CD8528", root, kind="brass"
        )
        s.puff(
            "Pearl", (0, 0, top + high + 0.042), 0.042, "#FFC557", root, fuzz=None, kind="brass", sides=16
        )
        g = s.track(s.group("Cherry flag", (0, 0, top + high - 0.058), root), "rotation_euler")
        L = min(0.69, r * 0.88)
        H = L * 0.333
        pts = [
            (-L * 0.446, H * 0.58),
            (-L * 0.25, H * 0.56),
            (0.11 * L, H * 0.075),
            (0.61 * L, 0.23 * H),
            (0.42 * L, -H * 0.12),
            (0.49 * L, -H * 0.451),
            (0.049 * L, -H * 0.67),
            (-L * 0.25, -0.304 * H),
            (-L * 0.446, -0.41 * H),
        ]
        s.patch(
            "Silk pennant",
            (L * 0.465, 0, -0.03),
            pts,
            0.056,
            scarlet,
            g,
            soften=1,
            fuzz="wool",
            length=0.49,
        )
        s.frames.append((g, k))
    if finial:
        stitch_star(s, root, (0, 0, top + 0.193), 0.235, "#FFB229", cream, (0, 0.09, 0.03), density=0.86)
        s.cord("Star needle", [(0, 0, top + 0.01), (0, 0, top + 0.21)], 0.022, honey, root)
    return top


def tower(
    s, king, x, y, r, z, roof, c=SHELL, blue=BLUE, flag=False, finial=False, windows=3, step=0.0, trim=True
):
    g = s.group("Spindle | " + str(x), (x, y, step), king)
    h = z - step
    s.lathe(
        "Rosy tower",
        (0, 0, 0),
        [
            (r * 0.95, -0.033),
            (1.02 * r, 0.04),
            (r, 0.162),
            (0.943 * r, h * 0.269),
            (0.917 * r, h * 0.666),
            (0.957 * r, h - 0.43),
            (0.95 * r, h - 0.279),
            (r * 1.084, h - 0.229),
            (r * 1.09, h - 0.12),
            (r * 1.033, h - 0.008),
        ],
        c,
        g,
        wobble=0.015,
        sides=44,
        fuzz="wool",
        density=0.76,
        length=0.72,
    )
    hank(s, g, h - 0.019, r * 1.13, 0.079, CREAM)
    hank(s, g, h - 0.248, r * 1.066, 0.036, flax)
    if trim:
        hank(s, g, 0.164, r * 1.044, 0.084, CREAM)
        hank(s, g, 0.331, r, 0.052, BERRY)
        if r > 0.498:
            hank(s, g, h * 0.474, r * 0.95, 0.066, cream)
            blanket(s, g, (0, 0, h * 0.474), r * 0.95, r * 0.95, "#C26756", r=0.01)
    wh = min(0.622, r * 0.875, h * 0.224)
    for j in range(windows):
        a = (j - (windows - 1) * 0.5) * 0.989 + (x % 1) * 0.091
        window(
            s,
            g,
            (sin(a) * r * 0.942, -cos(a) * r * 0.942, h - 0.39 - wh * 0.53),
            wh,
            a,
            (j + round(y * 5)) % 3 != 1,
        )
    if h > 2.11 and r > 0.489 and trim:
        window(s, g, (0, -r * 0.973, h * 0.302), wh * 0.83, 0, False)
    hat(s, g, h, r * 1.26, roof, blue, 3 if r > 0.532 else 2, flag, finial, x * 0.52)
    return g


def rose(s, gate, z):
    g = s.group("Embroidered rose window", (0, -0.102, z), gate)
    for j, (r, c) in enumerate([(0.474, BERRY), (0.441, cream), (0.383, honey), (0.338, midnight)]):
        s.puff(
            "Embroidery hoop",
            (0, -0.029 * j, 0),
            (r, 0.053, r),
            c,
            g,
            shape=0.83,
            wobble=0.013,
            fuzz="pressed",
            length=0.463,
        )
    s.stitch(
        "Overcast", ring((0, -0.087, 0), 0.414, n=72, axis="y"), BERRY, g, closed=True, step=0.093, r=0.012
    )
    for j in range(10):
        a = j * T / 10.0
        s.puff(
            "Rose petal",
            (0.218 * sin(a), -0.136, 0.218 * cos(a)),
            (0.054, 0.029, 0.101),
            ("#F57282", "#6ED2D1")[j % 2],
            g,
            (0, a, 0),
            shape=0.97,
            taper=0.013,
            fuzz="pressed",
            length=0.33,
            sides=16,
        )
    stitch_star(s, g, (0, -0.183, 0), 0.153, "#FECB45", None, (0, 0.031, 0), density=0.41)


def entrance(s, K):
    g = s.group("The rose gate", (0, 0, 0), K)
    s.block("Main hall", (0, 0.86, 1.269), (1.43, 0.84, 1.257), PINK, g, bevel=0.151, fuzz="pressed")
    # Tall gabled front with applied binding on the cut edge.
    border = [
        (-1.233, -1.391),
        (1.233, -1.391),
        (1.233, 0.695),
        (0.833, 1.02),
        (0, 1.789),
        (-0.833, 1.02),
        (-1.233, 0.695),
    ]
    s.patch(
        "Gable", (0, -0.025, 1.406), border, 0.143, PETAL, g, soften=1, dome=0.031, fuzz="wool", length=0.62
    )
    for d in (-1, 1):
        roof = s.block(
            "Slate ridge",
            (0.71 * d, 0.828, 2.704),
            (0.923, 0.982, 0.129),
            BLUE,
            g,
            (0, d * 0.677, 0),
            bevel=0.112,
            fuzz="wool",
            length=0.65,
        )
        s.cord("Edge binding", [(-0.87, -0.974, -0.02), (0.87, -0.974, -0.02)], 0.051, cream, roof)
        s.stitch(
            "Ridge chain", [(-0.82, -0.984, 0.048), (0.82, -0.984, 0.048)], honey, roof, step=0.104, r=0.012
        )
        for k in (-0.699, -0.352, 0, 0.349, 0.695):
            s.cord("Quilted fold", [(k, -0.802, 0.119), (k, 0.874, 0.119)], 0.013, "#5085B3", roof)
    s.patch(
        "Ridge cap",
        (0, -0.051, 2.739),
        [(-0.58, -0.148), (0.58, -0.148), (0, 0.445)],
        0.111,
        PETAL,
        g,
        soften=1,
        fuzz="pressed",
    )
    s.cord(
        "Upper gable seam",
        [(-0.952, -0.117, 2.284), (0, -0.125, 3.039), (0.952, -0.117, 2.284)],
        0.027,
        CREAM,
        g,
    )
    stitch_star(s, g, (0, -0.137, 2.873), 0.119, honey, None)
    W = 0.802
    for i, (f, c) in enumerate(
        [(1.141, BERRY), (1.066, CREAM), (0.939, "#BB5553"), (0.882, "#542235"), (0.793, "#973E41")]
    ):
        w = W * f
        h = 1.691 * f
        pts = [
            (-w, -0.921),
            (w, -0.921),
            (w, h * 0.629 - 0.846),
            (0.954 * w, h * 0.761 - 0.846),
            (0.528 * w, h * 0.916 - 0.846),
            (0, h - 0.846),
            (-0.528 * w, h * 0.916 - 0.846),
            (-0.954 * w, h * 0.761 - 0.846),
            (-w, h * 0.629 - 0.846),
        ]
        s.patch(
            "Hearth arch",
            (0, -0.113 - i * 0.042, 0.895),
            pts,
            0.088,
            c,
            g,
            soften=2,
            dome=0.07,
            fuzz="pressed",
            length=0.45,
        )
    s.stitch(
        "Portal braid",
        softened(
            [
                (-0.795, -0.222, 0.1),
                (-0.795, -0.222, 1.17),
                (-0.694, -0.222, 1.42),
                (0, -0.222, 1.798),
                (0.694, -0.222, 1.42),
                (0.795, -0.222, 1.17),
                (0.795, -0.222, 0.10),
            ],
            2,
            False,
        ),
        honey,
        g,
        step=0.11,
        r=0.017,
    )
    # Two little doors, upholstered hinges and a star above the catch.
    s.cord("Door joint", [(0, -0.338, 0.069), (0, -0.338, 1.355)], 0.024, "#592938", g)
    for d in (-1, 1):
        for z in (0.323, 0.956):
            s.block(
                "Gate hinge",
                (d * 0.503, -0.336, z),
                (0.122, 0.026, 0.042),
                "#603245",
                g,
                bevel=0.023,
                fuzz=None,
            )
            s.puff("Brass nail", (d * 0.41, -0.364, z), 0.022, honey, g, fuzz=None, kind="brass")
        button(s, g, (d * 0.122, -0.352, 0.559), 0.067, honey, "#7C392E")
        s.stitch(
            "Pillar",
            [(d * 0.978, -0.113, 0.373), (d * 0.978, -0.113, 1.887)],
            cream,
            g,
            step=0.132,
            r=0.019,
        )
    stitch_star(s, g, (0, -0.355, 1.061), 0.196, "#FBBF39", cream)
    rose(s, g, 2.285)
    # Stairs descend from the raised terrace to the bank.
    for i in range(3):
        s.block(
            "Front step",
            (0, -0.509 - 0.207 * i, 0.033 - 0.086 * i),
            (0.947 + 0.062 * i, 0.161, 0.079),
            ["#F9C690", "#E99378", "#F9BD8C"][i],
            g,
            bevel=0.045,
            fuzz="pressed",
            length=0.61,
        )


def palace(s, loc=(-1.02, 0.989, 0.299)):
    K = s.group("Pink palace", loc)
    # Main spire, two tall companions and the lower crown all have staggered peaks.
    tower(s, K, -0.393, 2.41, 0.723, 4.288, 1.595, SHELL, BLUE, finial=True, step=1.166)
    tower(s, K, 0.693, 2.48, 0.471, 3.918, 1.366, "#FCC38B", "#3394B4", flag=True, step=1.456, windows=2)
    tower(s, K, -1.537, 2.18, 0.414, 3.491, 1.292, PETAL, "#D69229", step=1.066)
    tower(s, K, -2.398, 1.764, 0.613, 3.076, 1.211, SHELL, ROYAL, flag=True)
    tower(s, K, 2.108, 1.869, 0.594, 3.345, 1.364, PINK, ROYAL, flag=True)
    tower(s, K, 1.364, 1.863, 0.349, 3.306, 1.284, cream, "#D69127", step=0.611, windows=2)
    s.block("North keep", (0, 1.892, 1.64), (1.91, 0.633, 1.589), PINK, K, bevel=0.173, fuzz="pressed")
    for d in (-1, 1):
        g = s.group("Rampart", (d * 2.453, 0.98, 0), K, (0, 0, d * 0.146))
        s.block(
            "Curtain wall", (0, 0, 0.795), (1.422, 0.393, 0.824), "#EB8792", g, bevel=0.088, fuzz="pressed"
        )
        s.block(
            "Lower course", (0, -0.008, 0.293), (1.446, 0.414, 0.104), SHELL, g, bevel=0.064, fuzz="pressed"
        )
        s.block(
            "High course", (0, -0.036, 1.522), (1.443, 0.421, 0.094), cream, g, bevel=0.059, fuzz="pressed"
        )
        for j in range(-3, 4):
            s.block(
                "Parapet",
                (j * 0.401, -0.245, 1.721),
                (0.138, 0.175, 0.175),
                SHELL,
                g,
                bevel=0.074,
                fuzz="pressed",
                length=0.66,
            )
        for j in (-1, 0, 1):
            window(s, g, (j * 0.575, -0.406, 0.966), 0.553, lit=j != 1)
        s.stitch(
            "Stone row", [(-1.36, -0.413, 0.561), (1.36, -0.413, 0.561)], cream, g, step=0.135, r=0.014
        )
        tower(s, K, d * 3.657, 1.028, 0.45, 1.991, 0.952, PETAL, BLUE, flag=False)
    entrance(s, K)
    for d in (-1, 1):
        g = tower(s, K, d * 1.275, 0.134, 0.448, 2.354, 1.049, SHELL, ROYAL, windows=3)
        # A little swallow-tailed banner hangs down the front of each flanking tower.
        s.patch(
            "Banner",
            (0, -0.444, 1.001),
            [(-0.176, 0.346), (0.176, 0.346), (0.176, -0.238), (0, -0.374), (-0.176, -0.238)],
            0.077,
            scarlet if d < 0 else DENIM,
            g,
            soften=1,
            fuzz="pressed",
            length=0.47,
        )
        stitch_star(s, g, (0, -0.512, 1.05), 0.13, flax, None)
        s.cord("Pennant bar", [(-0.217, -0.474, 1.367), (0.217, -0.474, 1.367)], 0.024, "#E8A33F", g)
    return K
