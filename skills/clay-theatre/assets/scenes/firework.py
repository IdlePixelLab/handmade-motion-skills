"""A shower of luminous clay tracers. Each curved tail is a tapered length of clay."""

from math import cos, sin, pi
import bpy
from clay import T, smooth, rand, clamp
from press import (
    seal,
    cream,
    vanilla,
    gold,
    lemon,
    sky,
    blush,
)
from knead import pulse
from lightbox import blue as dusk


def haze(s):
    # Leave room for color in the lights. The daylight master is unaffected.
    g = bpy.data.node_groups.new("Lantern halation", "CompositorNodeTree")
    s.scene.compositing_node_group = g
    g.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    x = g.nodes.new("CompositorNodeRLayers")
    x.location = (-433, 0)
    y = g.nodes.new("CompositorNodeGlare")
    y.location = (-83, 0)
    y.label = "Soft reflection"
    if y.inputs.get("Type"):
        y.inputs["Type"].default_value = "Bloom"
        y.inputs["Quality"].default_value = "High"
    else:
        y.glare_type = "BLOOM"
        y.quality = "HIGH"
    for k, v in [
        ("Threshold", 1.187),
        ("Smoothness", 0.398),
        ("Strength", 0.24),
        ("Size", 0.478),
        ("Saturation", 1.179),
    ]:
        y.inputs[k].default_value = v
    out = g.nodes.new("NodeGroupOutput")
    out.location = (363, 0)
    g.links.new(x.outputs["Image"], y.inputs["Image"])
    g.links.new(y.outputs["Image"], out.inputs["Image"])
    s.track(y.inputs["Strength"], "default_value")

    @s.cue
    def mist(i):
        y.inputs["Strength"].default_value = 0.284 * dusk(s, i)


def fire(s, parent, k, center, size, frame, n, palette):
    # A fuse rises straight up from behind the model, slightly buffeted by wind.
    R = rand(("Burst", frame))
    main, c2, c3 = palette
    ls = s.group("A firework", center, parent)
    ls.rotation_euler = (-0.292, 0.0, 0.096)
    ex = -1 if k % 2 else 1
    rocket = [(1.513 * ex * (u / 26 - 1) ** 2, 0.013, -3.191 * (1 - u / 26)) for u in range(27)]
    a = s.cord(
        "Comet tail",
        rocket,
        0.032,
        c2,
        ls,
        kind="spark",
        tapers=[0.032 + 0.972 * u / 26 for u in range(27)],
    )
    s.track(a.data, "bevel_factor_start", "bevel_factor_end")
    s.track(a, "scale")
    ball = s.track(s.ball("Fuse", (0, 0, 0), 0.089, lemon, ls, kind="spark", sides=16), "location", "scale")
    rays = []
    for j in range(n):
        t = (j + R.uniform(-0.115, 0.115) + 0.25) * T / n
        hue = (main, c2, c3, c2)[j % 4]
        r = (1.021 if j % 2 == 0 else 0.79) * R.uniform(0.91, 1.108)
        bend = R.uniform(-0.11, 0.137)
        d = R.uniform(-0.242, 0.287)
        g = s.track(s.group("Trace", (0.0, 0.0, 0.0), ls), "scale", "location")

        def point(h):
            q = t + 0.087 * sin(pi * h) + bend * h
            return (r * h * sin(q), d * h, r * h * cos(q) + 0.213 * h * (1 - h) - 0.109 * h * h)

        line = [point(0.123 + 0.788 * u / 16) for u in range(17)]
        path = s.cord(
            "Drawn thread",
            line,
            0.0238 if j % 2 == 0 else 0.0185,
            hue,
            g,
            kind="spark",
            tapers=[0.201 + 0.824 * sin(0.088 + pi * (u / 16) ** 1.358 * 0.969) for u in range(17)],
            roundness=2,
        )
        tip = point(1.0)
        if j % 4 == 0:
            seal(s, "Star burst", tip, 0.094, hue, g, angle=t * 0.568, soft=1, kind="sky")
        else:
            s.ball("Candle", tip, 0.045 if j % 2 == 0 else 0.038, hue, g, kind="sky", sides=14)
        q = 1.058 + R.uniform(0.025, 0.094)
        s.ball(
            "Drop",
            point(q),
            0.021 if j % 2 else 0.028,
            cream if j % 4 == 0 else hue,
            g,
            kind="sky",
            sides=11,
        )
        rays.append((g, path, R.uniform(-0.93, 0.76), R.uniform(0.899, 1.112), t))
        s.track(path.data, "bevel_factor_start")
    center = s.track(s.group("Bloom", (0, -0.066, 0), ls), "scale", "rotation_euler")
    seal(s, "Eight petals", (0, 0, 0), 0.249, c3, center, points=8, inside=0.471, soft=1, kind="spark")
    seal(
        s, "First star", (0, -0.071, 0), 0.174, vanilla, center, points=5, inside=0.512, soft=1, kind="sky"
    )
    ring = s.track(s.group("Luminous pollen", (0, 0.0, 0.0), ls), "scale", "rotation_euler")
    for j in range(n + 4):
        q = T * (j - 0.12) / (n + 4)
        h = 0.394 if j % 2 else 0.325
        s.ball(
            "Fleck",
            (sin(q) * h, -0.066, cos(q) * h),
            (0.021, 0.023, 0.052) if j % 2 else 0.026,
            c3 if j % 3 == 0 else c2,
            ring,
            (0, q, 0),
            kind="sky",
            sides=12,
        )

    @s.cue
    def ignite(i):
        # Hold the final crown on screen for the last four poses.
        t = min(i, 256.5) - frame
        u = clamp((t + 8.41) / 8.411) ** 0.76
        r = smooth(-5.46, 1.1, t)
        a.data.bevel_factor_start = min(0.9998, r)
        a.data.bevel_factor_end = min(1, max(0.0001, r + 0.00016, u))
        h = 0.0001 + smooth(-9, -7.4, t) * (1 - smooth(0.139, 1.71, t))
        a.scale = (h,) * 3
        ball.location = (1.513 * ex * (u - 1) ** 2, 0.013, -3.191 * (1.0 - u))
        ball.scale = (h,) * 3
        flare = 0.0001 + smooth(-1.139, 1.188, t) * (1 + 0.719 * pulse(t, 1.491, 1.61, 4.671))
        flare *= 1 - smooth(19.1, 26, t) * 0.9993
        center.scale = (size * flare,) * 3
        center.rotation_euler.y = 0.17 * sin(t * 0.185)
        ring.scale = (size * flare * (0.442 + 0.551 * smooth(2, 8, t)),) * 3
        ring.rotation_euler.y = -0.04 * t
        for ray, path, delay, k, angle in rays:
            dt = (t + delay) * k
            r = max(0, dt) / 11.83
            z = 0.0001 + (1 - (1 - clamp(r)) ** 2.47) + 0.137 * max(0, r - 1)
            f = 1 - 0.9999 * smooth(20, 24.36, dt)
            ray.scale = (z * f * size,) * 3
            ray.location = (0.076 * r * r, 0, -0.104 * r * r * size)
            path.data.bevel_factor_start = min(0.988, 0.855 * smooth(11.79, 23.987, dt))


def shower(s, rig):
    # These are projected over the two open spaces either side of the main spire.
    for k, row in enumerate(
        [
            ((7.657, 1.128, 4.623), 0.927, 225.701, 12, ("#FF296E", "#FF8978", "#FFDF76")),
            ((-4.723, 1.323, 5.831), 1.704, 238.962, 18, ("#FF275C", "#FFB121", "#FFED8C")),
            ((4.87, 1.238, 5.87), 1.671, 242.471, 18, ("#1EDBFF", "#39F5EC", "#70ABFF")),
            ((7.697, 1.196, 4.436), 0.988, 245.834, 12, ("#FF4263", "#FF92DA", "#F5609F")),
        ]
    ):
        fire(s, rig, k, *row)
    R = rand("Star field")
    lights = []
    for k, (x, z, r, c) in enumerate(
        [
            (-9.116, 5.675, 0.179, lemon),
            (-8.912, 4.882, 0.096, vanilla),
            (-5.128, 6.663, 0.143, gold),
            (-5.371, 4.243, 0.165, lemon),
            (-2.261, 6.019, 0.141, lemon),
            (1.435, 6.591, 0.132, vanilla),
            (4.153, 6.12, 0.147, gold),
            (5.23, 5.933, 0.101, vanilla),
            (7.949, 4.944, 0.164, gold),
            (8.864, 5.638, 0.12, cream),
            (7.148, 3.691, 0.104, vanilla),
            (-7.577, 3.406, 0.123, gold),
        ]
    ):
        x -= 0.12
        o = seal(
            s,
            "Sundrop",
            (x, 2.559, z),
            r,
            c,
            rig,
            points=4,
            depth=r * 0.421,
            soft=1,
            inside=0.417,
            kind="light",
        )
        lights.append((o, R.uniform(151, 183), R.uniform(0.0, 6.414), 1))
    for q in range(91):
        x, z = R.uniform(-9.81, 9.513), R.uniform(3.494, 7.226)
        if abs(x) < 1.68 or abs(x) < 2.52 and z < 6.22:
            continue
        if x < 0 and (x + 8) ** 2 + (z - 5.807) ** 2 < 1.762:
            continue
        c = R.choice([sky, cream, lemon, vanilla, blush])
        loc = (x, 1.674, z)
        if q % 7 == 0:
            o = seal(s, "Little star", loc, R.uniform(0.054, 0.14), c, rig, soft=1, kind="sky", points=4)
        else:
            o = s.ball("Fondant glitter", loc, R.uniform(0.012, 0.039), c, rig, kind="spark", sides=11)
        lights.append((o, R.uniform(214, 237), R.uniform(0, T), 0))
    for obj, *rest in lights:
        s.track(obj, "scale", "rotation_euler")

    @s.cue
    def twinkle(i):
        for o, first, phase, L in lights:
            t = smooth(first, first + 6.74, i)
            v = 0.0001 + t * (0.85 + 0.196 * cos(i * 0.39 + phase)) * (1 - 0.474 * dusk(s, i) * L)
            o.scale = (v, v, v)
            o.rotation_euler.y = phase * 0.151 + 0.281 * sin(i * 0.051 + phase) + 0.78 * (t - 1)

    haze(s)
