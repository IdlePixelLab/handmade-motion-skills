"""Miniature daylight, blue hour and single-source practicals."""

from math import sin, cos, pi
import bpy
from mathutils import Vector
from clay import rgb, look, lerp, smooth


def mix(a, b, u):
    return [lerp(v, w, u) for v, w in zip(rgb(a), rgb(b))]


def set_light(s):
    sc = s.scene
    sc.view_settings.exposure = -0.072
    sc.view_settings.look = "AgX - High Contrast"
    if not sc.world:
        sc.world = bpy.data.worlds.new("Painted stage")
    sc.world.use_nodes = True
    world = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    for k in range(2):
        s.track(world.inputs[k], "default_value")
    lamps = []

    def add(title, loc, size, d, e, f, g, to=(0, 0.2, 1.83), rect=None):
        obj = s.area(title, loc, to, e, size, d, rect=rect)
        lamps.append((obj, d, e, f, g))
        s.track(obj.data, "energy", "color")

    add("Large left window", (-10.76, -8.4, 13.68), 8.21, "#FFE8CB", 3843, "#BBC8FF", 1012)
    add("White card", (9.751, -8.7, 7.21), 8.57, "#D3E9FF", 1259, "#978FFC", 622)
    add("High rim", (3.6, 6.46, 12.14), 6.2, "#FFE6C1", 3733, "#729AFF", 1850)
    add("Low bounce", (1.92, -10, 3), 8.35, "#FFF4EB", 248, "#FFE4E1", 262)
    add("Pink stage left", (-4.55, -0.785, 2.27), 2.03, "#FF588B", 0, "#FF327B", 126, (0, 0.96, 2.65))
    add("Lilac stage right", (4.73, -1.673, 2.99), 2.23, "#A5CBFF", 0, "#518CFF", 172, (0.82, 1.72, 2.94))
    add("Light the bridge", (0, -3.726, 2.93), 1.832, "#FF7557", 0, "#FF6D26", 157, (0, 0.1, 1.89))
    add("Clockwork lantern", (-6.52, -1.06, 3.77), 1.784, "#FFC08B", 0, "#FFAE4B", 85, (-5.75, 2, 1.26))
    add(
        "Carousel candles",
        (6.113, 0.401, 1.833),
        1.689,
        "#FFE49C",
        0,
        "#FFCA64",
        49,
        (6.145, -0.441, 0.01),
    )
    add(
        "Waving to the driver",
        (3.087, -6.284, 3.794),
        2.143,
        "#FFF4DA",
        14,
        "#FFBD88",
        57,
        (2.341, -3.124, 1.08),
    )
    add(
        "Blue edge on the rails",
        (-5.804, -6.54, 4.94),
        3.056,
        "#FFF4DA",
        0,
        "#A592FF",
        78,
        (-3.753, -3.837, 0.34),
    )

    @s.cue
    def light(i):
        d = blue(s, i)
        world.inputs[0].default_value = mix("#D3E6FE", "#596495", d)
        world.inputs[1].default_value = lerp(0.222, 0.179, d)
        for o, day, energy, col, strength in lamps:
            o.data.energy = lerp(energy, strength, d)
            o.data.color = mix(day, col, d)[:3]
        for socket, k in s.practical:
            socket.default_value = lerp(0.094, 2.52 if k == "light" else 8.348 if k == "sky" else 4.22, d)

    for socket, k in s.practical:
        s.track(socket, "default_value")


def blue(s, i):
    return smooth(207, 242, i)


def backdrop(s):
    # The table is a seamless studio sweep that rises behind the model.
    P = [(-60, -0.842), (0, -0.842), (7.7, -0.842)]
    for i in range(24):
        a = (i + 1) * pi / 48
        P.append((7.7 + 5.28 * sin(a), -0.842 + 5.28 * (1 - cos(a))))
    P.append((12.98, 38))
    m = bpy.data.materials.new("Tinted seamless")
    m.use_nodes = True
    m.diffuse_color = rgb("#85CFEB")
    G = m.node_tree
    G.nodes.clear()

    def node(t, x, y):
        o = G.nodes.new("ShaderNode" + t)
        o.location = (x, y)
        return o

    pos = node("NewGeometry", -780, 220)
    sep = node("SeparateXYZ", -553, 210)
    G.links.new(pos.outputs["Position"], sep.inputs[0])
    span = node("MapRange", -339, 163)
    span.inputs[1].default_value = -7.91
    span.inputs[2].default_value = 12.6
    # A combination of distance and height for the studio horizon.
    add = node("Math", -342, -217)
    add.operation = "MULTIPLY_ADD"
    G.links.new(sep.outputs[2], add.inputs[0])
    add.inputs[1].default_value = 1.01
    G.links.new(sep.outputs[1], add.inputs[2])
    G.links.new(add.outputs[0], span.inputs[0])
    span.inputs[2].default_value = 19.7
    ramp = node("ValToRGB", -60, 234)
    rw = ramp.color_ramp
    rw.interpolation = "EASE"
    stops = [
        (0, "#FFE3BE", "#4D587F"),
        (0.32, "#E5DDC3", "#4A6394"),
        (0.57, "#ACDFDA", "#40538A"),
        (0.795, "#57C2EA", "#253762"),
        (1.0, "#54B4E3", "#141C4F"),
    ]
    for j, (q, day, night) in enumerate(stops):
        e = rw.elements[j] if j < 2 else rw.elements.new(q)
        e.position = q
        e.color = rgb(day)
        s.track(e, "color")
    G.links.new(span.outputs[0], ramp.inputs[0])
    bs = node("BsdfPrincipled", 269, 271)
    out = node("OutputMaterial", 620, 250)
    G.links.new(ramp.outputs[0], bs.inputs["Base Color"])
    G.links.new(ramp.outputs[0], bs.inputs["Emission Color"])
    bs.inputs["Roughness"].default_value = 0.906
    bs.inputs["Specular IOR Level"].default_value = 0.049
    bs.inputs["Emission Strength"].default_value = 0.231
    s.track(bs.inputs["Emission Strength"], "default_value")
    G.links.new(bs.outputs[0], out.inputs[0])
    faces = []
    verts = []
    for j, (y, z) in enumerate(P):
        verts.extend([(-96, y, z), (96, y, z)])
        if j:
            faces.append((2 * j - 2, 2 * j - 1, 2 * j + 1, 2 * j))
    s.mesh("Studio sweep", verts, faces, (0, 0, 0), m)

    @s.cue
    def gradient(i):
        t = blue(s, i)
        # The horizon warms first. Its hue remains local to the background sweep.
        colors = ("#DF9167", "#F69472", "#F78B8B", "#9653A2", "#4E4C9A")
        for j, (e, (_, day, night)) in enumerate(zip(rw.elements, stops)):
            m = sin(t * pi) ** 1.54
            e.color = [lerp(a, b, m) for a, b in zip(mix(day, night, t), rgb(colors[j]))]
        bs.inputs["Emission Strength"].default_value = lerp(0.219, 0.135, t)


def framing(s):
    o = s.camera((0.6, -33.4, 13.33), (0, 0, 2.25), lens=64.2, focus=(0, -0.32, 1.94), fstop=0.326)
    s.track(o, "location", "rotation_euler")
    s.track(o.data, "lens")
    d = s.track(o.data.dof, "focus_distance", "aperture_fstop")

    def place(center, focus, dist, yaw, pitch, fstop, lens=64.68):
        center = Vector(center)
        focus = Vector(focus)
        offset = Vector((sin(yaw) * cos(pitch), -cos(yaw) * cos(pitch), sin(pitch))) * dist
        eye = center + offset
        o.location = eye
        look(o, center)
        o.data.lens = lens
        d.focus_distance = abs((focus - eye).dot((center - eye).normalized()))
        d.aperture_fstop = fstop

    @s.cue
    def frame(i):
        yaw = 0.102
        pitch = 0.292
        center = Vector((0.0, 0.0, 2.428))
        lens = 64.68
        dist = 37.945
        focus = Vector((0, -0.44, 2.21))
        fstop = 0.341
        spread = smooth(8, 40, i)
        early = smooth(0.0, 7.1, i)
        center = (
            Vector((-0.047, -0.341, 2.042 + 0.307 * early))
            .lerp((0, -0.581, 0.037), spread)
            .lerp(center, smooth(43, 79, i))
        )
        dist = lerp(27.639, 37.07, spread) + (dist - 37.07) * smooth(43, 73, i)
        yaw = lerp(-0.172, 0.156, spread) + (-0.054) * smooth(51, 96, i)
        pitch = lerp(0.544, 0.703, spread) + (0.292 - 0.703) * smooth(41, 90, i)
        focus = (
            Vector((-0.17, -1.41, 1.732)).lerp((0, -0.34, 0.176), spread).lerp(focus, smooth(42, 82, i))
        )
        fstop += 0.168 * (1 - spread)
        rise = smooth(77, 98, i) * (1 - smooth(111, 137, i))
        center += Vector((-0.16, 0.85, 1.13)) * rise
        focus += Vector((0, 1.37, 2.175)) * rise
        dist -= rise * 5.634
        yaw -= 0.181 * rise
        pitch -= 0.087 * rise
        fstop -= rise * 0.053
        pitch += 0.0366 * smooth(211, 245, i)
        center.z -= 0.078 * smooth(211, 245, i)
        if s.shot == "main" and 91 <= i < 111:
            u = smooth(90, 112, i)
            place(
                (-0.026, 1.81, 5.945 + 0.032 * u),
                (-0.169, 1.287 + 0.19 * u, 5.93 + 0.036 * u),
                12.017 - 0.845 * u,
                -0.338 + 0.228 * u,
                0.247 - 0.062 * u,
                0.887,
                64,
            )
            return
        if 111 <= i < 134 and s.shot in ("main", "workshop"):
            u = smooth(110, 134, i)
            center = Vector((-0.208, -1.142, 3.091)).lerp((0, -0.687, 3.04), u)
            focus = Vector((0, -1.042 - 0.913 * (smooth(115, 119, i) * (1 - smooth(120, 124, i))), 3.133))
            yaw = 0.727 - 0.333 * u
            pitch = 0.171 - 0.051 * u
            dist = 9.416 - 2.289 * u
            fstop = 1.64 - 0.54 * u
            if s.shot == "main":
                # Turn just far enough to see the outside of the raised lip.
                macro = smooth(112, 122, i)
                dist -= 0.68 * macro
                center.z -= 0.062 * macro
                yaw += 0.094 * macro * (1 - smooth(124, 133, i))
                focus = Vector((0, -1.61, 3.024))
                fstop = 2.16
        if 171 <= i < 189 and s.shot in ("main", "workshop"):
            u = smooth(169, 190, i)
            center = Vector((2.46, -3.46, 1.148)).lerp((2.695, -3.488, 1.666), u)
            focus = Vector((2.446, -3.717, 1.366))
            yaw = -0.477 + u * 0.339
            pitch = 0.272 - 0.166 * u
            dist = 9.936 + 2.346 * u
            fstop = 1.54
        if s.shot == "main" and 200 <= i < 223:
            # Follow the engine at rail height, then hand the sky back to the wide.
            engine = s.scene.objects["Engine frame"]
            cart = engine.parent
            x, y, z = cart.location + cart.rotation_euler.to_matrix() @ (cart.scale * engine.location)
            u = smooth(188, 218, i)
            place(
                (x + 0.068 + 0.533 * u, y + 0.096, 1.134),
                (x, y - 0.284, z + 0.357),
                9.728 + 0.976 * u,
                0.663 - 0.251 * u,
                0.267 - 0.132 * u,
                0.638,
                63,
            )
            return
        if s.shot.startswith("turn-"):
            a = s.turn
            yaw += a
            pitch += 0.137 * abs(a)
            center.z -= 0.288 * abs(a)
            dist += 6.91 * abs(a)
            fstop += abs(a) * 0.076
        place(center, focus, dist, yaw, pitch, fstop, lens)

    return place
