"""Pink roving separates into ten independent turrets and two outer walls.
Pip is made with the same keyed geometry as the original toy, down to the eyes.
"""

from math import sin, cos, pi
from mathutils import Vector, Matrix
from wool import T, smooth
from landscape import prefix
from felting import strike, settle, Batting
from fleece import arc, pulse, hop, flyaway, OAT


def tops(parts):
    s = parts.s
    keep = parts.one("Pink palace")
    children = list(keep.children)
    act = []
    tower_rigs = []
    stars = []
    front = parts.one("The rose gate")
    middle = parts.one("North keep")
    m = parts.mount("Inner keep • foundation", middle, (0, 1.892, 0))
    act.append(parts.lift(m, 58.625, 69.25, 0.59, 0.466, 0.183))
    act.append(parts.lift(front, 59.05, 68.19, 0.65, 0.617, 0.147))
    rose = parts.one("Embroidered rose window")
    rp = rose.location.copy()
    s.track(rose)
    for j, g in enumerate([o for o in children if prefix(o) == "Rampart"]):
        t = 62.72 + j * 0.825
        act.append(parts.lift(g, t, t + 8.11, 0.631, 0.442, 0.124, 0.097 * (2 * j - 1)))
    for k, g in enumerate([o for o in children if o.name.startswith("Spindle |")]):
        walls = list(g.children)
        body = next(o for o in walls if prefix(o) == "Rosy tower")
        tiles = [o for o in walls if prefix(o) == "Cobalt felt | shingle"]
        z0 = min(obj.location.z for obj in tiles)
        center = k == 0
        x, y, z = g.location
        u = 59.734 + (abs(x) * 1.426) + (2.301 if y < 0.59 else 0.05) + (2.65 if x > 0 else 0)
        h = 10.973 if y > 2 else 8.426
        act.append(parts.lift(g, u, u + h, z + 0.587, 0.557, 0.152, 0.148 * sin(k + 1)))
        halo = Batting(s, "Rose tower " + str(k), radius=0.42)
        halo.bind(body, 0.223, 0.069, steps=7)
        decoration = []
        for obj in walls:
            n = prefix(obj)
            if n in (
                "Cobalt felt | shingle",
                "Sky pin",
                "Brass point",
                "Pennant • pin",
                "Pearl",
                "Cherry flag",
                "Padded star",
                "Star needle",
            ):
                decoration.append(obj)
            elif n == "Blanket stitch" and obj.data.splines[0].points[0].co.z > z0:
                decoration.append(obj)
        hat = parts.pivot(
            "Cobalt cap " + str(k), decoration, (0, 0, z0), ("scale", "location", "rotation_euler")
        )
        roofstart = 81.133 + 0.842 * abs(x) + (1.28 if x > 0 else 0) + (1.294 if y < 0.686 else 0)
        if center:
            roofstart = 81.44
        for o in decoration:
            n = prefix(o)
            if n == "Padded star":
                stars.append((s.track(o), Vector(o.location), o.rotation_euler.copy()))
        tower_rigs.append((hat, z0, u, roofstart, k, halo))
    # Each lancet is pushed in just behind the outer wall before the little
    # amber and indigo panes spring out, one narrow row at a time.
    for j, o in enumerate(parts.all("Arch | little")):
        s.track(o, "location", "scale")
        p = parts.home[o][0]
        a = o.rotation_euler.z
        delay = 69.24 + (j % 6) * 0.673 + (j % 11) * 0.255

        def inset(i, p=p, o=o, a=a, delay=delay):
            t = settle(i, delay, delay + 4.1, 0.227)
            o.location = p + Vector((-sin(a) * 0.221, cos(a) * 0.221, 0)) * (1 - t)
            o.scale = (0.451 + 0.549 * t, 0.82 + 0.18 * t, 0.341 + 0.659 * t)

        act.append(inset)
    # A small echo of the ten ochre stitches on the opening mat.
    rays = []
    if stars:
        hero, origin, _ = stars[0]
        axis = s.track(s.group("Sunburst • stitched", origin.copy(), hero.parent), "location")
        for j in range(10):
            a = T * j / 10
            point = s.track(s.group("Ray", (0, 0, 0), axis, rot=(0, a, 0)), "location", "scale")
            s.cord(
                "An ochre dash",
                [(0, 0, -0.095), (0.005, -0.029, 0.003), (0, 0, 0.097)],
                0.026 if j % 2 == 0 else 0.021,
                "#F8AD25" if j % 2 == 0 else "#FFE4A1",
                point,
                precision=3,
                tapers=[0.46, 1.04, 0.26],
            )
            rays.append((point, j, a))

    def pose(i):
        for f in act:
            f(i)
        # The rosette turns in its embroidered brass mount.
        bud = settle(i, 66, 74, 0.323)
        rose.location = rp + Vector((0, 0.544 * (1 - bud), 0))
        rose.rotation_euler.y = 2.162 * (bud - 1)
        rose.scale = (0.158 + 0.842 * bud, 1, 0.158 + 0.842 * bud)
        for hat, z0, u, start, k, raw in tower_rigs:
            v = settle(i, start, start + 6.755 + 0.38 * (k % 3), 0.445)
            t = smooth(start, start + 6.935, i)
            raw.pose(smooth(u + 3.44, u + 12.2, i))
            hat.location = (0.048 * (1 - t) * sin(k), 0.028 * (1 - t), z0 - 0.344 * (1 - t))
            hat.rotation_euler = (0, (1 - v) * 0.133 * cos(k * 2.162), (1 - t) * (0.65 + sin(k) * 0.4))
            d = 0.541 + 0.459 * t + 0.291 * sin(t * pi)
            hat.scale = (d, d, 0.026 + 0.974 * v)
        for star, p, r in stars:
            u = settle(i, 88.125, 92.95, 0.594)
            star.location = p + Vector((0, 0, -0.366 * (1 - u) + 0.311 * strike(i, 91.778, 2.738, 2.06)))
            star.rotation_euler = (r.x, r.y + 1.637 * (1 - u), r.z + 3.033 * (1 - u))
            scale = 0.011 + 0.989 * u + 0.323 * strike(i, 92.12, 2.363, 2.561)
            star.scale = (scale, scale, scale)
        if stars:
            axis.location = hero.location
        for ray, j, a in rays:
            k = i - (j % 2) * 0.985
            u = smooth(91.94, 96.34, k)
            v = smooth(92.213, 94.3, k) * (1 - smooth(95.1, 97.84, k))
            r = (0.286 + 0.247 * u) * smooth(91.8, 93.062, k) * (1 - smooth(97.39, 97.97, k))
            ray.location = (r * sin(a), -0.062 * v, r * cos(a))
            sc = 0.001 + v * (1.17 if j % 2 == 0 else 0.773)
            ray.scale = (sc, sc, sc)

    return pose


def transform(obj):
    return Matrix.LocRotScale(obj.location, obj.rotation_euler, obj.scale)


def pip(parts):
    s = parts.s
    root = parts.one("Pip • mail carrier")
    body = parts.one("Coat pivot")
    neck = parts.one("Neck")
    head = parts.one("Biscuit head")
    coat = parts.one("Jade coat")
    cap = parts.one("Post office cap")
    hatHome = cap.location.copy()
    hatRot = cap.rotation_euler.copy()
    s.track(cap)
    raw = Batting(s, "Pip • loose cream", radius=0.618)
    raw.bind(head, 0.428, 0.078)
    # The short, trimmed facial nap must be hidden by untrimmed ivory roving
    # until the last press. The extra batting tucks physically inside the head.
    mask = s.track(
        s.puff(
            "Untrimmed wool",
            (0, -0.009, 0.385),
            (0.699, 0.601, 0.626),
            "#F8E2C5",
            neck,
            taper=0.077,
            shape=0.976,
            wobble=0.051,
            sides=56,
            fuzz="down",
            length=0.928,
            density=1.648,
        ),
        "scale",
    )
    veil = Batting(s, "Card the cheeks", radius=0.643)
    veil.bind(mask, 0.398, 0.065)
    cloth = Batting(s, "Pip • blue-green", radius=0.468)
    cloth.bind(coat, 0.277, 0.064)
    s.track(neck, "location", "scale")
    s.track(body, "scale")
    items = [o for o in neck.children if prefix(o) in ("Blush", "Muzzle", "Nose", "Smile", "Snout")]
    detail = parts.pivot("Embroidered smile", items, (0, -0.57, 0.287))
    ears = parts.all("Ear base")
    for o in ears:
        s.track(o, "location", "scale")
    eyes = parts.all("Blink")
    for o in eyes:
        s.track(o, "location")
    shoes = []
    for j, foot in enumerate(parts.all("Boot & foot")):
        shoes.append(parts.lift(foot, 128.17 + 1.51 * j, 133.32 + 1.27 * j, 0.698, 0.549, 0.119))
    scarf = parts.one("Persimmon scarf")
    s.track(scarf, "scale", "rotation_euler")
    centre = Vector((4.012, -3.318, 0.975))
    start = Vector((10.449, -3.87, 2.268))
    traces = [
        flyaway(s, "Cloud of yarn", OAT if j != 2 else "#408D90", 1410 + j, count=278) for j in range(4)
    ]

    def pose(i):
        for f in shoes:
            f(i)
        # The body's hips are under the work. Compensate the neck locally, so
        # that the real head can travel into view as the last loose lock.
        hit = 128
        pressed = pulse(i, hit)
        release = hop(i, hit)
        arrive = smooth(113.15, 124.32, i)
        p = arc(start, centre, arrive, 0.98)
        p.z -= 0.286 * pressed - 0.069 * release - 0.113 * strike(i, 122.983, 2.878, 2.66)
        rise = settle(i, 129.22, 139.62, 0.376)
        lap = smooth(128.418, 137.622, i)
        body.location.z -= 1.967 * (1 - lap)
        body.scale = (0.916 + 0.084 * lap, 0.861 + 0.139 * lap, 0.657 + 0.343 * lap)
        parent = transform(root) @ transform(body)
        s0 = parts.home[neck][0]
        final = parent @ s0
        free = p - Vector((0, 0, 0.413))
        neck.location = parent.inverted() @ free.lerp(final, rise)
        neck.scale = (
            1 + 0.144 * (1 - lap) + 0.481 * (1 - arrive) + 0.089 * pressed,
            0.955 + 0.045 * lap,
            0.903 + 0.097 * lap - 0.238 * (1 - arrive) - 0.166 * pressed,
        )
        neck.rotation_euler.y += -0.152 * (1 - arrive) + 0.045 * pressed
        impact = (0.036, -0.144, 0.727)
        raw.pose(smooth(126.611, 137.783, i), impact, 0.323 * pressed)
        d = smooth(128.27, 137.86, i)
        veil.pose(d, impact, 0.326 * pressed)
        mask.scale = (1 - 0.32 * d, 1 - 0.368 * d, 1 - 0.32 * d)
        cloth.pose(smooth(129.706, 139.38, i))
        tip = (parent @ transform(neck) @ transform(head)) @ Vector(
            (impact[0], impact[1], impact[2] - 0.306 * pressed)
        )
        for j, g in enumerate(ears):
            q = j * 2.22
            f = settle(i, 133.542 + q, 140.82 + q, 0.533)
            target = parts.home[g][0]
            g.location = (target.x * f, target.y + 0.064 * (1 - f), 0.409 + (target.z - 0.409) * f)
            g.rotation_euler.y += (-1 if j == 0 else 1) * 1.372 * (1 - f)
            g.scale = (0.69 + 0.31 * f, 0.76 + 0.24 * f, 0.345 + 0.655 * f)
        for j, g in enumerate(eyes):
            q = settle(i, 136.82 + 2 * j, 140.943 + 2 * j, 0.47)
            g.location = parts.home[g][0] + Vector((0, 0.366 * (1 - q), 0.094 * (1 - q)))
        d = smooth(135.781, 140.77, i)
        detail.location = parts.home[detail][0] + Vector((0, 0.364 * (1 - d), 0))
        detail.scale = (0.69 + 0.31 * d, 1, 0.69 + 0.31 * d)
        # The hat flies from the right, goes just past the forehead and settles.
        hat = settle(i, 136.776, 145.88, 0.278)
        cap.location = arc((4.77, -0.326, 2.79), hatHome, hat, 0.566)
        cap.location.z += 0.164 * strike(i, 147.372, 1.39, 2.543)
        cap.rotation_euler = (
            hatRot.x + 0.29 * (1 - hat),
            hatRot.y + 2.135 * (1 - hat),
            hatRot.z - 0.59 * (1 - hat),
        )
        cap.scale = (1.0, 1.0, 1 - 0.27 * strike(i, 146.0, 1.13, 1.42))
        ks = settle(i, 132.4, 139.661, 0.278)
        scarf.scale = (0.31 + 0.69 * ks, 0.44 + 0.56 * ks, 0.66 + 0.34 * ks)
        scarf.rotation_euler.z = 1.274 * (ks - 1)
        for j, obj in enumerate(traces):
            u = smooth(110.87 + j * 2.206, 124.182 + 1.518 * j, i)
            end = smooth(125.8 + j * 0.764, 132.84 + j * 0.486, i)
            dest = centre + Vector((0.149 * j - 0.163, 0.061, 0.122))
            obj.location = arc(start, dest, u, 0.216 + 0.311 * j).lerp((4.0, -3.25, -0.649), end)
            obj.rotation_euler = (j * 0.76, 0.661 + j * 1.004 + 4.612 * u, 0.294)
            obj.scale = (0.709 + 0.456 * (1 - u) - 0.545 * end, 0.686 - 0.603 * end, 0.728 - 0.644 * end)
        return tip

    return pose
