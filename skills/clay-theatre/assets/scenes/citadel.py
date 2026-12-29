"""The moulded keep. Timing in 12 fps poses. All sizes are in miniature stage units."""

from math import pi, sin, cos
from clay import T
from knead import sculpt, grow, peg, throw
from press import (
    arch,
    solid,
    seal,
    rivet,
    ribbon,
    cone,
    loaf,
    cream,
    vanilla,
    ochre,
    gold,
    lemon,
    red,
    rasp,
    blush,
    pale,
    shade,
    blue,
    night,
    plum,
    sky,
    aqua,
    ivory,
)


def plate(s, o, name, loc, w, h, depth, c, edge=0.019, point=0.19, kind="clay"):
    return solid(s, name, loc, arch(w, h, point, n=14), depth, c, o, bevel=edge, segments=3, kind=kind)


def window(s, parent, where, w, h, angle=0, style=0, pane="#FFB13F"):
    k = s.group("Stamped lancet", where, parent, (0, 0, angle))
    # The lips sit partly inside the rounded wall.
    plate(s, k, "Inset", (0, 0.013, 0), w * 1.32, h * 1.13, 0.113, shade, 0.019)
    plate(s, k, "Cast rim", (0, -0.035, 0.011), w * 1.192, h * 1.077, 0.094, cream, 0.019)
    plate(s, k, "Deep reveal", (0, -0.083, h * 0.061), w * 0.923, h * 0.89, 0.032, plum, 0.009)
    plate(
        s, k, "Window light", (0, -0.105, h * 0.115), w * 0.682, h * 0.737, 0.022, pane, 0.006, kind="light"
    )
    if style > 0:
        s.block("Mullion", (0, -0.117, h * 0.379), (0.018 * w, 0.013, h * 0.276), night, k, bevel=0.008)
        s.block("Cross", (0.0, -0.119, h * 0.511), (0.383 * w, 0.013, 0.03 * h), plum, k, bevel=0.007)
    if style == 2:
        seal(s, "Star cut", (0, -0.125, h * 0.852), 0.225 * w, gold, k, soft=1, kind="foil")
    s.block("Sill", (0, -0.062, 0.025), (0.70 * w, 0.078, 0.04 * h + 0.017), pale, k, bevel=0.034)
    return k


def stars(s, parent, r, h, points, count, offset, kind="foil", tone=lemon):
    for j in range(count):
        a = T * j / count + offset
        size = points * (1 if j % 2 == 0 else 0.668)
        x, y = r * sin(a), -r * cos(a)
        seal(
            s,
            "Gilt star",
            (x, y, h),
            size,
            tone,
            parent,
            rot=(-0.54, 0, a),
            angle=(j % 3 - 1) * 0.21,
            soft=1,
            depth=size * 0.42,
            kind=kind,
        )


def roof(s, parent, x, y, h, r, rh, c, start, flag, angle, high, marked, gilded):
    frame = s.group("Pinched spire", (0, 0, h - 0.023), parent)
    rr = r * (1.40 if high else 1.338)
    dr = (0.052 if x < 0 else -0.058) * r
    v = sculpt(
        s,
        "Point pulled by hand",
        (0, 0, 0),
        cone(rr, rh),
        c,
        frame,
        start,
        start + 10.35,
        sides=54 if high else 42,
        lean=dr,
        ratio=0.91,
        stretch=0.777,
        wobble=0.027,
        slant=(-0.123 if x < 0.4 else 0.077),
    )
    # A ball of each colour settles in the collar before the pinch begins.
    throw(
        s,
        frame,
        start - 7.6,
        start - 0.67,
        (0.44 * (x + 0.51), 0.27, 1.03 + abs(x) * 0.135),
        0.486,
        0.51,
        smash=0.168,
        lead=0.531,
    )
    band = s.group("Rolled eave", (0, 0, 0), frame)
    grow(s, band, start + 5.14, start + 10.197, wide=0.876, release=0.069)
    s.loop(
        "Heel of roof",
        (0, 0, rh * 0.051),
        rr * 0.963,
        0.052 if high else 0.039,
        gold if not gilded else ochre,
        band,
        kind="foil",
    )
    zcol = "#EE8630" if gilded else "#3981D2"
    for j, (scale, z) in enumerate(((0.742, 0.221), (0.452, 0.505), (0.236, 0.761))):
        if j == 2 and r < 0.42:
            continue
        x0 = dr * z
        s.loop(
            "Groove",
            (x0, 0, z * rh - 0.018),
            rr * scale,
            0.034 if high else 0.024,
            "#B55320" if gilded else "#183977",
            band,
        )
        s.loop(
            "Turned lip",
            (x0, 0, z * rh + 0.013),
            rr * scale,
            0.039 if high else 0.029,
            (lemon if gilded else gold if high and j == 1 else zcol),
            band,
        )
    if marked:
        stars(
            s,
            band,
            0.855 * rr,
            rh * 0.157,
            0.165 * r,
            11 if high else 9,
            angle,
            tone=vanilla if gilded else lemon,
        )
        if r > 0.47:
            stars(s, band, 0.579 * rr, rh * 0.377, 0.153 * r, 7, angle + pi / 7)
    else:
        rivet(s, "Candy buttons", (0, 0, rh * 0.119), 0.88 * rr, 10, 0.053 * r, cream, band, axis="z")
    jewel = s.group("Copper finial", (dr, 0, rh - 0.049), frame)
    s.ball(
        "Gilded bead",
        (0, 0, 0.015),
        (0.102, 0.102, 0.106) if high else (0.072, 0.072, 0.081),
        gold,
        jewel,
        kind="foil",
    )
    L = 0.36 if high else 0.396 if flag else 0.181
    s.roller("Stem", (0, 0, 0.04), (0, 0, L), 0.03 if high else 0.0185, gold, jewel, kind="foil", sides=14)
    if high:
        seal(
            s,
            "Morning star",
            (0, 0.012, L + 0.085),
            0.294,
            ochre,
            jewel,
            depth=0.116,
            points=4,
            inside=0.422,
        )
        seal(
            s,
            "Morning star • gilding",
            (0, -0.043, L + 0.108),
            0.255,
            lemon,
            jewel,
            depth=0.088,
            points=4,
            inside=0.414,
            kind="spark",
        )
        s.ball("Small pearl", (0, -0.112, L + 0.115), 0.056, vanilla, jewel, kind="light")
    elif flag:
        ribbon(
            s,
            "Cherry pennant",
            (0.0, 0, L - 0.123),
            0.582 if r > 0.45 else 0.423,
            0.192,
            rasp,
            jewel,
            phase=0.4 * angle,
            angle=0.28,
        )
        s.ball("Pennant bead", (0, 0, L), 0.046, lemon, jewel, kind="foil")
    else:
        s.ball("Finial", (0, 0, L), (0.035, 0.036, 0.071), lemon, jewel, shape=1.16, taper=0.4)
    peg(s, jewel, start + 8.8, 117.5 if high else start + 12.53, (0, 0, -0.132), twist=0.337, vertical=True)
    return v


def tower(s, parent, name, x, y, r, h, rh, body, cap, lag, flag=False, high=False, marked=True):
    g = s.group(name, (x, y, 0), parent)
    start = 65.57 + lag
    gilded = cap in (gold, lemon, "#FCA21A")
    sides = 63 if high else 43
    # The pink cylinder is also a sculpt, independently of the blue spire.
    k = s.group("Tower blank", (0, 0, 0), g)
    raw = sculpt(
        s,
        "Pulled tower",
        (0, 0, 0),
        loaf(r, h, b=r * 0.16, mid=12, waist=0.026),
        body,
        k,
        start,
        start + 14.6,
        sides=sides,
        wobble=0.014,
        ratio=0.936,
        stretch=0.64,
        slant=0.083 * (-1 if x < 0 else 1),
    )
    throw(
        s,
        k,
        start - 8.604,
        start - 0.397,
        (x * 0.51, -0.46, 0.56),
        0.786,
        1.375 if x < 0 else -1.218,
        lead=0.58,
    )
    f = s.group("Crown bands", (0, 0, h), g)
    peg(s, f, start + 11.37, start + 16.01, (0, 0, -0.216), spread=0.27, vertical=True)
    s.tablet("Blush collar", (0, 0, -0.273 * r), r * 1.092, 0.274 * r, pale, f, edge=0.069)
    s.loop("Collar slip", (0, 0, -0.025 * r), r * 1.086, 0.051 * r, gold, f, kind="foil")
    s.loop("Ring groove", (0, 0, -0.338 * r), r * 0.984, 0.044 * r, shade, f)
    s.loop("Ring relief", (0, 0, -0.286 * r), r * 1.009, 0.047 * r, "#FFC695", f)
    if high:
        s.tablet("Lantern", (0, 0, -1.144), 1.019 * r, 1.044, "#FFBAC1", f, edge=0.06)
        s.tablet("Lantern lip", (0, 0, -1.174), 1.14 * r, 0.145, cream, f, edge=0.061)
        s.loop("Broad gilt ring", (0, 0, -1.117), 1.116 * r, 0.032, gold, f, kind="foil")
        for j in range(8):
            a = j * T / 8 + 0.095
            q = s.group("Crown window", (r * sin(a), -r * cos(a), -0.973), f, (0, 0, a))
            if j == 0:
                s.ball("Gilded oval", (0, -0.023, 0.368), (0.244, 0.109, 0.354), gold, q, kind="foil")
                s.ball("Midnight oval", (0, -0.058, 0.368), (0.193, 0.109, 0.276), night, q)
                seal(
                    s,
                    "North star",
                    (0, -0.163, 0.368),
                    0.172,
                    lemon,
                    q,
                    points=4,
                    inside=0.413,
                    soft=1,
                    kind="light",
                )
            else:
                window(s, q, (0, 0, 0.037), 0.247, 0.54, style=1, pane="#FFAE36" if j % 3 else sky)
        s.loop("Joint", (0, 0, -1.295), 0.987 * r, 0.045, shade, f)
    else:
        size = min(r * 0.52, 0.277)
        altitude = min(0.76, r * 1.021)
        z = h - r * 0.524 - altitude
        for j in range(-2, 3):
            a = j * 1.139 + 0.151 * (1 if x < 0 else -1)
            o = window(
                s,
                g,
                (0.978 * r * sin(a), -0.978 * r * cos(a), z),
                size,
                altitude,
                a,
                style=int(r > 0.53),
                pane=("#FFB64F" if j % 3 == 0 else "#6AD5E2" if j == -1 else "#FF985D"),
            )
            peg(
                s,
                o,
                start + 14 + (abs(j) * 0.53),
                start + 18 + 0.41 * abs(j),
                (-0.138 * sin(a), 0.138 * cos(a), 0.0),
            )
        if h >= 2.07:
            row = s.group("Pressed masonry", (0, 0, 0), g)
            grow(s, row, start + 9.7, start + 14.33, wide=0.68)
            s.loop("Waist band", (0, 0, z - 0.125), 0.997 * r, 0.037, ivory, row)
            for q in range(2):
                for j in range(4):
                    a = -1.46 + j * 0.945 + 0.387 * q
                    if (j + q) % 3 == 1:
                        continue
                    s.ball(
                        "Moulded brick",
                        (r * 0.984 * sin(a), -r * 0.984 * cos(a), 0.382 * r + q * 0.207),
                        (0.204 * r, 0.042, 0.088),
                        blush if (j + q) % 2 else "#E98595",
                        row,
                        rot=(0, 0.052 * sin(j), a),
                        shape=0.466,
                    )
    roof(s, g, x, y, h, r, rh, cap, 95.16 + lag * 0.833, flag, lag * 0.352, high, marked, gilded)
    return raw


def gable(s, o, w, depth, h, peak, c=blue):
    g = s.group("Cobalt gable", (0, 0, h - 0.07), o)
    r = w * 0.5
    for d in (-1, 1):
        points = [(0, peak + 0.112), (r * d, -0.061), (d * (r - 0.045), -0.226), (0, peak - 0.076)]
        solid(s, "Rolled roof panel", (0, 0, 0), points, depth, c, g, bevel=0.057)
        for j in range(6):
            y = (j / 5 - 0.5) * depth
            s.roller("Roof seam", (0, y, peak + 0.094), (d * r, y, -0.074), 0.041, "#3D7FC8", g, sides=13)
        s.roller(
            "Gable gold",
            (0, -0.5 * depth - 0.017, peak + 0.064),
            (d * r, -depth * 0.5 - 0.017, -0.119),
            0.036,
            gold,
            g,
            sides=15,
            kind="foil",
        )
        s.roller(
            "Ivory eave",
            (0, -0.5 * depth - 0.007, peak - 0.061),
            (d * (r - 0.07), -depth * 0.5 - 0.007, -0.238),
            0.054,
            cream,
            g,
            sides=17,
        )
    s.roller(
        "Ridge cap", (0, -depth * 0.5, peak + 0.028), (0, depth * 0.5, peak + 0.028), 0.112, "#3475CC", g
    )
    return g


def rosette(s, p, x, y, z, r, turn=0.0):
    root = s.group("Rose window", (x, y, z), p)
    for n, (rr, c, kind) in enumerate(
        [(1.097, shade, "clay"), (1.032, cream, "clay"), (0.938, gold, "foil"), (0.851, plum, "clay")]
    ):
        s.tablet(
            "Round cutter",
            (0, -0.034 * n, 0),
            r * rr,
            0.092,
            c,
            root,
            edge=0.041,
            rot=(pi / 2, 0, 0),
            kind=kind,
        )
    for j in range(10):
        a = T * j / 10
        size = r * (0.304 if j % 2 == 0 else 0.274)
        s.ball(
            "Pâte de verre",
            (0.521 * r * sin(a), -0.198, 0.521 * r * cos(a)),
            (0.139 * r, 0.056, size),
            [aqua, rasp, "#6EBDE4", gold, "#F58687"][j % 5],
            root,
            (0, a, 0),
            taper=-0.206,
            kind="light",
        )
    rivet(s, "Gilt dot", (0, -0.14, 0), 0.965 * r, 18, 0.028, lemon, root, kind="foil")
    s.ball("Heart of the rose", (0, -0.213, 0), (0.336 * r, 0.073, 0.336 * r), gold, root, kind="foil")
    seal(s, "Raised stamp", (0, -0.282, 0), r * 0.306, vanilla, root, kind="light")
    return root


def front(s, parent):
    g = s.group("Rose gate", (0, -1.102, 0), parent)
    w = 2.47
    h = 2.993
    rise = 1.049
    d = 0.802
    facade = arch(1.131, 1.713, 0.214, feet=-0.041, n=22) + [
        (w * 0.5, -0.041),
        (w * 0.5, h),
        (0, h + rise),
        (-w * 0.5, h),
        (-w * 0.5, -0.041),
    ]
    solid(s, "Cut through arch", (0, 0, 0), facade, d, "#F88CA0", g, bevel=0.071)
    r = gable(s, g, w + 0.214, d + 0.336, h, rise, "#3561B9")
    grow(s, r, 95.17, 104.09, foot=0.109, twist=0.036)
    panel = s.group("Door in the passage", (0, 0.438, 0), g)
    plate(s, panel, "Deep doorway", (0, 0.022, -0.136), 1.73, 2.22, 0.212, "#71374E", 0.063)
    plate(s, panel, "Rose light", (0, -0.079, -0.01), 1.182, 1.624, 0.117, "#FF6A25", 0.048, kind="light")
    for j in range(8):
        x = (j - 3.5) * 0.124
        height = 1.442 - 0.412 * (abs(x) * 1.97) ** 1.78
        s.block(
            "Oak strip",
            (x, -0.172, height * 0.5 - 0.067),
            (0.06, 0.048, height * 0.489),
            ["#AD4733", "#A53636", "#A13C30"][j % 3],
            panel,
            bevel=0.017,
        )
    for q in (0.29, 0.819):
        for side in (-1, 1):
            s.block("Brace", (side * 0.251, -0.214, q), (0.198, 0.037, 0.038), ochre, panel, bevel=0.023)
    s.ball("Golden bolt", (0, -0.234, 0.682), 0.085, gold, panel, kind="foil")
    y = -d * 0.5
    ring = s.group("Piped arch", (0, y, 0), g)
    for j, (width, height, radius, c) in enumerate(
        ((1.427, 1.932, 0.109, shade), (1.408, 1.892, 0.089, cream), (1.215, 1.771, 0.037, gold))
    ):
        pts = [(a, -0.005 - 0.036 * j, b) for a, b in arch(width, height, 0.235, feet=0.033, n=34)]
        s.cord("Extruded arch", pts, radius, c, ring, precision=3, kind="foil" if j == 2 else "clay")
    for a in range(-5, 6):
        angle = pi * a / 11.46
        xx = 0.734 * sin(angle)
        zz = 1.13 + 0.745 * cos(angle) + 0.15 * (1 - abs(sin(angle)))
        s.ball(
            "Pressed voussoir",
            (xx, -0.105, zz),
            (0.076, 0.033, 0.047),
            lemon if not a else gold,
            ring,
            rot=(0, angle, 0),
            shape=0.651,
            kind="foil",
        )
    for e in (-1, 1):
        s.roller("Sugar column", (0.673 * e, -0.067, 0.058), (0.673 * e, -0.067, 1.149), 0.085, ivory, ring)
        for zz in (0.155, 1.095):
            s.tablet(
                "Foot of column",
                (0.673 * e, -0.072, zz - 0.057),
                0.128,
                0.103,
                gold,
                ring,
                edge=0.024,
                sides=26,
                kind="foil",
            )
        s.block("Carved return", (1.129 * e, 0.025, 1.375), (0.213, 0.091, 1.435), pale, ring, bevel=0.085)
        s.roller(
            "Icing line", (e * 0.94, -0.011, 0.67), (e * 0.94, -0.011, 2.717), 0.033, cream, ring, sides=17
        )
        banner = s.group("Silk pennon", (e * 0.87, -0.105, 1.913), ring)
        solid(
            s,
            "Blue and red",
            [0, 0, 0],
            [(-0.145, 0.134), (0.145, 0.134), (0.145, -0.451), (0, -0.57), (-0.145, -0.451)],
            0.08,
            red if e < 0 else blue,
            banner,
            bevel=0.025,
            rot=(0, 0.027 * e, 0),
        )
        s.roller("Hanger", (-0.203, 0, 0.149), (0.203, 0, 0.149), 0.04, gold, banner, kind="foil", sides=16)
        seal(s, "Heraldic star", (0, -0.049, -0.172), 0.121, lemon, banner, kind="foil", points=4)
        for j in range(3):
            x = e * (0.49 + j * 0.16)
            z = 2.927 - 0.755 * (abs(x) - 0.49) + 0.429
            seal(s, "Pressed glint", (x, -0.057, z), 0.061, vanilla, ring, points=4, soft=1)
    peg(s, ring, 80.77, 89.23, (0, 0.371, -0.21), 0.06, release=0.047)
    medallion = rosette(s, g, 0, y - 0.062, 2.667, 0.546)
    from stamp import emboss

    emboss(s, g, 2.667)
    peg(s, medallion, 121.8, 126.25, (0, 0.236, 0), 1.209, spread=0.355)
    # Fleurs-de-lys around the great window.
    for e in (-1, 1):
        s.ball("Lily", (0.098 * e, y - 0.049, 3.388), (0.041, 0.052, 0.097), gold, g, (0, 0.949 * e, 0))
    s.ball("Fleur-de-lys", (0, y - 0.052, 3.487), (0.056, 0.056, 0.158), lemon, g)
    seal(s, "Diamond key", (0, y - 0.184, 2.063), 0.159, lemon, g, points=4, inside=0.476)
    grow(s, g, 65.48, 80.892, press=0.283, foot=0.14, wide=0.648, release=0.074)
    return g


def side(s, parent, d):
    g = s.group("Somerset gallery", (d * 2.362, -0.407, 0), parent, (0, 0, 0.242 * d))
    s.block("Gallery", (0, 0, 0.765), (1.353, 0.359, 0.794), "#EE7D91", g, bevel=0.137)
    s.block("Pink limestone", (0, -0.022, 0.273), (1.368, 0.383, 0.286), "#C67179", g, bevel=0.102)
    s.block("Shoulder", (0, 0, 1.446), (1.423, 0.416, 0.105), pale, g, bevel=0.062)
    for j in range(8):
        x = (j - 3.5) * 0.359
        s.block("Soft merlon", (x, 0, 1.576), (0.131, 0.322, 0.19), blush, g, bevel=0.071)
        s.block("Cream merlon cap", (x, 0, 1.728), (0.143, 0.331, 0.046), cream, g, bevel=0.04)
    for j in range(5):
        window(
            s,
            g,
            ((j - 2) * 0.439, -0.37, 0.711),
            0.198,
            0.521,
            style=int(j == 2),
            pane="#FF8F32" if j % 2 else "#96DDF3",
        )
    s.roller("Piped gold", (-1.362, -0.424, 1.435), (1.362, -0.424, 1.435), 0.022, gold, g, kind="foil")
    s.roller("Sill", (-1.38, -0.398, 0.568), (1.38, -0.398, 0.568), 0.064, ivory, g)
    for j in range(10):
        x = (j % 5 - 2.25) * 0.481 + 0.216 * (j // 5)
        s.block(
            "Cake brick",
            (x, -0.398, 0.194 + 0.21 * (j // 5)),
            (0.226, 0.047, 0.093),
            ["#EA997B", "#E78787", "#FCAD99"][j % 3],
            g,
            bevel=0.043,
        )
    grow(s, g, 71.61 + d, 83.6 + d, foot=0.183, twist=-0.194 * d, lean=-0.207 * d)
    return g


def palace(s):
    root = s.group("Castle on the hill", (0, 0.926, 0.385))
    root.scale.x = 1.054
    body = s.group("Grand logis", (0, 0.396, 0), root)
    s.block("The keep", (0.004, 0, 1.441), (1.962, 1.101, 1.568), "#F08AA0", body, bevel=0.221)
    s.block("Frieze", (0, 0, 2.864), (2.016, 1.221, 0.131), pale, body, bevel=0.084)
    s.block("Gilt string course", (0, 0, 2.716), (2.059, 1.168, 0.048), gold, body, bevel=0.043)
    for e in (-1, 1):
        for n in range(4):
            window(s, body, (e * 1.965, (n - 1.5) * 0.514, 1.708), 0.28, 0.777, e * pi / 2, 1)
    r = gable(s, body, 4.269, 2.48, 3.062, 0.91)
    grow(s, r, 95.23, 105.62)
    grow(s, body, 59.661, 75.181, foot=0.239, press=0.242, lean=0.177)
    front(s, root)
    for d in (-1, 1):
        side(s, root, d)
    # position, lower radius, parapet, roof height, colours and sculpting delay
    parts = [
        ("The lantern", -0.164, 0.884, 0.636, 4.959, 1.679, "#FF99AC", "#2148A2", 0.01, False, True, True),
        ("West spindle", -1.469, 1.224, 0.46, 3.88, 1.401, "#FB8BA6", "#315BBA", 3.713, True, False, True),
        ("Gold needle", 0.921, 1.573, 0.326, 4.033, 1.216, "#FFAAB4", gold, 5.16, False, False, False),
        ("Sunrise tower", 1.947, 0.706, 0.561, 3.23, 1.373, "#FF9EAD", "#305DB7", 6.408, True, False, True),
        ("West wing", -2.238, 0.351, 0.574, 2.627, 1.296, "#FFA4AA", "#2A65C5", 6.134, False, False, True),
        (
            "Summer gold",
            -1.857,
            -0.304,
            0.275,
            2.961,
            1.122,
            "#FF95AB",
            "#FCA21A",
            8.843,
            False,
            False,
            False,
        ),
        (
            "Little wing",
            1.737,
            -0.302,
            0.289,
            2.822,
            1.028,
            "#FFAFBF",
            "#4381D3",
            9.79,
            False,
            False,
            False,
        ),
        (
            "Right sentry",
            1.428,
            -1.529,
            0.407,
            2.548,
            1.084,
            "#FA899E",
            "#2456B5",
            8.711,
            True,
            False,
            True,
        ),
        ("Left sentry", -1.441, -1.54, 0.406, 2.315, 1.14, "#FF9DAE", "#3969C2", 8.17, False, False, False),
        (
            "Thorn keep",
            -3.498,
            -0.177,
            0.461,
            1.832,
            0.992,
            "#FA7F92",
            "#284AA7",
            11.524,
            True,
            False,
            True,
        ),
        ("East keep", 3.449, -0.13, 0.496, 2.096, 1.079, "#FC8794", "#3973CC", 12.836, False, False, True),
        (
            "Northwest flèche",
            -0.891,
            1.989,
            0.26,
            3.967,
            1.208,
            "#EC7C8A",
            "#4794DE",
            4.324,
            False,
            False,
            False,
        ),
        ("Golden finial", 2.664, 0.789, 0.254, 2.538, 0.968, "#F88387", gold, 9.318, False, False, False),
    ]
    for values in parts:
        tower(s, root, *values)
    return root
