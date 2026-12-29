"""A marbled slab and a free-rolling miniature rolling pin on a macaron-colored stage."""

from math import cos, sin, pi
import numpy as np
from clay import T, smooth, rand
from press import loaf, seal, cream, gold, red, blue, lemon, sea, rose
from knead import sculpt

TOP = -0.83
GRASS = "#8DBF34"


def surface(s):
    # Each palette band uses the same topology through all forming poses.
    block = loaf(8.855, 0.852, 0.306, n=9, mid=15)

    def fingerprints(P, t):
        z = P[:, 2].copy()
        x, y, _ = P.T
        q = np.arctan2(y, x)
        gate = (np.sin(pi * z / max(z)) ** 2) * (1 - t) ** 1.4
        # Folds from stacking and rebinding the scraps.
        P[:, 2] += gate * (0.106 * np.sin(3 * q + z * 0.49) + 0.061 * np.cos(5 * q + z * 1.4))
        v = P.copy()
        v[:, 2] -= max(P[:, 2]) * 0.51
        v /= np.maximum(0.001, np.linalg.norm(v, axis=1)[:, None])
        for a, b, r, h in [
            (-0.41, -0.03, 0.254, 0.228),
            (-0.09, 0.17, 0.267, 0.142),
            (0.49, 0.47, 0.23, 0.165),
            (-0.83, 0.52, 0.148, 0.113),
        ]:
            d = np.linalg.norm(v - np.array([sin(a) * cos(b), -cos(a) * cos(b), sin(b)]), axis=1) / r
            P -= v * (gate * h * (np.exp(-d * d * 1.43) - 0.26 * np.exp(-((d - 1.24) ** 2) * 7)))[:, None]

    srf = sculpt(
        s,
        "Pistachio dough",
        (0, 0, TOP),
        block,
        GRASS,
        None,
        7.4,
        31.45,
        sides=176,
        ell=0.71,
        wobble=0.00324,
        touch=fingerprints,
        keep_marks=False,
        stops=[
            (0.0, "The lump", 0.859, 0.057, 0.953, 0.897),
            (0.193, "First contact", 0.604, 0.042, 0.934, 0.854),
            (0.452, "Rolling out", 0.293, 0.023, 0.837, 0.743),
            (0.735, "Broad pad", 0.113, 0.014, 0.773, 0.597),
            (0.893, "Last pass", 0.068, 0.006, 0.746, 0.448),
        ],
    )
    n = len(srf.data.vertices) // len(block)
    # A laminated cross-section, kept on the dough as it stretches.
    for c in ["#158F87", "#F9B466", "#FFF0BB", "#62B842", "#66C7BB"]:
        srf.data.materials.append(s.mat(c, "clay"))
    for k, p in enumerate(srf.data.polygons[:-2]):
        j = k // n
        p.material_index = (
            1 if j < 8 else 2 if j < 11 else 3 if j < 17 else 5 if j < 19 else 4 if j < 24 else 0
        )
    srf.data.polygons[-2].material_index = 1
    # A standing wire of colour under the milled rim.
    lip = s.group("Edge impressions")
    for j in range(130):
        a = (j + 0.5) * T / 130
        d = 0.5 if j % 2 else 1
        p = (8.803 * sin(a), -6.269 * cos(a), -0.459)
        if j % 5 == 0:
            seal(s, "Little star mark", p, 0.097, cream, lip, rot=(0.0, 0, a), soft=1, depth=0.087)
        else:
            s.ball(
                "Stamped dot",
                p,
                (0.039 * d + 0.021, 0.064, 0.04 * d + 0.022),
                "#F19B31" if j % 2 else "#20A8A0",
                lip,
                (0, 0, a),
                sides=11,
            )
    s.track(lip, "location", "scale")

    @s.cue
    def show(i):
        p = smooth(31.09, 35.72, i)
        lip.location.z = -0.951 * (1 - p)
        lip.scale = (0.719 + 0.281 * p, 0.719 + 0.281 * p, 0.431 + 0.569 * p)

    return srf


def tools(s):
    R = rand("Studio table")
    for sign in (-1, 1):
        prop = s.group("Leftovers", (5.811 * sign, 0.213, TOP), rot=(0, 0, sign * 0.09))
        colors = [blue, "#31BAAD", "#FFB93C"] if sign == 1 else ["#EF4773", "#FE8176", "#FCAF7C"]
        for j in range(3):
            s.block(
                "Spare plasticine",
                ((j - 1) * 0.55, 1.2, 0.254),
                (0.272, 1.198, 0.281),
                colors[j],
                prop,
                (0, 0, 0.085 * sign),
                bevel=0.187,
            )
            for k in range(3):
                pts = [
                    ((j - 1) * 0.55 + 0.092 * sign * (1 - q) + (k - 1) * 0.083, -0.029 + q * 2.27, 0.525)
                    for q in (0.081, 0.509, 0.914)
                ]
                s.cord("Draw line", pts, 0.019, colors[j], prop)
        for j in range(8):
            r = R.uniform(0.074, 0.231)
            x = R.uniform(-1.82, 0.95) * sign
            y = R.uniform(-2.7, 2.8)
            if abs(x) < 1.07 and y > -0.22:
                continue
            s.ball(
                "A pinch of clay",
                (x, y, r * 0.796),
                (r, r * 0.933, r * 0.883),
                [rose, lemon, sea, cream, blue, red][j % 6],
                prop,
                wobble=0.062,
                sides=22,
            )
        spat = s.group("Tool", (1.082 * sign, -1.073, 0.141), prop, (pi / 2, 0, 0.55 * sign))
        s.tablet("Maple shank", (0, 0, -1.112), 0.127, 2.597, "#D99154", spat, kind="wood", edge=0.09)
        for q in [-0.963, -0.88, -0.791, 0.89]:
            s.loop("Lacquer", (0, 0, q), 0.123, 0.023, cream if q > 0 else "#C86736", spat)
        s.ball("Spatula", (0, 0, 1.835), (0.242, 0.057, 0.668), cream, spat, taper=-0.43, sides=31)
        s.tablet("Neck", (0, 0, 1.284), 0.134, 0.168, colors[2], spat)
        s.track(prop, "location")

        @s.cue
        def move(i, prop=prop, d=sign):
            prop.location.x = d * (5.811 + smooth(11.57, 24.467, i) * 15.97)


def rolling(s, dough):
    # Follow the highest point under the rolling cylinder at every pose.
    key = dough.data.shape_keys.key_blocks
    poses = []
    for b in key:
        v = np.empty((len(b.data), 3), np.float32)
        b.data.foreach_get("co", v.ravel())
        poses.append(v)
    top = s.track(s.group("Rolling pin"), "location", "rotation_euler")
    tool = s.group("Barrel", (0, 0, 0), top, (0, pi / 2, 0))
    rad = 0.636
    L = 9.364
    s.tablet(
        "Applewood roller",
        (0, 0, -L / 2),
        rad,
        L,
        "#DE995D",
        tool,
        edge=0.132,
        kind="wood",
        sides=66,
        wobble=0.004,
    )
    for d in (-1, 1):
        root = s.group("Handle", (0, 0, L / 2 * d), tool, (0, pi if d < 0 else 0, 0))
        s.tablet("Axle", (0, 0, -0.266), 0.224, 0.641, "#92572C", root, edge=0.096, kind="wood")
        s.ball(
            "Pottery grip",
            (0, 0, 0.811),
            (0.341, 0.351, 0.794),
            red if d < 0 else "#2C85A9",
            root,
            taper=-0.188,
            shape=0.731,
            kind="glaze",
        )
        for z, c, q in [
            (-0.161, "#AE6630", 0.027),
            (-0.276, cream, 0.036),
            (-0.379, "#B66E33", 0.012),
            (-0.468, "#AE602F", 0.02),
        ]:
            s.loop("Turned groove", (0, 0, z), rad - 0.003, q, c, root)
        for z, c in [(0.314, gold), (0.407, cream)]:
            s.loop("Painted ring", (0, 0, z), 0.298 if z > 0.34 else 0.269, 0.031, c, root, kind="foil")

    @s.cue
    def move(i):
        t = smooth(1.92, 9.18, i)
        out = smooth(18.72, 39.47, i)
        y = (
            9.8 * (1.0 - t)
            + 0.546
            - 1.78 * smooth(9.63, 19.45, i)
            - 10.72 * out
            - 15.67 * smooth(36, 51, i)
        )
        x = 1.76 * (1.0 - t) + 0.041 * sin(i * 0.174) + 0.537 * out
        rot = -0.052 * (1.0 - t) + 0.009 * sin(i * 0.317) + 0.018 * out
        a = poses[0].copy()
        for k in range(1, len(poses)):
            if key[k].value > 0.0001:
                a += (poses[k] - poses[0]) * key[k].value
        a *= dough.scale.x
        dy = (a[:, 1] - y) * cos(rot) - (a[:, 0] - x) * sin(rot)
        z = np.max(
            a[:, 2] + np.sqrt(np.maximum(0, rad * rad - dy * dy)) - np.maximum(0, np.abs(dy) - rad) * 0.81
        )
        z = max(z - 0.049, rad - 0.005)
        z += 7.21 * (1.0 - t) + 0.782 * out
        top.location = x, y, TOP + z
        top.rotation_euler = (0.17 - y / rad, 0.094 * (1 - t) - 0.094 * out, rot)


def bench(s):
    lump = surface(s)
    tools(s)
    rolling(s, lump)
    return lump
