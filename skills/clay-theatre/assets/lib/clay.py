"""Clay Theatre • Studio primitives in Blender. Z is up, a front face points to -Y."""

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


def prints(seed=220):
    """Compute a seamless relief map of overlapping elliptical finger pads.
    Values are a height field in data space. It is packed into the .blend.
    """
    N = 1536
    rng = np.random.default_rng(seed)
    buf = np.zeros((N, N), dtype=np.float32)
    lo = 6
    for row in range(lo):
        for col in range(lo):
            u = rng.uniform
            scale = u(0.81, 1.2) * N / lo * 0.5
            x0 = int((col + 0.5 + u(-0.26, 0.26)) * N / lo)
            y0 = int((row + 0.5 + u(-0.24, 0.24)) * N / lo)
            cap = int(1.65 * scale)
            pick = np.arange(-cap, cap + 1)
            x, y = np.meshgrid(pick / scale, pick / scale)
            a = u(0, T)
            s = (cos(a) * x + sin(a) * y) / u(0.73, 1.05)
            t = (-sin(a) * x + cos(a) * y) / u(1.01, 1.39)
            rad = np.hypot(s, t)
            pad = np.clip((1 - rad) * 2.25, 0, 1)
            pad = pad * pad * (3.0 - 2 * pad)
            d = t + u(-0.71, 0.54) + 0.113 * np.sin(3.12 * s + 1.29 * t) + u(-0.094, 0.094) * s * t
            f = s + u(-0.4, 0.4) + 0.23 * np.sin(2.43 * d + a) + 0.059 * np.cos(3.79 * s - 1.91 * t)
            r = np.hypot(f, d * (0.66 + 0.12 * np.tanh(f * 3)))
            core = np.clip(r * 11, 0, 1)
            steps = u(7.35, 10.21) * scale / 125.0
            lines = T * steps * (
                r + 0.031 * np.sin(4.52 * d + 3.28 * f + a) + 0.0065 * np.sin(17 * f + 10 * t)
            ) + 0.24 * np.sin(15 * t + 3 * s)
            wave = (np.sin(lines) - 0.229 * np.cos(lines * 2)) * 0.5
            mask = 0.55 + 0.21 * np.sin(5.0 * s + 2 * d - a) + 0.15 * np.cos(7.88 * t - 3.17 * s)
            fold = (wave * core * mask * 0.734 - 0.118 * (1 - rad * rad)) * pad * u(0.49, 1.07)
            buf[np.ix_((pick + y0) % N, (pick + x0) % N)] += fold
    # Tiny pocks, a few crescent nicks left by the cutting wire.
    for _ in range(1250):
        x0, y0 = rng.integers(0, N, 2)
        rr = rng.uniform(0.56, 3.17)
        p = np.arange(-6, 7)
        x, y = np.meshgrid(p / rr, p / rr)
        dd = np.hypot(x, y)
        buf[np.ix_((p + y0) % N, (p + x0) % N)] += (
            -np.exp(-(dd**2) * 1.9) * 0.31 + 0.052 * np.exp(-((dd - 1) ** 2) * 8)
        ) * rng.uniform(0.39, 1)
    h = np.clip(buf + 0.5, 0.01, 0.99)
    img = bpy.data.images.new(
        "Ridge impressions · height", width=N, height=N, alpha=False, float_buffer=False
    )
    img.colorspace_settings.name = "Non-Color"
    rgba = np.ones((N, N, 4), np.float32)
    rgba[:, :, :3] = h[:, :, None]
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    return img


def material(st, color, kind="clay"):
    """Mineral speckles, broad planes and partly polished ridges, in that order."""
    mat = bpy.data.materials.new(kind + " · " + str(color))
    mat.use_nodes = True
    mat.diffuse_color = rgb(color)
    G = mat.node_tree
    G.nodes.clear()
    bs = _node(G, "BsdfPrincipled", (720, 238), kind)
    out = _node(G, "OutputMaterial", (1020, 240))
    _link(G, bs, 0, out, 0)
    _socket(bs, "Base Color", rgb(color))
    rough = {
        "foil": 0.371,
        "glaze": 0.294,
        "enamel": 0.22,
        "light": 0.342,
        "spark": 0.38,
        "wood": 0.51,
        "stage": 0.79,
        "paste": 0.676,
    }.get(kind, 0.528)
    _socket(bs, "Roughness", rough)
    _socket(bs, "Specular IOR Level", 0.51 if kind in ("glaze", "enamel", "foil") else 0.301)
    _socket(bs, "Diffuse Roughness", 0.36)
    if kind == "foil":
        _socket(bs, "Metallic", 0.317)
    if kind in ("enamel", "glaze"):
        _socket(bs, "Coat Weight", 0.33 if kind == "enamel" else 0.149)
        _socket(bs, "Coat Roughness", 0.211)
    if kind in ("light", "spark", "sky"):
        _socket(bs, "Emission Color", rgb(color))
        _socket(bs, "Emission Strength", 0.14 if kind == "light" else 0.42)
        st.practical.append((bs.inputs["Emission Strength"], kind))
    if kind in ("plain", "stage", "enamel", "sky") or st.grain == 0:
        return mat
    if kind in ("clay", "paste", "fixed"):
        _socket(bs, "Subsurface Weight", 0.036)
        _socket(bs, "Subsurface Scale", 0.075)
        _socket(bs, "Subsurface Radius", (0.57, 0.312, 0.18))
    tc = _node(G, "TexCoord", (-1490, 431), "Tool coordinates")
    info = _node(G, "ObjectInfo", (-1487, -42), "Rotate through different marks")
    off = _node(G, "VectorMath", (-1272, 240), "Placement")
    off.operation = "SCALE"
    off.inputs[0].default_value = (3.48, 5.32, 9.73)
    _link(G, info, "Random", off, "Scale")
    ref = _node(G, "VectorMath", (-1040, 426), "Clay coordinates")
    ref.operation = "ADD"
    if kind == "fixed":
        attr = _node(G, "Attribute", (-1490, 764), "Remember the surface before shaping")
        attr.attribute_name = "Press map"
        _link(G, attr, "Vector", ref, 0)
    else:
        _link(G, tc, "Object", ref, 0)
    _link(G, off, 0, ref, 1)
    coarse = _node(
        G,
        "TexNoise",
        (-818, 603),
        "Pressure and pigment",
        Scale=3.38,
        Detail=3.1,
        Roughness=0.537,
        Distortion=0.327,
    )
    fine = _node(
        G, "TexNoise", (-818, 314), "Chamotte", Scale=72.81, Detail=2.62, Roughness=0.658, Distortion=0.327
    )
    for n in (coarse, fine):
        _link(G, ref, 0, n, "Vector")
    val = _node(G, "MixRGB", (-521, 556), "Mixed clays")
    val.inputs[0].default_value = 0.356
    _link(G, coarse, 0, val, 1)
    _link(G, fine, 0, val, 2)
    ramp = _ramp(G, -257, 550, tint(color, 0.774), tint(color, 1.122, 0.004), (0.235, 0.746))
    _link(G, val, 0, ramp, "Fac")
    _link(G, ramp, 0, bs, "Base Color")
    if kind == "wood":
        wave = _node(G, "TexWave", (-519, 881), "Lathed maple", Scale=4.5, Distortion=5.81, Detail=4.37)
        wave.wave_type = "BANDS"
        wave.bands_direction = "X"
        _link(G, ref, 0, wave, "Vector")
        _link(G, wave, 0, val, 2)
    touch = {"foil": 0.45, "glaze": 0.31, "wood": 0.053, "spark": 0.34, "light": 0.4, "paste": 0.75}.get(
        kind, 1.0
    )
    mult = st.grain * touch
    mid = _node(G, "Bump", (-245, 245), "Thumb planes", Strength=0.393, Distance=0.048 * mult)
    _link(G, coarse, 0, mid, "Height")
    if st.imprint is None:
        st.imprint = prints()
    v = _node(G, "VectorMath", (-821, -126), "Pitch · 4.8 cm tile")
    v.operation = "SCALE"
    v.inputs["Scale"].default_value = 1 / 4.8
    _link(G, ref, 0, v, 0)
    stamp = _node(G, "TexImage", (-579, -141), "Loops, whorls and pores")
    stamp.image = st.imprint
    stamp.interpolation = "Cubic"
    stamp.projection = "BOX"
    stamp.projection_blend = 0.28
    stamp.extension = "REPEAT"
    _link(G, v, 0, stamp, "Vector")
    ridge = _node(G, "Bump", (14, 118), "Pressed fingerprint", Strength=0.455, Distance=0.027 * mult)
    _link(G, stamp, 0, ridge, "Height")
    _link(G, mid, "Normal", ridge, "Normal")
    grit = _node(G, "Bump", (240, 172), "Broken surface", Strength=0.355, Distance=0.0063 * mult)
    _link(G, fine, 0, grit, "Height")
    _link(G, ridge, "Normal", grit, "Normal")
    _link(G, grit, 0, bs, "Normal")
    polish = _node(G, "MapRange", (225, -210), "Slightly burnish each ridge")
    polish.inputs["From Min"].default_value = 0.19
    polish.inputs["From Max"].default_value = 0.81
    polish.inputs["To Min"].default_value = rough + 0.076 * touch
    polish.inputs["To Max"].default_value = rough - 0.059 * touch
    _link(G, stamp, 0, polish, "Value")
    _link(G, polish, 0, bs, "Roughness")
    return mat


class Studio:
    def __init__(self, seed=37, detail=1, motions=1, grain=1.0):
        self.scene = bpy.context.scene
        self.col = self.scene.collection
        self.seed = int(seed)
        self.detail = detail
        self.motions = motions
        self.mat_cache = {}
        self.tracked = {}
        self.camera_object = None
        self.grain = grain
        self.imprint = None
        self.notes = []
        self.events = []
        self.deforms = 0
        self.practical = []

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

    def mat(self, c, kind="clay"):
        if isinstance(c, bpy.types.Material):
            return c
        if self.grain == 0 and kind == "clay":
            kind = "plain"
        key = (c, kind)
        if key not in self.mat_cache:
            self.mat_cache[key] = material(self, c, kind)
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

    def mesh(
        self,
        name,
        vs,
        fs,
        loc,
        c,
        parent=None,
        rot=None,
        kind="clay",
        smooth=True,
    ):
        m = bpy.data.meshes.new(name)
        m.from_pydata(vs, [], fs)
        m.update()
        m.materials.append(self.mat(c, kind))
        if smooth:
            m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), dtype=bool))
        o = self.obj(name, m, loc, parent, rot)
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
        phase = (salt(name + str(len(bpy.data.meshes))) % 233) / 37.0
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

    def ball(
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
        """Knead a pellet. Half-sizes, taper and bend alter the top independently."""
        if isinstance(r, (float, int)):
            r = (r, r, r)
        sx, sy, sz = r
        sides = sides or (54 if max(r) > 0.75 else 32 if max(r) > 0.31 else 20 if max(r) > 0.108 else 13)
        m = max(5, round(0.372 * sides * self.detail))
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
        """Cut a soft-edged clay tile in XZ facing -Y. Use a simple outline with its centre inside."""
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
        """Bend a coil of varying section along a centreline. Radii are measured normal to that line."""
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
        kind="clay",
        cyclic=False,
        roundness=2,
        precision=0,
        tapers=None,
        loc=(0, 0, 0),
        rot=None,
    ):
        """All paths share one material. Use many splines to keep large slip lines inexpensive."""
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

    def cue(self, fn):
        self.events.append(fn)
        return fn

    def pose(self, i):
        for fn in self.events:
            fn(i)

    def mark(self, i, title):
        self.scene.timeline_markers.new(title, frame=1 + round(i * self.opt.hold))

    def add_light(self, name, pt, power, color, radius=0.15, parent=None):
        data = bpy.data.lights.new(name, "POINT")
        data.energy = power
        data.shadow_soft_size = radius
        data.color = rgb(color)[:3]
        return self.obj(name, data, pt, parent)

    def tablet(
        self,
        name,
        loc,
        r,
        h,
        color,
        parent=None,
        edge=0.09,
        ell=1.0,
        rot=None,
        wobble=0.017,
        sides=44,
        **opts,
    ):
        w = min(edge, h * 0.475, r * 0.65)
        profile = [(r - w + 0.002, 0)]
        for j in range(1, 6):
            a = pi * 0.5 * j / 5
            profile.append((r - w + w * sin(a), w * (1 - cos(a))))
        profile.append((r, h * 0.5))
        for j in range(6):
            a = pi * 0.5 * j / 5
            profile.append((r - w + w * cos(a), h - w + w * sin(a)))
        return self.lathe(name, loc, profile, color, parent, rot, sides, wobble, ell, **opts)

    def loop(self, name, loc, r, radius, color, parent=None, rot=None, axis="z", n=52, **kwargs):
        return self.cord(
            name,
            ring((0, 0, 0), r, n, axis),
            radius,
            color,
            parent,
            cyclic=True,
            loc=loc,
            rot=rot,
            **kwargs,
        )

    def roller(self, name, a, b, r, color, parent=None, **kwargs):
        vec = Vector(b) - Vector(a)
        o = self.tablet(name, a, r, vec.length, color, parent, edge=r * 0.67, **kwargs)
        o.rotation_euler = vec.to_track_quat("Z", "Y").to_euler()
        return o


def look(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o
