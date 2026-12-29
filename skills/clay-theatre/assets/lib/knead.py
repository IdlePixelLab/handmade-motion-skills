"""Hand kneading in three dimensions. All time values are zero-based pose numbers."""

from math import sin, exp, pi
import numpy as np
from mathutils import Vector
from clay import smooth, lerp, clamp, T, rand


def pulse(t, hit, down=2.4, up=3.2):
    return smooth(hit - down, hit, t) * (1 - smooth(hit, hit + up, t))


def damp(t, a, b, release=0.108):
    """Small tool release with a lasting change of shape."""
    if t <= b:
        return smooth(a, b, t)
    p = (t - b) / (b - a)
    return 1 + release * sin(6.64 * p) * exp(-5.7 * p)


def between(x, y, u):
    return Vector(x).lerp(Vector(y), u)


def arc(x, y, u, h):
    return between(x, y, u) + Vector((0, 0, 4 * u * (1 - u) * h))


def grow(s, o, a, b, press=0.159, foot=0, twist=0.0, lean=0.0, wide=0.45, release=0.134):
    """Lift a group about its own base. Place the origin at a joint or seam."""
    home = o.location.copy()
    sz = o.scale.copy()
    rot = o.rotation_euler.copy()
    s.track(o, "scale")
    if foot:
        s.track(o, "location")
    if twist or lean:
        s.track(o, "rotation_euler")

    @s.cue
    def action(i):
        t = smooth(a, b, i)
        u = damp(i, a, b, release)
        thick = clamp(t * 3.4)
        r = 0.0003 + (0.9997 - wide) * thick + wide * t + press * sin(t * pi) - 0.38 * (u - t)
        o.scale = (sz.x * r, sz.y * r, sz.z * (0.0003 + 0.9997 * u))
        if foot:
            o.location = home + Vector((0, 0, -foot * (1 - t)))
        if twist or lean:
            o.rotation_euler = (rot.x, rot.y + lean * (1 - u), rot.z + twist * (1 - u))

    return o


def peg(s, o, a, b, from_offset=(0, 0, 0), twist=0.0, spread=0.32, vertical=False, release=0.15):
    """Apply an ornament with a short squeeze normal to its face."""
    p = o.location.copy()
    r = o.rotation_euler.copy()
    scale = o.scale.copy()
    dist = Vector(from_offset)
    s.track(o, "scale")
    if dist.length:
        s.track(o, "location")
    if twist:
        s.track(o, "rotation_euler")

    @s.cue
    def action(i):
        t = smooth(a, b, i)
        u = damp(i, a, b, release)
        f = 0.0002 + 0.9998 * u
        x = f * (1 + spread * sin(t * pi) * 0.18)
        q = f * (1 + spread * sin(t * pi))
        o.scale = (x * scale.x, (x if vertical else q) * scale.y, (q if vertical else x) * scale.z)
        if dist.length:
            o.location = p + dist * (1 - u)
        if twist:
            o.rotation_euler = (r.x, r.y + twist * (1 - u), r.z)

    return o


def flow(s, o, a, b):
    """Reveal the true section behind an extruder. Use with a single open cord."""
    v = o.data
    s.track(v, "bevel_factor_end")
    s.track(o, "scale")
    size = o.scale.copy()

    @s.cue
    def action(i):
        t = smooth(a, b, i)
        v.bevel_factor_end = max(0.0001, t)
        u = 0.0001 + 0.9999 * smooth(a - 0.04, a + 0.76, i)
        o.scale = size * u

    return o


def bead(s, name, loc, rad, c, root, a, b, delta=(0, 0, 0.4), height=0.4, **kw):
    o = s.ball(name, loc, rad, c, root, **kw)
    throw(s, o, a, b, delta, height)
    return o


def throw(s, o, a, b, offset=(0, 0, 0.4), height=0.35, angle=0.0, smash=0.23, lead=0.36):
    """Toss a small part, plant its base, and squash it briefly against the table."""
    x = o.location.copy()
    v = o.scale.copy()
    r = o.rotation_euler.copy()
    frm = x + Vector(offset)
    s.track(o)

    @s.cue
    def action(i):
        t = smooth(a, b, i)
        z = pulse(i, b, 0.874, 2.31)
        m = 0.00016 + 0.99984 * smooth(0, lead, t)
        p = arc(frm, x, t, height)
        o.location = p
        o.rotation_euler = (r.x, r.y + angle * (1 - t), r.z)
        o.scale = (
            v.x * m * (1 + smash * 0.59 * z),
            v.y * m * (1 + smash * 0.59 * z),
            v.z * m * (1 - smash * z),
        )

    return o


def profile_volume(obj):
    """Return vertex buffer and volume evaluator for a closed mesh."""
    n = len(obj.data.vertices)
    a = np.empty((n, 3), np.float32)
    obj.data.vertices.foreach_get("co", a.ravel())
    tri = obj.data.loop_triangles
    faces = np.empty((len(tri), 3), np.int32)
    tri.foreach_get("vertices", faces.ravel())

    def mass(pts):
        x, y, z = (pts[f] for f in faces.T)
        return abs(float(np.einsum("ij,ij->", x, np.cross(y, z)))) / 6

    return a.astype(float), mass


def rest_map(o, pts):
    prop = o.data.attributes.get("Press map") or o.data.attributes.new("Press map", "FLOAT_VECTOR", "POINT")
    prop.data.foreach_set("vector", np.ascontiguousarray(pts, dtype=np.float32).ravel())


def mould(s, o, stations, mass=None, keep=True):
    """Pose a closed lump using absolute stations (first/last may be custom sculpts).
    Station weights use local cubic volume, keeping changes continuous between keys.
    Scaling about Z=0 preserves the point of contact at a flat foot.
    """
    if len(stations) < 2 or any(a[0] >= b[0] for a, b in zip(stations, stations[1:])):
        raise ValueError("Need at least two strictly increasing sculpt times")
    s.deforms += 1
    if mass is None:
        _, mass = profile_volume(o)
    cooked = stations[-1][2]
    target = mass(cooked)
    if target < 1e-8:
        raise ValueError("Sculpt must have nonzero volume")
    rest_map(o, cooked)
    o.shape_key_add(name="Finished clay", from_mix=False)
    poses = []
    for time, name, pts in stations[:-1]:
        q = o.shape_key_add(name=name, from_mix=False)
        q.data.foreach_set("co", np.ascontiguousarray(pts, dtype=np.float32).ravel())
        s.track(q, "value")
        poses.append(q)

    # Scalar triple products are cubic in a linear blend of two meshes.
    # Store four volume samples instead of inspecting geometry during playback.
    def fit(a, b):
        samples = np.array([mass(a + (b - a) * u) / target for u in (0.0, 1 / 3, 2 / 3, 1)])
        return np.linalg.solve(np.vander((0.0, 1 / 3, 2 / 3, 1)), samples)

    coefs = [fit(a[2], b[2]) for a, b in zip(stations, stations[1:])]
    times = [a[0] for a in stations]
    n = len(times)
    initial = o.scale.copy()
    if keep:
        s.track(o, "scale")

    @s.cue
    def shape(i):
        j = 0
        while j < n - 2 and i >= times[j + 1]:
            j += 1
        f = clamp((i - times[j]) / (times[j + 1] - times[j]))
        f = lerp(f, smooth(0, 1, f), 0.43)
        for k, m in enumerate(poses):
            m.value = 1 - f if k == j else f if k == j + 1 else 0.0
        if keep:
            A, B, C, D = coefs[j]
            factor = max(1e-8, ((A * f + B) * f + C) * f + D) ** (-1 / 3)
            o.scale = initial * factor

    return shape


def rounded(prof, n, q, vol, ratio=1.0, ell=1.0, square=0.98, tilt=0.0, seed=0):
    """Match a lathed profile ring-for-ring to a ball or puck of the same volume."""
    rows = len(prof)
    frac = np.linspace(0.011, 0.989, rows)
    a = (frac - 0.5) * pi
    rad = (3 * vol / (4 * pi * ratio * ell)) ** (1 / 3)
    ll = np.arange(n)[None, :] * T / n
    ph = seed * 0.85
    r = rad * np.cos(a)[:, None] ** square
    r = r * (
        1
        + 0.024 * np.sin(ll * 4 + a[:, None] * 3 + ph)
        + 0.019 * np.cos(ll * 3 - a[:, None] * 2 - 0.49 * ph)
    )
    z = (np.sign(np.sin(a)) * np.abs(np.sin(a)) ** square)[:, None]
    zz = rad * ratio * (1 + z) + 0.021 * rad * np.cos(3 * ll + ph) * np.cos(a)[:, None] ** 2
    pts = np.stack((np.cos(ll) * r + tilt * rad * z, np.sin(ll) * r * ell, zz), axis=-1).reshape(-1, 3)
    return pts * (vol / q(pts)) ** (1 / 3)


def sculpt(
    s,
    name,
    loc,
    profile,
    color,
    parent,
    a,
    b,
    *,
    sides=46,
    ell=1,
    wobble=0.028,
    lean=0,
    ratio=0.935,
    stretch=0.53,
    spread=1,
    slant=0.08,
    twist=0.0,
    style="pull",
    stops=None,
    touch=None,
    keep_marks=True,
):
    """A rolled sphere, a pressed billet and a pinched section share all their vertices.
    For the best results use at least 12 rings in the final profile.
    """
    o = s.lathe(
        name,
        loc,
        profile,
        color,
        parent,
        sides=sides,
        wobble=wobble,
        ell=ell,
        lean=lean,
        twist=twist,
        kind="fixed" if keep_marks else "clay",
    )
    final, vol = profile_volume(o)
    n = len(final) // len(profile)
    V = vol(final)
    phase = rand(o.name).uniform(-4.0, 5.0)

    def ball(rat, sl, el, squ):
        return rounded(profile, n, vol, V, rat, el, squ, sl, phase)

    if stops is None:
        first = ball(ratio, slant, spread, 0.928)
        press = ball(stretch, -slant * 0.6, spread, 0.764)
        if style == "pull":
            half = final * 0.52 + press * 0.48
            h = half[:, 2].max()
            u = np.clip(half[:, 2] / h, 0, 1)
            half[:, 0] += (np.sin(u * pi) * 0.103 + u**3 * 0.058) * slant * 7
            half[:, :2] *= 1 - 0.11 * u[:, None] ** 2
            half *= (V / vol(half)) ** (1 / 3)
            stops = [
                (a, "Rolled", first),
                (lerp(a, b, 0.26), "Palm", press),
                (lerp(a, b, 0.653), "Pinch", half),
            ]
        else:
            stops = [(a, "Rolled", first), (lerp(a, b, 0.5), "Flatten", press)]
    else:
        stops = [(lerp(a, b, t), name, ball(rat, sl, el, sq)) for t, name, rat, sl, el, sq in stops]
    if touch:
        for j, (t, k, x) in enumerate(stops):
            touch(x, (t - a) / (b - a))
            x *= (V / vol(x)) ** (1 / 3)
    mould(s, o, stops + [(b, "Set", final)], vol)
    return o
