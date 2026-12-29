"""Felt Stop Motion | small-scale wool, actual flyaways and hand-sewn geometry.
Coordinates are Z up, the camera typically looks along +Y. Builds with Blender Python only.
"""

import math
import random
import warnings
import zlib
from contextlib import contextmanager
from math import cos, pi, sin

import bmesh
import bpy
import numpy as np
from mathutils import Vector

warnings.filterwarnings("ignore", message=".*use_nodes.*", category=DeprecationWarning)
T = 2 * pi


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def rgb(c, gain=1):
    if not isinstance(c, str):
        return tuple(c[:3]) + (1.0,)
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(x * 2 for x in c)
    if len(c) != 6:
        raise ValueError("Expected hex sRGB, got " + c)
    v = [int(c[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(gain * (k / 12.92 if k < 0.04045 else ((k + 0.055) / 1.055) ** 2.4) for k in v) + (1.0,)


def tint(c, fac=1.0, lift=0.0):
    return tuple(max(0, x * fac + lift) for x in rgb(c)[:3]) + (1.0,)


def salt(name):
    return zlib.crc32(str(name).encode("utf-8")) & 0x7FFFFFFF


def rand(name):
    return random.Random(salt(name))


def ring(c, r, n=48, axis="z", a0=0.0, span=T):
    x, y, z = c
    u, v = (r, r) if isinstance(r, (float, int)) else r

    def at(a):
        ca, sa = u * cos(a), v * sin(a)
        if axis == "z":
            return (x + ca, y + sa, z)
        if axis == "x":
            return (x, y + ca, z + sa)
        return (x + ca, y, z + sa)

    return [at(a0 + span * i / n) for i in range(n + 1)]


def softened(points, n=2, cyclic=True, weight=0.215):
    pts = [Vector(p) for p in points]
    for _ in range(n):
        result = [] if cyclic else [pts[0]]
        for a, b in zip(pts, pts[1:] + ([pts[0]] if cyclic else [])):
            result.extend([a.lerp(b, weight), a.lerp(b, 1.0 - weight)])
        pts = result if cyclic else result + [pts[-1]]
    return [tuple(p) for p in pts]


def path_sample(points, spacing=0.12, closed=False):
    """Resample by length. Includes both ends, with a coincident pair at a closed seam."""
    pts = np.asarray(points, dtype=float)
    if closed and np.linalg.norm(pts[0] - pts[-1]) > 1e-6:
        pts = np.vstack([pts, pts[0]])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    if arc[-1] < 1e-7:
        return []
    t = np.linspace(0, arc[-1], max(2 if closed else 1, round(arc[-1] / spacing)) + 1)
    return [Vector(p) for p in np.stack([np.interp(t, arc, pts[:, i]) for i in range(3)], axis=-1)]


def star2(r, inner=0.53, count=5, tilt=0.0):
    return [
        (
            sin(tilt + pi * j / count) * r * (inner if j % 2 else 1),
            cos(tilt + pi * j / count) * r * (inner if j % 2 else 1),
        )
        for j in range(2 * count)
    ]


# Density is per unit area. Length and radius are world-space at scale 1.
NAP = {
    "pressed": (125, 0.047, 0.00185, 0.26),
    "wool": (270, 0.062, 0.00210, 0.39),
    "soft": (515, 0.075, 0.00225, 0.49),
    "down": (650, 0.102, 0.00215, 0.58),
    "rough": (320, 0.096, 0.00250, 0.42),
    "fleck": (62, 0.067, 0.00200, 0.36),
}


def _node(graph, t, loc, label="", **kwargs):
    n = graph.nodes.new("ShaderNode" + t)
    n.location = loc
    if label:
        n.label = label
    for inp, value in kwargs.items():
        if inp in n.inputs:
            n.inputs[inp].default_value = value
    return n


def _socket(n, key, v):
    if key in n.inputs:
        n.inputs[key].default_value = v


def _link(g, a, x, b, y):
    g.links.new(a.outputs[x], b.inputs[y])


def _ramp(g, x, y, rgb0, rgb1, pos=(0.18, 0.8)):
    n = _node(g, "ValToRGB", (x, y))
    n.color_ramp.elements[0].position = pos[0]
    n.color_ramp.elements[0].color = rgb0
    n.color_ramp.elements[1].position = pos[1]
    n.color_ramp.elements[1].color = rgb1
    return n


def material(color, kind="wool"):
    mat = bpy.data.materials.new(kind + " / " + str(color))
    mat.use_nodes = True
    mat.diffuse_color = rgb(color)
    G = mat.node_tree
    G.nodes.clear()
    bs = _node(G, "BsdfPrincipled", (450, 150), kind)
    out = _node(G, "OutputMaterial", (770, 150))
    _link(G, bs, "BSDF", out, "Surface")
    _socket(bs, "Base Color", rgb(color))
    if kind in ("eye", "brass", "plain", "glow", "back", "ceramic"):
        _socket(
            bs,
            "Roughness",
            {"eye": 0.23, "brass": 0.39, "glow": 0.78, "plain": 0.87, "ceramic": 0.42, "back": 1}[kind],
        )
        if kind == "eye":
            _socket(bs, "Coat Weight", 0.3)
        if kind == "brass":
            _socket(bs, "Metallic", 0.72)
        if kind in ("glow", "back"):
            _socket(bs, "Emission Color", rgb(color))
            _socket(bs, "Emission Strength", 1.45 if kind == "glow" else 0.27)
        return mat
    _socket(bs, "Specular IOR Level", 0.19)
    _socket(bs, "Diffuse Roughness", 0.66)
    _socket(bs, "Roughness", 0.93)
    _socket(bs, "Sheen Weight", 0.24 if kind != "fiber" else 0.11)
    _socket(bs, "Sheen Roughness", 0.78)
    _socket(bs, "Sheen Tint", tint(color, 0.64, 0.26))
    if kind == "fiber":
        h = _node(G, "HairInfo", (-310, 60), "Each tuft takes dye differently")
        ramp = _ramp(G, 0, 120, tint(color, 0.50, 0.001), tint(color, 1.42, 0.057), (0.10, 0.946))
        _link(G, h, "Random", ramp, "Fac")
        _link(G, ramp, "Color", bs, "Base Color")
        return mat
    tc = _node(G, "TexCoord", (-1080, 100), "Object coordinates follow the puppet")
    large = _node(
        G, "TexNoise", (-837, 315), "Felted tufts", Scale=5.1, Detail=3.75, Roughness=0.64, Distortion=0.19
    )
    small = _node(
        G, "TexNoise", (-837, 0), "Needle pits", Scale=66.0, Detail=2.8, Roughness=0.63, Distortion=0.39
    )
    for n in (large, small):
        _link(G, tc, "Object", n, "Vector")
    mix = _node(G, "MixRGB", (-553, 235), "Melange")
    mix.inputs[0].default_value = 0.60
    _link(G, large, 0, mix, 1)
    _link(G, small, 0, mix, 2)
    ramp = _ramp(G, -298, 280, tint(color, 0.55), tint(color, 1.28, 0.005), (0.286, 0.716))
    _link(G, mix, 0, ramp, "Fac")
    _link(G, ramp, "Color", bs, "Base Color")
    bump = _node(G, "Bump", (-281, -157), "Combed planes", Strength=0.28, Distance=0.031)
    _link(G, large, 0, bump, "Height")
    fleck = _node(
        G, "Bump", (36, -157), "Short lint", Strength=0.49 if kind != "floss" else 0.25, Distance=0.012
    )
    _link(G, small, 0, fleck, "Height")
    _link(G, bump, "Normal", fleck, "Normal")
    _link(G, fleck, "Normal", bs, "Normal")
    if kind == "floss":
        _socket(bs, "Sheen Weight", 0.38)
        _socket(bs, "Roughness", 0.74)
    return mat


class Studio:
    def __init__(self, seed=17, density=1, detail=1, cap=160000, loose=1.0, motions=84):
        self.scene = bpy.context.scene
        self.col = self.scene.collection
        self.seed = int(seed)
        self.density = density
        self.detail = detail
        self.cap = cap
        self.loose = loose
        self.motions = motions
        self.mat_cache = {}
        self.tracked = {}
        self.hairs = 0
        self.stitch_count = 0
        self.sew = True
        self.plain_felt = False
        self.frames = []
        self.camera_object = None

    @contextmanager
    def layer(self, name):
        old = self.col
        c = bpy.data.collections.new(name)
        old.children.link(c)
        self.col = c
        try:
            yield c
        finally:
            self.col = old

    def mat(self, c, kind="wool"):
        if isinstance(c, bpy.types.Material):
            return c
        if self.plain_felt and kind == "wool":
            kind = "plain"
        key = (c, kind)
        if key not in self.mat_cache:
            self.mat_cache[key] = material(c, kind)
        return self.mat_cache[key]

    def obj(self, name, data, loc=(0, 0, 0), parent=None, rot=None):
        o = bpy.data.objects.new(name, data)
        self.col.objects.link(o)
        if parent is not None:
            o.parent = parent
        o.location = loc
        if rot is not None:
            o.rotation_euler = rot
        return o

    def group(self, name, loc=(0, 0, 0), parent=None, rot=None):
        o = self.obj(name, None, loc, parent, rot)
        o.empty_display_type = "PLAIN_AXES"
        o.empty_display_size = 0.18
        return o

    def track(self, o, *channels):
        """Register transforms that change during a pose. One set of keys per held pose."""
        if not channels:
            channels = ("location", "rotation_euler", "scale")
        if o not in self.tracked:
            self.tracked[o] = set()
        self.tracked[o].update(channels)
        return o

    def add_fuzz(self, o, c, style="wool", mult=1.0, length=1.0, seed=None, selector=None):
        if not style or self.density * mult <= 0:
            return
        count, span, radius, height = NAP[style] if isinstance(style, str) else style
        mesh = o.data
        mesh.calc_loop_triangles()
        nv = len(mesh.vertices)
        nt = len(mesh.loop_triangles)
        if not nt:
            return
        v = np.empty(nv * 3, np.float32)
        norm = np.empty_like(v)
        mesh.vertices.foreach_get("co", v)
        mesh.vertices.foreach_get("normal", norm)
        v = v.reshape(-1, 3)
        norm = norm.reshape(-1, 3)
        idx = np.empty(nt * 3, np.int32)
        mesh.loop_triangles.foreach_get("vertices", idx)
        idx = idx.reshape(-1, 3)
        tri = v[idx]
        cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        area = 0.5 * np.linalg.norm(cross, axis=1).astype(np.float64)
        if selector is not None:
            area *= selector(tri.mean(axis=1), cross)
        surface = area.sum()
        N = min(self.cap, round(surface * count * self.density * mult))
        if N < 2:
            return
        key = self.seed + salt(o.name) if seed is None else seed
        rg = np.random.default_rng(key)
        wi = rg.choice(nt, N, p=area / surface)
        uv = rg.random((N, 2)).astype(np.float32)
        uv = np.where(uv.sum(axis=1, keepdims=True) > 1, 1 - uv, uv)
        bary = np.column_stack([1 - uv.sum(axis=1), uv])[:, :, None]
        base = (bary * tri[wi]).sum(axis=1)

        def unit(vec):
            return vec / np.maximum(np.linalg.norm(vec, axis=1, keepdims=True), 1e-7)

        n = unit((bary * norm[idx[wi]]).sum(axis=1))
        wind = rg.standard_normal((N, 3)).astype(np.float32)
        t = unit(np.cross(n, wind))
        b = np.cross(n, t)

        def uni():
            return rg.random((N, 1), dtype=np.float32)

        free = uni() < 0.083 * self.loose
        ln = (0.48 + uni() ** 1.7 * 1.16) * span * length * np.where(free, 1.54, 1.0)
        ht = ln * height * (0.49 + uni() * 0.92) * np.where(free, 1.35, 1.0)
        rt = radius * length * (0.69 + uni() * 0.69)
        curl = (uni() - 0.5) * ln * 0.68
        # Four control points. Most fibres turn back into the bat, rare tips remain raised.
        co = np.empty((N, 4, 3), np.float32)
        co[:, 0] = base - n * (rt * 1.32)
        co[:, 1] = base + t * (ln * 0.16) + n * (ht * 0.7) + b * curl * 0.5
        co[:, 2] = base + t * (ln * 0.55) + n * ht + b * curl
        co[:, 3] = (
            base
            + t * ln
            + n * ht * np.where(free, 1.22, uni() * 0.52 - 0.07)
            + b * (curl * (0.4 + uni()) + ln * (uni() - 0.5) * 0.35)
        )
        rad = (rt * np.array([0.82, 1.0, 0.72, 0.09], np.float32)).astype(np.float32)
        data = bpy.data.hair_curves.new(o.name + " / nap")
        data.add_curves([4] * N)
        data.attributes["position"].data.foreach_set("vector", co.ravel())
        a = data.attributes.get("radius")
        if a is None:
            a = data.attributes.new("radius", "FLOAT", "POINT")
        a.data.foreach_set("value", rad.ravel())
        data.materials.append(self.mat(c, "fiber"))
        tuft = self.obj(o.name + " / nap", data, parent=o)
        self.hairs += N
        return tuft

    def mesh(
        self,
        name,
        vs,
        fs,
        loc,
        c,
        parent=None,
        rot=None,
        fuzz="wool",
        density=1.0,
        length=1.0,
        kind="wool",
        selector=None,
        smooth=True,
    ):
        m = bpy.data.meshes.new(name)
        m.from_pydata(vs, [], fs)
        m.update()
        m.materials.append(self.mat(c, kind))
        if smooth:
            m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), dtype=bool))
        o = self.obj(name, m, loc, parent, rot)
        if fuzz:
            self.add_fuzz(o, c, fuzz, mult=density, length=length, selector=selector)
        return o

    def lathe(
        self,
        name,
        loc,
        profile,
        c,
        parent=None,
        rot=None,
        sides=48,
        wobble=0.012,
        ell=1.0,
        lean=0.0,
        twist=0.0,
        **opts,
    ):
        """Turn a bottom-to-top (radius,z) profile. End caps are closed automatically."""
        n = max(12, round(sides * self.detail))
        vs = []
        fs = []
        phase = (salt(name) % 233) / 37.0
        z0 = profile[0][1]
        z1 = profile[-1][1]
        sz = max(z1 - z0, 1.0e-4)
        for j, (r, z) in enumerate(profile):
            frac = (z - z0) / sz
            for i in range(n):
                a = i * T / n + twist * frac
                w = (
                    0.52 * sin(3 * a + phase + 0.51 * z)
                    + 0.35 * cos(6 * a - 2.5 * z)
                    + 0.23 * sin(9 * a + phase - 6 * z)
                )
                f = r * (1 + wobble * w)
                zz = z + r * wobble * (0.64 * cos(3 * a - phase + z * 1.87) + 0.22 * sin(6 * a - 3 * z))
                vs.append((cos(a) * f + lean * frac, sin(a) * f * ell, zz))
                if j:
                    b = (j - 1) * n
                    t = b + n
                    ii = (i + 1) % n
                    fs.append((b + i, b + ii, t + ii, t + i))
        fs.append(tuple(reversed(range(n))))
        fs.append(tuple(range(len(vs) - n, len(vs))))
        return self.mesh(name, vs, fs, loc, c, parent, rot, **opts)

    def puff(
        self,
        name,
        loc,
        r,
        c,
        parent=None,
        rot=None,
        shape=1.0,
        wobble=0.022,
        taper=0.0,
        sides=None,
        bend=0.0,
        **opts,
    ):
        """Squashed ball or pear with unequal, softly compressed ends. shape<1 is boxier."""
        if isinstance(r, (float, int)):
            r = (r, r, r)
        sx, sy, sz = r
        sides = sides or (48 if max(r) > 0.69 else 32 if max(r) > 0.15 else 22)
        m = max(9, round(0.58 * sides * self.detail))
        profile = []
        for j in range(2 * m + 1):
            a = pi * ((j + 0.039) / (2 * m + 0.078) - 0.5)
            z = sin(a)
            profile.append((sx * cos(a) ** shape * (1 - taper * z), sz * math.copysign(abs(z) ** shape, z)))
        return self.lathe(name, loc, profile, c, parent, rot, sides, wobble, sy / sx, bend, **opts)

    def block(self, name, loc, half, c, parent=None, rot=None, bevel=0.08, **opts):
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=2.0)
        bmesh.ops.scale(b, vec=half, verts=list(b.verts))
        if bevel:
            bmesh.ops.bevel(
                b,
                geom=list(b.edges),
                offset=min(bevel, min(half) * 0.96),
                segments=max(3, round(5 * self.detail)),
                profile=0.5,
                affect="EDGES",
            )
        b.verts.index_update()
        vs = [tuple(v.co) for v in b.verts]
        fs = [tuple(v.index for v in f.verts) for f in b.faces]
        b.free()
        return self.mesh(name, vs, fs, loc, c, parent, rot, **opts)

    def patch(
        self, name, loc, border, depth, c, parent=None, rot=None, soften=1, dome=0.26, bevel=0.08, **opts
    ):
        """Padded applique in XZ facing -Y. Use a simple outline with its centre inside."""
        pts = softened(border, n=soften) if soften else list(border)
        if sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
            pts.reverse()
        n = len(pts)
        vs = [(0, -depth * (0.5 + dome), 0)]
        fs = []
        for k, t in enumerate(
            [
                (0.29, -0.5 - 0.92 * dome),
                (0.61, -0.5 - 0.63 * dome),
                (0.84, -0.5 - 0.29 * dome),
                (1 - bevel, -0.5),
                (1 - bevel * 0.26, -0.39),
                (1, -0.15),
                (1, 0.25),
                (1 - bevel * 0.45, 0.413),
                (1 - bevel, 0.5),
            ]
        ):
            for i, (x, z) in enumerate(pts):
                vs.append((t[0] * x, t[1] * depth, t[0] * z))
                ii = (i + 1) % n
                if k == 0:
                    fs.append((0, 1 + i, 1 + ii))
                else:
                    j = 1 + k * n
                    fs.append((j - n + i, j + i, j + ii, j - n + ii))
        j = len(vs)
        vs.append((0, depth * 0.5, 0))
        for i in range(n):
            fs.append((j, j - n + (i + 1) % n, j - n + i))
        return self.mesh(name, vs, fs, loc, c, parent, rot, **opts)

    def sweep(
        self, name, spine, radii, c, parent=None, sides=24, steps=5, flatten=1.0, wobble=0.021, **opts
    ):
        """Bend a padded form along a centreline. Radii are measured normal to that line."""
        if len(spine) != len(radii) or len(spine) < 2:
            raise ValueError("Provide a radius at each of two or more points.")
        if min(radii) < 0:
            raise ValueError("Radius cannot be negative.")
        ctrl = [Vector((*pt, r)) for pt, r in zip(spine, radii)]
        path = []
        for i in range(len(spine) - 1):
            a, b, c0, d = ctrl[max(0, i - 1)], ctrl[i], ctrl[i + 1], ctrl[min(i + 2, len(spine) - 1)]
            for j in range(steps):
                t = j / steps
                path.append(
                    (
                        2 * b
                        + (-a + c0) * t
                        + (2 * a - 5 * b + 4 * c0 - d) * t * t
                        + (-a + 3 * b - 3 * c0 + d) * t * t * t
                    )
                    * 0.5
                )
        path.append(ctrl[-1])
        vs = []
        fs = []
        n = max(9, round(sides * self.detail))
        side = None
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).xyz.normalized()
            if side is None or abs(t.dot(side)) > 0.9995:
                side = Vector((0, 0, 1)) if abs(t.z) < 0.96 else Vector((1, 0, 0))
            side = (side - t * side.dot(t)).normalized()
            up = t.cross(side)
            r = max(0.0009, p.w)
            for j in range(n):
                u = j * T / n
                q = r * (1 + wobble * (0.42 * sin(3 * u + i * 0.57) + 0.68 * cos(5 * u - i * 0.246)))
                vs.append(tuple(p.xyz + (cos(u) * side + flatten * sin(u) * up) * q))
                if i:
                    ii = (j + 1) % n
                    pre = (i - 1) * n
                    now = i * n
                    fs.append((pre + j, pre + ii, now + ii, now + j))
        fs.extend([tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))])
        return self.mesh(name, vs, fs, (0, 0, 0), c, parent, **opts)

    def cords(
        self,
        name,
        paths,
        r,
        c,
        parent=None,
        kind="floss",
        cyclic=False,
        roundness=2,
        precision=0,
        tapers=None,
        loc=(0, 0, 0),
        rot=None,
    ):
        """All paths share one material. Use many splines to keep large stitch fields inexpensive."""
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = r
        cu.bevel_resolution = roundness
        cu.resolution_u = max(1, precision)
        cu.use_fill_caps = True
        cu.materials.append(self.mat(c, kind))
        for pts in paths:
            if len(pts) < 2:
                continue
            pts = list(pts)
            if cyclic and (Vector(pts[0]) - Vector(pts[-1])).length < 1.0e-6:
                pts = pts[:-1]
            sp = cu.splines.new("NURBS" if precision and len(pts) > 2 else "POLY")
            sp.points.add(len(pts) - 1)
            a = np.ones((len(pts), 4), np.float32)
            a[:, :3] = pts
            sp.points.foreach_set("co", a.ravel())
            sp.use_cyclic_u = cyclic
            if sp.type == "NURBS":
                sp.order_u = min(4, len(pts))
                sp.use_endpoint_u = not cyclic
            if tapers is not None:
                for i, k in enumerate(tapers):
                    sp.points[i].radius = k
        return self.obj(name, cu, loc, parent, rot)

    def cord(self, name, points, r, c, parent=None, **opts):
        return self.cords(name, [points], r, c, parent, **opts)

    def stitch(
        self,
        name,
        points,
        c,
        parent=None,
        step=0.114,
        r=0.014,
        normal=(0, -1, 0),
        closed=False,
        cover=0.68,
        loop=0.0,
        jitter=0.058,
        kind="floss",
    ):
        """Short sewn arcs. normal may be a tuple or a position->vector function."""
        if not self.sew:
            return None
        gen = rand(name + str(self.seed))
        pts = path_sample(points, step, closed)
        paths = []
        for a, b in zip(pts, pts[1:]):
            d = b - a
            v = (a + b) * 0.5
            n = Vector(normal(v) if callable(normal) else normal).normalized()
            side = n.cross(d.normalized())
            h = (cover + gen.uniform(-jitter, jitter)) * 0.5
            v += side * gen.uniform(-jitter, jitter) * step * 0.4
            q0 = v - d * h
            q1 = v + d * h
            p = [
                q0 - n * r * 0.72,
                q0.lerp(q1, 0.18) + n * r * 0.76,
                v + n * (1.02 * r),
                q0.lerp(q1, 0.82) + n * r * 0.83,
                q1 - n * r * 0.77,
            ]
            paths.append(p)
            if loop:
                paths.append(
                    [
                        q0 - n * r,
                        q0 + n * r * 0.45,
                        q0 + side * (loop * 0.44) + n * r * 1.65,
                        q0 + side * loop + n * r * 0.25,
                        q0 + side * loop - n * r * 1.2,
                    ]
                )
        self.stitch_count += len(paths)
        if paths:
            return self.cords(name, paths, r, c, parent, kind=kind, precision=2, roundness=1)

    def area(self, name, loc, target, energy, size, hexcolor, rect=None):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.color = rgb(hexcolor)[:3]
        data.shape = "DISK" if rect is None else "RECTANGLE"
        data.size = size
        if rect is not None:
            data.size_y = rect
        light = self.obj(name, data, loc)
        look(light, target)
        return light

    def studio_light(self, scale=1, at=(0, 0, 1.7), power=1.0, bg="#d8e6ff", bounce=0.32):
        w = self.scene.world
        if not w:
            w = bpy.data.worlds.new("Backdrop")
            self.scene.world = w
        w.use_nodes = True
        node = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND")
        node.inputs[0].default_value = rgb(bg)
        node.inputs[1].default_value = bounce

        def light(n, xyz, e, size, c):
            pos = Vector(at) + Vector(xyz) * scale
            return self.area(n, pos, at, e * scale * scale * power, size * scale, c)

        return [
            light("Window | key", (-6, -6.3, 8), 1230, 6.2, "#ffe4c7"),
            light("Muslin | fill", (6.6, -5.4, 4.4), 724, 6.4, "#ddeaff"),
            light("Lint | kicker", (2.9, 3.8, 6.9), 1610, 4.6, "#fff1ce"),
        ]

    def camera(self, loc, target, lens=55, focus=None, fstop=1.7, ortho=None):
        cam = bpy.data.cameras.new("Macro")
        o = self.obj("Camera", cam, loc)
        self.scene.camera = o
        self.camera_object = o
        cam.lens = lens
        cam.clip_start = 0.03
        cam.clip_end = 350
        cam.sensor_fit = "HORIZONTAL"
        cam.sensor_width = 36
        if ortho:
            cam.type = "ORTHO"
            cam.ortho_scale = ortho
        look(o, target)
        cam.dof.use_dof = bool(fstop)
        if fstop:
            cam.dof.aperture_fstop = fstop
            cam.dof.aperture_blades = 9
            if isinstance(focus, bpy.types.Object):
                cam.dof.focus_object = focus
            else:
                pos = Vector(focus if focus is not None else target)
                cam.dof.focus_distance = abs(
                    (pos - Vector(loc)).dot((Vector(target) - Vector(loc)).normalized())
                )
        return o


def look(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o
