"""Roving, a circular needle mat, and the front of the green layer.
All displacement is done on the mesh and on its actual hair curves in 3D.
"""

from math import cos, sin, pi
import bpy
import numpy as np
from mathutils import Vector
from wool import T, smooth, softened, star2, lerp, ring, clamp
from sundries import button
from felting import Batting, strike
from toolshelf import spool

GREEN = "#8FB72D"
AQUA = "#23B3C6"
PEONY = "#FA8C9F"
DEEP = "#2965A6"
BLOSSOM = "#F6818A"
OAT = "#FFF1D3"
TICKS = (16, 36, 58, 81, 103, 128)


def pulse(i, hit):
    return strike(i, hit, 2.05, 2.46)


def hop(i, hit):
    return strike(i, hit + 2.4, 1.71, 3.08)


def arc(a, b, t, height):
    p = Vector(a).lerp(Vector(b), t)
    p.z += 4 * t * (1 - t) * height
    return p


def cubic(a, b, c, d, t):
    u = 1 - t
    return (
        Vector(a) * (u**3) + Vector(b) * (3 * u * u * t) + Vector(c) * (3 * t * t * u) + Vector(d) * (t**3)
    )


def radius(i):
    v = clamp((i - 15.65) / 14.77)
    return 1.76 * v + 12.55 * (v**1.77)


def surface_group(s, name, geo, style):
    # Three small node graphs govern moving edges. The moving roll has a constant
    # cross-section in local units. A thin sheet is tucked under it on the far side.
    tree = bpy.data.node_groups.new(name, "GeometryNodeTree")
    tree.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    tree.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    def node(typ, x, y, label=""):
        n = tree.nodes.new(typ)
        n.location = (x, y)
        n.label = label
        return n

    def vec(op, x, y, lan):
        n = node("ShaderNodeVectorMath", x, y, lan)
        n.operation = op
        return n

    link = tree.links.new
    source = node("NodeGroupInput", -890, 510)
    output = node("NodeGroupOutput", 790, 510)
    move = node("GeometryNodeSetPosition", 530, 510, "Wool and fibres")
    link(source.outputs[0], move.inputs[0])
    link(move.outputs[0], output.inputs[0])
    pos = node("GeometryNodeInputPosition", -989, 90)
    value = node("ShaderNodeValue", -695, -228, "Front")
    knob = value.outputs[0]
    s.track(knob, "default_value")
    if style == "crest":
        xy = vec("MULTIPLY", -724, 91, "Horizontal")
        xy.inputs[1].default_value = (1, 1, 0)
        link(pos.outputs[0], xy.inputs[0])
        direction = vec("NORMALIZE", -488, 92, "Along the weave")
        link(xy.outputs[0], direction.inputs[0])
        scale = vec("SCALE", -104, 95, "Advance")
        link(direction.outputs[0], scale.inputs[0])
        link(knob, scale.inputs["Scale"])
        link(scale.outputs[0], move.inputs["Offset"])
    else:
        radial = style == "linen"
        if radial:
            base = vec("LENGTH", -739, 72, "Radius")
            link(pos.outputs[0], base.inputs[0])
            dist = base.outputs["Value"]
        else:
            base = node("ShaderNodeSeparateXYZ", -739, 72, "Left to right")
            link(pos.outputs[0], base.inputs[0])
            dist = base.outputs[0]
            if style == "brook":
                base.location.x = -1108
                offset = node("ShaderNodeMath", -910, 72, "Needle at the bend")
                offset.operation = "ADD"
                offset.inputs[1].default_value = 2.74
                link(dist, offset.inputs[0])
                absolute = node("ShaderNodeMath", -673, 72, "To both banks")
                absolute.operation = "ABSOLUTE"
                link(offset.outputs[0], absolute.inputs[0])
                dist = absolute.outputs[0]
        sub = node("ShaderNodeMath", -449, 70, "Signed distance")
        sub.operation = "SUBTRACT"
        link(dist, sub.inputs[0])
        link(knob, sub.inputs[1])
        ramp = node("ShaderNodeMapRange", -215, 83, "Contact falloff")
        ramp.interpolation_type = "SMOOTHERSTEP"
        ramp.clamp = True
        ramp.inputs["From Min"].default_value = -0.36 if radial else -0.644
        ramp.inputs["From Max"].default_value = 0.18 if radial else 0.39
        ramp.inputs["To Min"].default_value = -0.237 if radial else 0
        ramp.inputs["To Max"].default_value = 0 if radial else -0.43
        link(sub.outputs[0], ramp.inputs["Value"])
        z = node("ShaderNodeCombineXYZ", 137, 97, "Sink")
        link(ramp.outputs[0], z.inputs["Z"])
        link(z.outputs[0], move.inputs["Offset"])
    for g in geo:
        for obj in [g] + [q for q in g.children if q.type == "CURVES"]:
            m = obj.modifiers.new(name, "NODES")
            m.node_group = tree
    return knob


def bench(s, wood):
    # Soft flax under a birch embroidery hoop. The star in the linen is a
    # visual forecast of the star on the last turret.
    n = 100
    verts = [(x, y, 0.047) for y in np.linspace(-9, 14, n) for x in np.linspace(-13, 13, n)]
    faces = [(k, k + 1, k + n + 1, k + n) for k in range(n * (n - 1)) if (k + 1) % n]
    linen = s.mesh(
        "Unworked linen", verts, faces, (0, 0, 0), "#EFCF9C", fuzz="fleck", density=0.18, length=0.68
    )
    wake = surface_group(s, "Pressed green opens from the centre", [linen], "linen")
    hoop = s.track(s.group("Maple frame"), "location")
    for r, d, c in [(3.42, 0.145, wood), (3.568, 0.048, "#93513E"), (3.232, 0.052, "#DA9A59")]:
        loop = ring((0, 0, 0.087), r, 164)
        s.cord("Bent wood", loop, d, c, hoop, kind="plain", cyclic=True, roundness=4)
    s.stitch(
        "Blanket stitch",
        ring((0, 0, 0.073), 3.078, 120),
        "#BE542D",
        hoop,
        normal=(0, 0, 1),
        r=0.025,
        step=0.216,
        closed=True,
    )
    for i in [-1, 1]:
        s.block(
            "Brass clasp",
            (i * 0.252, 3.395, 0.254),
            (0.114, 0.205, 0.221),
            "#CD913F",
            hoop,
            bevel=0.068,
            kind="brass",
            fuzz=None,
        )
    s.cord("Screw", [(-0.48, 3.552, 0.305), (0.544, 3.552, 0.305)], 0.064, "#BE8144", hoop, kind="brass")
    s.cord(
        "Screw head", [(0.506, 3.552, 0.305), (0.584, 3.552, 0.305)], 0.121, "#E4AD4D", hoop, kind="brass"
    )
    star = s.track(s.group("Five points in thread"), "location")
    outline = [(x, y, 0.067) for x, y in softened(star2(1.047, 0.501), 2, True, 0.145)]
    s.stitch(
        "Imagined star",
        outline,
        "#B85E26",
        star,
        normal=(0, 0, 1),
        r=0.023,
        step=0.145,
        closed=True,
        cover=0.714,
    )
    for j in range(10):
        a = T * j / 10
        x, y = sin(a), cos(a)
        s.cord(
            "Gold dash",
            [(x * 1.21, y * 1.21, 0.069), (x * 1.31, y * 1.31, 0.086), (x * 1.46, y * 1.46, 0.069)],
            0.024,
            "#D58F24",
            star,
            precision=3,
        )
    for j in range(5):
        a = T * (j + 0.5) / 5
        for k in [-1, 1]:
            x, y = sin(a + 0.045 * k), cos(a + 0.045 * k)
            s.puff(
                "A leaf in the cloth",
                (2.65 * x, 2.65 * y, 0.08),
                (0.073, 0.163, 0.039),
                "#659655" if k < 0 else "#90AB45",
                hoop,
                rot=(0, 0, -a - 0.63 * k),
                fuzz="pressed",
                length=0.55,
                sides=16,
            )
        for k in range(5):
            d = T * k / 5
            s.puff(
                "Daisy embroidery",
                (2.37 * sin(a) + 0.109 * cos(d), 2.37 * cos(a) + 0.109 * sin(d), 0.087),
                (0.114, 0.073, 0.044),
                "#FFF5CF",
                hoop,
                rot=(0, 0, d),
                fuzz="pressed",
                length=0.41,
                sides=12,
            )
        s.puff(
            "Pollen thread",
            (2.37 * sin(a), 2.37 * cos(a), 0.124),
            (0.076, 0.076, 0.05),
            "#E7931F",
            hoop,
            fuzz=None,
            sides=14,
        )
    props = []
    for j, (x, y, r, h, color) in enumerate(
        [
            (-4.098, 1.095, 0.548, 1.324, "#D44339"),
            (-4.809, 2.238, 0.589, 1.755, "#F0AA28"),
            (4.295, 1.729, 0.669, 1.506, "#166B78"),
            (4.908, 0.563, 0.486, 1.187, "#F18584"),
        ]
    ):
        a = spool(s, wood, "Bobbin", (x, y, 0.046), r, h, color, 0.332 * j)
        props.append((s.track(a, "location"), Vector(a.location)))
    for j, (x, y, r, c) in enumerate(
        [
            (-3.807, -0.694, 0.223, "#247C75"),
            (-3.418, -1.671, 0.149, "#B73F2D"),
            (3.808, -1.16, 0.229, "#E4A122"),
            (4.111, -0.824, 0.147, "#C34824"),
            (3.287, -1.778, 0.161, "#28586A"),
            (-3.419, 2.773, 0.176, "#4D9861"),
        ]
    ):
        obj = button(s, None, (x, y, 0.049 + r * 0.365), r, c, "#E9CC84", "Cotton button")
        obj.rotation_euler = (-pi * 0.5, 0, j * 2.05)
        props.append((s.track(obj, "location"), Vector(obj.location)))
    for sign, c in [(-1, "#C63927"), (1, "#236E70")]:
        curve = [
            (sign * x, y, 0.086)
            for x, y in [
                (4.6, 1.6),
                (4.71, 1.15),
                (4.53, 0.605),
                (3.61, 0.04),
                (3.61, -0.651),
                (4.76, -0.489),
                (4.645, -1.381),
                (4.06, -1.858),
                (3.732, -2.696),
                (3.892, -4.4),
            ]
        ]
        loose = s.track(s.cord("Loose cotton", curve, 0.028, c, hoop, precision=6), "location")
        props.append((loose, Vector((sign * 0.001, 0, 0))))
    # A fuzzy curl of roving rolls away from the point of contact.
    vs = []
    fs = []
    N, M = 156, 14
    for j in range(N):
        a = T * j / N
        for k in range(M):
            b = T * k / M
            w = 0.048 * cos(3 * a) + 0.042 * sin(7 * a) + 0.039 * cos(13 * a + 0.2)
            r = 3.83 + 0.344 * cos(b) + w
            vs.append(
                (
                    r * cos(a),
                    r * sin(a),
                    0.151
                    + 0.155 * sin(b)
                    + 0.05 * sin(a * 7 + 0.7) * sin(b)
                    + 0.05 * sin(3 * a)
                    + 0.027 * cos(14.47 * a + b),
                )
            )
            nxt = ((j + 1) % N) * M
            fs.append((j * M + k, nxt + k, nxt + (k + 1) % M, j * M + (k + 1) % M))
    surf = s.mesh("Expanding roll", vs, fs, (0, 0, 0), "#93B94B", fuzz="down", density=0.905, length=1.673)
    advance = surface_group(s, "Roving spreads out", [surf], "crest")
    s.track(surf, "location")

    def pose(i):
        rad = radius(i)
        wake.default_value = -1.0 if i <= 15 else rad
        advance.default_value = max(0.52, rad) - 3.83
        surf.location.z = -1.44 * (1 - smooth(15.1, 18.2, i)) - 0.712 * smooth(27, 31, i)
        hoop.location = (0, 0, -0.684 * smooth(20.05, 22.62, i))
        star.location = (0, 0, -0.264 * smooth(16.2, 18.91, i))
        e = smooth(16.83, 26.15, i)
        for obj, p in props:
            d = 1 if p.x > 0 else -1
            obj.location = (p.x + d * 13.91 * e, p.y + 0.686 * e, p.z - 0.084 * e)

    return pose


def flyaway(s, name, color, j, count=270, extent=0.58):
    """A carded lock with independent tangents and two tapered ends."""
    rg = np.random.default_rng(8777 + j * 47)
    n = max(40, round(count * s.density))
    steps = 17
    t = np.linspace(-1, 1, steps)[None, :]
    phase = rg.uniform(-pi, pi, (n, 1))
    skew = rg.normal(0, 0.112, (n, 3))
    X = extent * (t + 0.166 * np.sin(3 * t + phase) + skew[:, 0, None])
    Y = 0.026 * np.sin(15 * t + phase) + 0.067 * np.cos(4 * t + phase) + skew[:, 1, None]
    Z = (
        0.029 * np.cos(13 * t + phase)
        + 0.051 * np.sin(6 * t + phase)
        + 0.204 * t**2
        + skew[:, 2, None]
        + 0.129 * t * rg.normal(size=(n, 1))
    )
    co = np.stack((X, Y, Z), axis=-1) + rg.normal(0, 0.015, (n, steps, 3))
    rad = rg.uniform(0.0021, 0.0046, (n, 1)) * (1 - 0.897 * t**4)
    data = bpy.data.hair_curves.new(name + " • hand combed")
    data.add_curves([steps] * n)
    data.attributes["position"].data.foreach_set("vector", co.astype("f").ravel())
    r = data.attributes.get("radius") or data.attributes.new("radius", "FLOAT", "POINT")
    r.data.foreach_set("value", rad.astype("f").ravel())
    data.materials.append(s.mat(color, "fiber"))
    obj = s.obj(name, data)
    s.hairs += n
    return s.track(obj)


class Lock:
    """A raised lock gathers around a contact, then feeds actual wool into a form.
    start: entry, center: pose just before the needle, exit: under the receiving part.
    Dimensions given as half-widths. Hand controls can stop after any stroke.
    """

    def __init__(
        self,
        s,
        name,
        hit,
        color,
        start,
        center,
        end,
        scale=(1.2, 0.89, 0.91),
        tilt=0,
        lead=13,
        drop=9,
        loft=0.49,
        number=4,
        shade=None,
        dense=1.3,
        bow=0.52,
        end_scale=(1.17, 0.802, 0.143),
        spin=0,
    ):
        self.hit = hit
        self.center = Vector(center)
        self.start = Vector(start)
        self.end = Vector(end)
        self.rad = scale
        self.tilt = tilt
        self.lead = lead
        self.drop = drop
        self.bow = bow
        self.final = end_scale
        self.spin = spin
        self.group = s.track(s.group(name + " • source"))
        self.bat = Batting(s, name, radius=min(0.96, scale[0] * 0.82))
        core = s.puff(
            name,
            (0, 0, 0),
            scale,
            color,
            self.group,
            shape=0.98,
            sides=54,
            wobble=0.071,
            fuzz="down",
            density=dense,
            length=1.095,
        )
        self.bat.bind(core, span=loft, rumple=0.116, steps=9)
        self.fibres = [
            flyaway(
                s,
                "Unspun " + name,
                color if k % 2 == 0 or not shade else shade,
                10 * hit + k,
                count=271 + 54 * k,
            )
            for k in range(number)
        ]

    def pose(self, i):
        h = self.hit
        u = smooth(h - self.lead, h - 3.56, i)
        v = smooth(h + 0.72, h + self.drop, i)
        push = pulse(i, h)
        spring = hop(i, h)
        tip = self.rad[2] + 0.185
        self.bat.pose(smooth(h - 1.013, h + self.drop - 0.925, i), (-0.042, -0.144, tip), 0.418 * push)
        c = arc(self.start, self.center, u, self.bow)
        c.z += 0.122 * strike(i, h - 3.95, 2.117, 1.984)
        c = c.lerp(self.end, v)
        c.z += self.rad[2] * (-0.194 * push + 0.071 * spring)
        ff = 1 - u
        a = 1 + 0.837 * ff + 0.133 * push - 0.019 * spring
        b = 1 - 0.432 * ff + 0.153 * push
        z = 1 - 0.364 * ff - 0.211 * push + 0.062 * spring
        self.group.location = c
        self.group.rotation_euler = (
            0.058 * sin(pi * u),
            self.tilt * ff + 0.0144 * push,
            self.spin + ff * 0.167,
        )
        self.group.scale = tuple(lerp(f, r, v) for f, r in zip((a, b, z), self.final))
        which = 1 if self.start.x < self.center.x else -1
        for j, o in enumerate(self.fibres):
            lag = (j - 1.685) * 1.31
            r = smooth(h - self.lead - 3.3 + lag, h - 0.55 + lag, i)
            travel = arc(self.start, self.center, r, self.bow + 0.285 + 0.178 * (j % 3))
            travel.x += which * (0.93 - j * 0.407) * sin(pi * r)
            travel.y += 0.45 * sin(T * r + j) * sin(pi * r)
            travel.z += 0.315 * cos(T * r + j * 1.53) * sin(pi * r)
            t = smooth(h - 0.643 + j * 0.33, h + self.drop - 1, i)
            travel = travel.lerp(self.end, t)
            o.location = travel
            o.rotation_euler = (
                sin(j + 6 * r) * 0.34,
                which * (1.64 * j - 0.537 - 2.934 * r),
                0.36 * cos(r * T + j),
            )
            o.scale = (0.829 + 0.398 * (1 - r) - 0.71 * t, 0.79 - 0.671 * t, 0.834 - 0.74 * t)
        return Vector((c.x - 0.042, c.y - 0.135, c.z + self.group.scale.z * (tip - 0.39 * push)))
