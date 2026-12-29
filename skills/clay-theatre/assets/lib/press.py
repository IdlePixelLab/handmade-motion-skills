"""Relief, slip, blossoms and cutters for soft modelling compound."""

from math import sin, cos, pi
import bmesh
from clay import star2, T, ring

# Small bright accents on full-value opaque pastels.
cream = "#FFEDC0"
vanilla = "#FFF6DF"
milk = "#FFF5E5"
ochre = "#C06224"
gold = "#FFB325"
lemon = "#FFDB57"
copper = "#A54427"
rasp = "#E73755"
red = "#CF1F39"
rose = "#F67B91"
blush = "#FFA6AA"
pale = "#FFD1BD"
shell = "#EC637D"
shade = "#B44960"
pink = "#FF95A6"
blue = "#1D50AB"
sapphire = "#2949A3"
ciel = "#4B99DE"
night = "#253059"
plum = "#512C53"
aqua = "#2FBFBA"
sea = "#107F87"
sky = "#82D8DF"
sage = "#5AA948"
lime = "#A8CD42"
olive = "#407B3C"
dark = "#213A42"
bark = "#843D37"
ivory = "#FFE3B1"
violet = "#8962BC"


def arch(w, h, point=0.32, feet=0, n=24):
    """A pressed arch, from the left foot over the crown to the right foot."""
    r = w * 0.5
    j = h - r * (1.0 + point)
    return (
        [(-r, feet)]
        + [
            (-r * cos(i * pi / n), j + r * (sin(i * pi / n) + point * (1 - abs(cos(i * pi / n)))))
            for i in range(n + 1)
        ]
        + [(r, feet)]
    )


def solid(s, name, loc, border, thickness, c, parent=None, bevel=0.035, rot=None, kind="clay", segments=4):
    """Bevel a free cut outline, including nonconvex doorways. The front faces -Y."""
    pts = list(border)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
        pts.reverse()
    bm = bmesh.new()
    layers = [[bm.verts.new((x, y, z)) for x, z in pts] for y in (-thickness / 2, thickness / 2)]
    bm.faces.new(layers[0])
    bm.faces.new(layers[1][::-1])
    for i in range(len(pts)):
        bm.faces.new((layers[0][i - 1], layers[1][i - 1], layers[1][i], layers[0][i]))
    bm.normal_update()
    if bevel:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=min(bevel, 0.46 * thickness),
            segments=max(2, round(segments * s.detail)),
            affect="EDGES",
            profile=0.51,
            clamp_overlap=True,
        )
    bm.verts.index_update()
    vs = [tuple(v.co) for v in bm.verts]
    fs = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    o = s.mesh(name, vs, fs, loc, c, parent, rot, kind=kind)
    for p in o.data.polygons:
        if len(p.vertices) > 5:
            p.use_smooth = False
    return o


def seal(s, name, loc, r, c, parent, rot=None, depth=None, points=5, inside=0.53, angle=0, soft=2, **kw):
    return s.patch(
        name,
        loc,
        star2(r, inside, points, angle),
        depth or 0.41 * r,
        c,
        parent,
        rot,
        soften=soft,
        dome=0.188,
        bevel=0.156,
        **kw,
    )


def flour(s, loc, r, c, parent, angle=0.0, tilt=0, eye=gold, n=5, rot=None, depth=0.31, petals=False):
    o = s.group("Pressed flower", loc, parent, rot or (tilt, angle, 0))
    if petals:
        for k in range(n):
            a = T * k / n
            s.ball(
                "Thumb petal",
                (0.525 * r * sin(a), 0, 0.525 * r * cos(a)),
                (r * 0.33, r * 0.29, r * 0.497),
                c,
                o,
                (0, a, 0),
                taper=-0.181,
                wobble=0.05,
                sides=15,
            )
    else:
        p = [
            (sin(a) * r * (0.825 + 0.161 * cos(n * a)), cos(a) * r * (0.825 + 0.161 * cos(n * a)))
            for a in [T * i / (n * 7) for i in range(n * 7)]
        ]
        s.patch("Floret", (0, 0, 0), p, r * depth, c, o, soften=0, dome=0.39, bevel=0.187)
    s.ball("Pollen", (0, -r * depth * 0.848, 0), (0.292 * r, 0.212 * r, 0.289 * r), eye, o, sides=14)
    return o


def twist(s, name, loc, r, c, parent, angle=0, tilt=0, loops=1.7, right=True, tube=0.119):
    pts = []
    for j in range(58):
        u = j / 57
        a = angle + T * loops * u * (1 if right else -1)
        v = r * (0.111 + u * 0.852)
        pts.append((sin(a) * v, -0.208 * r * sin(u * pi), cos(a) * v))
    return s.cord(
        name,
        pts,
        r * tube,
        c,
        parent,
        loc=loc,
        rot=(tilt, 0, 0),
        roundness=3,
        tapers=[min(1, 0.236 + i * 0.124, 0.431 + (57 - i) * 0.132) for i in range(58)],
    )


def ribbon(s, name, loc, w, h, c, parent, phase=0, angle=0):
    """A pennant with two slightly bent flanks and a rolled root."""
    seg = 19
    vs = []
    fs = []
    for i in range(seg):
        t = i / (seg - 1)
        f = h * (1 - 0.627 * t - 0.369 * t**7)
        x = w * t
        y = 0.15 * w * sin(t * 5.64 + phase) * t
        z = 0.267 * h * sin(t * 5.02 + phase) * t + 0.33 * h * t
        for q in range(10):
            a = q * T / 10
            vs.append((x, y + min(f * 0.63, w * 0.054) * sin(a), z - f * 0.5 * cos(a)))
        if i:
            for k in range(10):
                a = i * 10 + k
                b = i * 10 + (k + 1) % 10
                fs.append((a - 10, b - 10, b, a))
    fs += [tuple(reversed(range(10))), tuple(range(len(vs) - 10, len(vs)))]
    o = s.mesh(name, vs, fs, loc, c, parent, rot=(0, 0, angle))
    return o


def crescent(s, name, loc, r, thick, c, parent, rot=(0, 0, 0), span=2.33):
    return s.cord(
        name,
        ring((0, 0, 0), r, 19, "y", -span * 0.5 - pi * 0.5, span),
        thick,
        c,
        parent,
        loc=loc,
        rot=rot,
        tapers=[min(1, 0.12 + min(j, 19 - j) * 0.24) for j in range(20)],
    )


def rivet(s, name, loc, r, n, size, c, parent, rot=None, axis="y", angle=0, **kw):
    return [
        s.ball(name, pt, size, c, parent, rot, sides=12, **kw) for pt in ring(loc, r, n, axis, angle)[:-1]
    ]


def lamp(s, name, loc, r, c, parent):
    return s.ball(name, loc, r, c, parent, kind="light", shape=0.888)


def loaf(r, h, b=0.09, n=5, mid=7, waist=0):
    """A cylinder with a rolled shoulder and a slightly compressed foot."""
    b = min(b, h * 0.39, r * 0.53)
    prof = [(r * 0.09, 0.004), (r * 0.51, 0.002)]
    for i in range(n + 1):
        a = pi * 0.5 * i / n
        prof.append((r - b + b * sin(a), b * (1.0 - cos(a))))
    for j in range(1, mid):
        t = j / mid
        prof.append((r * (1 - waist * sin(t * pi)), b + (h - 2 * b) * t))
    for i in range(n + 1):
        a = pi * 0.5 * i / n
        prof.append((r - b + b * cos(a), h - b + b * sin(a)))
    prof.extend([(r * 0.49, h - 0.001), (r * 0.097, h - 0.003)])
    return prof


def cone(r, h, b=0.08):
    """Bell-shaped spire, rolled straight from a lump."""
    return [
        (r * x, h * z)
        for x, z in [
            (0.07, 0.019),
            (0.46, 0.005),
            (0.802, 0.001),
            (0.933, 0.008),
            (0.986, 0.019),
            (1, 0.043),
            (0.996, 0.062),
            (0.957, 0.085),
            (0.881, 0.121),
            (0.818, 0.167),
            (0.744, 0.222),
            (0.668, 0.285),
            (0.617, 0.327),
            (0.555, 0.391),
            (0.486, 0.467),
            (0.414, 0.547),
            (0.343, 0.632),
            (0.272, 0.723),
            (0.218, 0.792),
            (0.155, 0.871),
            (0.111, 0.932),
            (0.081, 0.974),
            (0.058, 0.995),
            (0.024, 1.0),
        ]
    ]
