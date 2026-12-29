"""Clay aerostat, piped shooting star and little clouds made from offcuts."""

from math import cos, sin, pi
from clay import T, smooth
from press import (
    seal,
    cream,
    vanilla,
    red,
    gold,
    rasp,
    lemon,
    blue,
    aqua,
    sapphire,
    ochre,
    twist,
)
from knead import flow, pulse
from lightbox import blue as dusk


def tag(s, parent):
    # Soft hand-lettered place tag built from fine clay strings.
    glyphs = [
        [[(0, 0), (0, 1), (0.61, 1), (0.82, 0.791), (0.754, 0.561), (0.6, 0.49), (0, 0.49)]],
        [[(0, 0), (0.409, 1), (0.859, 0)], [(0.128, 0.34), (0.696, 0.34)]],
        [
            [(0, 0), (0, 1), (0.536, 1), (0.836, 0.869), (0.811, 0.609), (0.619, 0.512), (0, 0.512)],
            [(0.326, 0.512), (0.866, 0)],
        ],
        [[(0.319, 0), (0.319, 1)], [(0, 1), (0.638, 1)], [(0, 0), (0.638, 0)]],
        [
            [
                (0.814, 0.891),
                (0.619, 1),
                (0.23, 0.997),
                (0.006, 0.833),
                (0.029, 0.636),
                (0.26, 0.516),
                (0.631, 0.439),
                (0.819, 0.307),
                (0.816, 0.162),
                (0.622, 0.0),
                (0.201, 0),
                (0.0, 0.12),
            ]
        ],
    ]
    s.block("Place tag", (0, -0.305, -1.604), (0.376, 0.068, 0.128), gold, parent, bevel=0.044)
    s.block("Red clay", (0, -0.342, -1.603), (0.364, 0.056, 0.113), red, parent, bevel=0.041)
    pts = []
    for k, letter in enumerate(glyphs):
        for seg in letter:
            pts.append([((k - 2) * 0.125 + (x - 0.403) * 0.107, -0.401, -1.67 + 0.128 * z) for x, z in seg])
    s.cords("PARIS", pts, 0.014, cream, parent, roundness=2)


def aerostat(s, rig):
    g = s.track(s.group("Paris by balloon", (0, 0, 0), rig))
    # Continuous watertight gores bulge slightly between two pressed lines.
    form = [
        (0.163, -1.034),
        (0.246, -0.991),
        (0.287, -0.913),
        (0.391, -0.742),
        (0.582, -0.541),
        (0.746, -0.333),
        (0.88, -0.093),
        (0.922, 0.085),
        (0.928, 0.285),
        (0.869, 0.528),
        (0.763, 0.701),
        (0.619, 0.854),
        (0.426, 0.969),
        (0.211, 1.044),
        (0.067, 1.061),
    ]
    pts = []
    faces = []
    bands = 14
    m = 9
    n = bands * m
    for j, (r, z) in enumerate(form):
        for k in range(n):
            a = T * (k / n - 0.5 / bands)
            scale = r * (0.982 + 0.057 * sin(pi * (k % m) / m) + 0.008 * sin(a * 4.0 + j * 0.393))
            pts.append((scale * sin(a), -scale * cos(a), z + 0.007 * sin(a * 3.01 + j * 0.136)))
            if j:
                a0 = (j - 1) * n + k
                a1 = (j - 1) * n + (k + 1) % n
                faces.append((a0, a1, a1 + n, a0 + n))
    faces.extend([tuple(reversed(range(n))), tuple(range((len(form) - 1) * n, len(form) * n))])
    bag = s.mesh("Clay gores", pts, faces, (0, 0, 0), rasp, g)
    bag.data.materials.append(s.mat(cream))
    for k, p in enumerate(bag.data.polygons[:-2]):
        p.material_index = k // m % 2
    for k in range(0, n, m):
        s.cord(
            "Gilded piping",
            [(x * 1.007, y * 1.007, z) for x, y, z in pts[k::n]],
            0.0159,
            gold,
            g,
            kind="foil",
            precision=2,
        )
    s.lathe(
        "Blue star belt",
        (0, 0, 0),
        [
            (0.882, -0.061),
            (0.929, -0.028),
            (0.961, 0.061),
            (0.978, 0.221),
            (0.97, 0.319),
            (0.931, 0.366),
            (0.813, 0.389),
        ],
        sapphire,
        g,
        sides=83,
        wobble=0.014,
    )
    for z, r in [(-0.027, 0.928), (0.334, 0.964), (0.999, 0.344), (-0.996, 0.234)]:
        s.loop("Fillet", (0, 0, z), r, 0.034, gold, g, n=58, kind="foil")
    for k in range(16):
        a = T * k / 16
        seal(
            s,
            "Gold appliqué",
            (0.975 * sin(a), -0.975 * cos(a), 0.163),
            0.14,
            lemon,
            g,
            rot=(0, 0, a),
            depth=0.045,
            angle=0.12 * sin(a * 3),
            kind="light",
        )
        d = a + pi / 16
        s.ball("White dot", (0.978 * sin(d), -0.978 * cos(d), 0.169), 0.033, vanilla, g, sides=12)
    s.tablet("Top button", (0, 0, 1.002), 0.211, 0.14, blue, g, edge=0.065, sides=31)
    s.ball("Brass bell", (0, 0, 1.14), (0.108, 0.106, 0.101), gold, g)
    for d in (-1, 1):
        for u in (-1, 1):
            s.roller(
                "Brass line",
                (0.348 * d, 0.215 * u, -0.724),
                (0.237 * d, 0.206 * u, -1.622),
                0.023,
                ochre,
                g,
                sides=14,
            )
    s.block("Gondola", (0, 0, -1.625), (0.335, 0.31, 0.202), "#D48032", g, bevel=0.134)
    for k in range(2):
        s.block(
            "Basket rim",
            (0, 0, -1.473 - 0.251 * k),
            (0.347 - k * 0.051, 0.319 - k * 0.049, 0.056),
            gold,
            g,
            bevel=0.048,
        )
    s.ball("Burner", (0, 0.0, -1.23), (0.117, 0.115, 0.164), lemon, g, taper=0.128, kind="spark")
    tag(s, g)

    @s.cue
    def drift(i):
        u = smooth(143, 177, i)
        d = dusk(s, i)
        r = 0.0001 + 0.9999 * smooth(141.3, 155.87, i) - 0.157 * d
        g.location = (
            -7.155 + 0.319 * sin(1.7 + 0.061 * i) - 0.899 * d,
            1.989 + 0.324 * cos(0.13 * i),
            0.651 + 5.088 * u + 0.135 * sin(i * 0.129) - 0.136 * d,
        )
        g.scale = (r, r, r * (1 + 0.053 * pulse(i, 175, 7, 9)))
        g.rotation_euler = (
            -0.1 + 0.071 * sin(0.083 * i),
            -0.111 + 0.132 * cos(0.081 * i),
            0.212 + 0.186 * sin(0.067 * i),
        )


def softcloud(s, parent, pos, w, k):
    # Every puff bites into its neighbour. No image cards.
    cloud = s.track(s.group("Soft cloud", pos, parent))
    t = 139.347 + k * 3.662
    s.ball(
        "Fondant",
        (0, 0.121, -0.106),
        (1.27, 0.365, 0.23),
        cream,
        cloud,
        shape=0.749,
        wobble=0.041,
        sides=29,
    )
    for n, (x, y, z, r) in enumerate(
        [
            (-0.99, 0, -0.056, 0.277),
            (-0.611, 0.041, 0.058, 0.442),
            (-0.122, 0.12, 0.205, 0.621),
            (0.413, 0.022, 0.082, 0.438),
            (0.815, 0.053, -0.011, 0.34),
            (1.162, -0.02, -0.133, 0.199),
        ]
    ):
        s.ball(
            "Puff",
            (x, y, z),
            (r * 1.101, r * 0.789, r * 0.968),
            vanilla if n % 2 else "#FFFAE6",
            cloud,
            sides=27,
            wobble=0.063,
            shape=0.887,
        )
    if w > 0.76:
        twist(s, "Cloud curl", (-0.03, -0.357, 0.183), 0.287, cream, cloud, loops=1.247, tube=0.152)
        s.ball("Droplet", (1.55, 0, -0.143), (0.127, 0.099, 0.091), vanilla, cloud, sides=14)

    @s.cue
    def change(i):
        day = smooth(t, t + 11.67, i)
        d = dusk(s, i)
        cloud.location = (
            pos[0] + 0.143 * cos(i * 0.071 + k * 0.63) + (-1) ** k * (1 - day) * 1.382,
            pos[1],
            pos[2] + 0.077 * sin(i * 0.097 + k) - 1.75 * d,
        )
        cloud.rotation_euler = (0, 0.046 * sin(i * 0.09 + k), 0.026)
        z = w * (0.0001 + 0.9999 * day) * (1 - 0.99998 * d)
        cloud.scale = (z, z, z * (0.177 + 0.823 * day))


def comet(s, parent):
    g = s.track(s.group("A wish", (0.0, 0.0, 0), parent), "location", "scale")

    def point(t, c=0):
        return (
            3.02 + 4.752 * t,
            2.764 - 0.848 * t,
            4.387 + 2.129 * t + 1.669 * t * (1 - t) + (0.251 - 0.127 * t) * c,
        )

    for j, tint in enumerate((aqua, lemon, rasp)):
        pts = [point(u / 72, j - 1) for u in range(73)]
        tail = s.cord(
            "Trailing clay",
            pts,
            0.099 + 0.008 * j,
            tint,
            g,
            tapers=[0.071 + 0.918 * (k / 72) ** 0.541 for k in range(73)],
            roundness=4,
        )
        flow(s, tail, 163.1, 183.33)
    star = s.track(s.group("Wandering star", (0, 0, 0), g))
    seal(s, "Shooting star", (0, 0, 0), 0.708, gold, star, depth=0.449, inside=0.577, soft=2)
    seal(
        s,
        "Yellow centre",
        (0, -0.184, 0),
        0.549,
        lemon,
        star,
        depth=0.246,
        soft=2,
        inside=0.57,
        kind="light",
    )
    seal(s, "Pearl star", (0.064, -0.322, 0.058), 0.198, vanilla, star, points=4, depth=0.101, soft=1)

    @s.cue
    def wish(i):
        t = smooth(163.1, 183.33, i)
        v = smooth(213.12, 233.25, i)
        star.location = point(t)
        z = 0.0003 + 0.9997 * smooth(161, 170, i) + 0.137 * pulse(i, 181.389, 2.43, 4)
        star.scale = (z, z, z)
        star.rotation_euler = (-0.135, -2.19 * (1 - t) + 0.288 + 0.05 * cos(0.133 * i), 0.14)
        g.location = (9 * v, 0, 0.122 * sin(i * 0.124) + 0.239 * v)
        g.scale = (1, 1, 1)


def air(s):
    rig = s.group("Floating shapes")
    aerostat(s, rig)
    specs = [
        ((-4.56, 3.807, 5.196), 0.983),
        ((-9.013, 3.812, 3.131), 0.761),
        ((6.261, 3.117, 4.179), 1.112),
        ((2.703, 4.036, 5.634), 0.571),
        ((-3.242, 3.768, 6.456), 0.418),
        ((8.576, 2.136, 3.629), 0.483),
    ]
    for k, (pos, w) in enumerate(specs):
        softcloud(s, rig, pos, w, k)
    comet(s, rig)
    return rig
