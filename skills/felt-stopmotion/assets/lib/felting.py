"""Needle felting for the Studio rig. One set of anchored curves from raw wool to felt.
Each tuft stores the difference between its carded and compact states. A shared Geometry
Nodes modifier drives the wool and its core. The .blend plays without scripts or caches.
"""

from math import exp, pi, sin

import bpy
import numpy as np
from wool import clamp, salt, smooth


def strike(frame, hit, down=1.7, up=2.5):
    """Unit attack and partial release around a single impact, in pose units."""
    if down <= 0 or up <= 0:
        raise ValueError("Both sides of a strike need a positive duration")
    return smooth(hit - down, hit, frame) * (1 - smooth(hit, hit + up, frame))


def ratchet(frame, hits, steps=None, attack=1.6, settle=1.5):
    """Permanent compactness after successive strokes. Use strike() for temporary dents."""
    if attack < 0 or settle < 0 or attack + settle <= 0:
        raise ValueError("Use non-negative times with a nonzero sum")
    if steps is None:
        steps = [1.0 / len(hits)] * len(hits) if len(hits) else []
    if len(steps) != len(hits) or any(step < 0 for step in steps):
        raise ValueError("Use one non-negative weight per strike")
    return clamp(sum(x * smooth(h - attack, h + settle, frame) for h, x in zip(hits, steps)))


def settle(frame, start, finish, overshoot=0.1):
    """Lift a soft appendage with one small, damped follow-through."""
    d = finish - start
    if d <= 0:
        raise ValueError("finish must follow start")
    q = (frame - start) / d
    if q <= 1:
        return smooth(0, 1, q)
    return 1 + overshoot * sin(2 * pi * (q - 1)) * exp(-3.6 * (q - 1))


def _unit(vectors):
    return vectors / np.maximum(1.0e-8, np.linalg.norm(vectors, axis=-1, keepdims=True))


def _store(obj, values):
    a = obj.data.attributes.get("unfelted")
    if a is None:
        a = obj.data.attributes.new("unfelted", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", np.ascontiguousarray(values, dtype=np.float32).ravel())


def _cotton(o, surface, height, seed, steps=9):
    """Extend every original hair, with one continuous root and one colour per strand."""
    rg = np.random.default_rng(seed)
    data = o.data
    cnt = len(data.curves)
    count = len(data.points)
    if count != cnt * 4:
        raise ValueError("Pass a fresh Studio nap with four points per fibre.")
    a = np.empty((cnt, 4, 3), np.float32)
    data.attributes["position"].data.foreach_get("vector", a.ravel())
    rad = np.empty((cnt, 4), np.float32)
    data.attributes["radius"].data.foreach_get("value", rad.ravel())
    fractions = np.linspace(0, 3, steps)
    i = np.minimum(2, fractions.astype(np.int32))
    t = fractions - i
    compact = (a[:, i] * (1 - t[None, :, None]) + a[:, i + 1] * t[None, :, None]).astype(np.float32)
    radii = (rad[:, i] * (1 - t) + rad[:, i + 1] * t).astype(np.float32)
    p = a[:, 0]
    axes = np.maximum(np.max(np.abs(p), axis=0), 0.045)
    n = _unit(p / (axes**1.62))
    # Carded locks run in several overlapping directions, with a weaker individual curl.
    x, y, z = (p / axes).T
    wind = np.column_stack(
        (np.sin(4 * y + 2 * z) + 1.1, 0.75 * np.cos(4 * z - 1.5 * x), np.sin(3.8 * x - 3 * y))
    )
    wind += rg.normal(scale=0.64, size=(cnt, 3))
    u = _unit(np.cross(n, wind))
    v = np.cross(n, u)
    strength = (
        0.86
        + 0.115 * np.sin(9 * x + 8 * z)
        + 0.133 * np.sin(10 * z - 5 * y)
        + 0.12 * np.cos(13 * y + 5.1 * x - 3 * z)
    )

    def draw(lo, hi):
        return rg.uniform(lo, hi, size=(cnt, 1, 1))

    span = (height * strength)[:, None, None] * draw(0.48, 1.28)
    free = rg.uniform(size=(cnt, 1, 1)) < 0.077
    s = np.linspace(0.0, 1.0, steps)[None, :, None]
    drift = (0.76 + draw(0.14, 1.35)) * s
    phi = draw(2.05, 4.2) * pi * s
    phase = draw(-pi, pi)
    loop = (np.sin(phi + phase) - np.sin(phase)) * 0.16
    bow = (np.cos(phi + phase) - np.cos(phase)) * 0.156
    rise = (np.sin(s * draw(1.8, 3.4)) + 0.16 * np.sin(phi * 1.1)) * draw(0.77, 1.26) + free * s * 0.65
    move = span * (
        n[:, None, :] * rise
        + u[:, None, :] * (drift + bow)
        + v[:, None, :] * (loop + draw(-0.74, 0.74) * s)
    )
    move += rg.normal(size=move.shape) * s * span * 0.046
    # The loosened skin of the core is carried by the same field as every hair root.
    move += surface(p)[:, None, :]
    expanded = bpy.data.hair_curves.new(data.name + " • two states")
    expanded.add_curves([steps] * cnt)
    expanded.attributes["position"].data.foreach_set("vector", compact.ravel())
    r = expanded.attributes.get("radius") or expanded.attributes.new("radius", "FLOAT", "POINT")
    r.data.foreach_set("value", radii.ravel())
    for mat in data.materials:
        expanded.materials.append(mat)
    o.data = expanded
    _store(o, move)
    if data.users == 0:
        bpy.data.hair_curves.remove(data)


class Batting:
    """Drive a stuffed core and its fibres as a single unit. Build once, pose absolutely.
    bind() expects a fresh Studio mesh and automatically finds the attached nap.
    press_position, radius and depth are measured in the core's local coordinates.
    """

    def __init__(self, s, name, radius=0.56, axis=(0, 0, -1)):
        if radius <= 0.025 or len(axis) != 3 or np.linalg.norm(axis) < 1e-8:
            raise ValueError("Use a radius above 0.025 and a nonzero XYZ axis")
        self.studio = s
        group = bpy.data.node_groups.new(name + " • loose wool and needle", "GeometryNodeTree")
        self.group = group
        group.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        group.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

        def node(kind, label, x, y):
            o = group.nodes.new(kind)
            o.location = (x, y)
            o.label = label
            return o

        def vector(kind, label, x, y):
            o = node("ShaderNodeVectorMath", label, x, y)
            o.operation = kind
            return o

        def connect(a, b):
            group.links.new(a, b)

        def control(sock):
            s.track(sock, "default_value")
            return sock

        source = node("NodeGroupInput", "Both layers", -1150, 650)
        out = node("NodeGroupOutput", "Wool", 950, 650)
        attr = node("GeometryNodeInputNamedAttribute", "Carded offset", -1140, 409)
        attr.data_type = "FLOAT_VECTOR"
        attr.inputs["Name"].default_value = "unfelted"
        air = vector("SCALE", "Amount of loose fibre", -907, 375)
        connect(attr.outputs["Attribute"], air.inputs[0])
        self.loft = control(air.inputs["Scale"])
        pos = node("GeometryNodeInputPosition", "Dense surface", -920, 135)
        point = vector("ADD", "Before contact", -686, 224)
        connect(pos.outputs["Position"], point.inputs[0])
        connect(air.outputs[0], point.inputs[1])
        dist = vector("DISTANCE", "Distance from tip", -483, 200)
        connect(point.outputs[0], dist.inputs[0])
        self.center = control(dist.inputs[1])
        gate = node("ShaderNodeMapRange", "Soft dent", -261, 135)
        gate.data_type = "FLOAT"
        gate.interpolation_type = "SMOOTHERSTEP"
        gate.clamp = True
        gate.inputs["From Min"].default_value = 0.025
        gate.inputs["From Max"].default_value = radius
        gate.inputs["To Max"].default_value = 0
        self.depth = control(gate.inputs["To Min"])
        connect(dist.outputs["Value"], gate.inputs["Value"])
        push = vector("SCALE", "Needle direction", -10, 142)
        push.inputs[0].default_value = axis
        connect(gate.outputs[0], push.inputs["Scale"])
        move = vector("ADD", "Loft and contact", 268, 355)
        connect(air.outputs[0], move.inputs[0])
        connect(push.outputs[0], move.inputs[1])
        put = node("GeometryNodeSetPosition", "Displace mesh and curves together", 611, 645)
        connect(source.outputs[0], put.inputs[0])
        connect(move.outputs[0], put.inputs["Offset"])
        connect(put.outputs[0], out.inputs[0])

    def bind(self, core, span=0.27, rumple=0.055, steps=9):
        if core.type != "MESH" or core.data.attributes.get("unfelted") is not None:
            raise ValueError("Bind a fresh Studio mesh only once")
        if steps < 4 or span < 0:
            raise ValueError("Need at least four points and a non-negative span")

        def field(p):
            x, y, z = p.T
            if not rumple:
                return np.zeros_like(p)
            a = (
                0.48 * np.sin(x * 11 + z * 6)
                + 0.36 * np.sin(y * 10 + z * 8)
                + 0.32 * np.cos(y * 6 - 12 * z + x * 4)
            )
            return rumple * (0.38 + a[:, None]) * _unit(p)

        points = np.empty((len(core.data.vertices), 3), np.float32)
        core.data.vertices.foreach_get("co", points.ravel())
        _store(core, field(points))
        geom = [core]
        for child in list(core.children):
            if child.type != "CURVES":
                continue
            _cotton(child, field, span, self.studio.seed + salt(core.name), steps)
            geom.append(child)
        for obj in geom:
            m = obj.modifiers.new("Felting • from raw wool", "NODES")
            m.node_group = self.group
        return core

    def pose(self, packed, press_position=(0, 0, 1), depth=0.0):
        self.loft.default_value = 1.0 - clamp(packed)
        self.center.default_value = press_position
        self.depth.default_value = depth
