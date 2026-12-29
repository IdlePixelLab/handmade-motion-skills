"""The original diorama, re-rigged at its seams. All times are zero-based poses."""

from math import sin, cos, pi
from mathutils import Vector
from wool import lerp, smooth, T
from felting import settle, Batting
from fleece import surface_group, arc
from mailrail import Rail


def prefix(o):
    return o.name.split(".")[0]


class Parts:
    def __init__(self, s):
        self.s = s
        self.objects = list(s.scene.objects)
        self.roots = [o for o in self.objects if o.parent is None]
        self.home = {o: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in self.objects}

    def grab(self, *labels):
        return [o for o in self.roots if prefix(o) in labels]

    def all(self, *labels):
        return [o for o in self.objects if prefix(o) in labels]

    def one(self, name):
        return self.s.scene.objects[name]

    def pivot(self, name, children, point=(0, 0, 0), props=("location", "scale")):
        children = list(children)
        assert children, name
        parent = children[0].parent
        o = self.s.track(self.s.group(name, point, parent), *props)
        for obj in children:
            assert obj.parent == parent
            obj.parent = o
            obj.location -= Vector(point)
        self.home[o] = (o.location.copy(), o.rotation_euler.copy(), o.scale.copy())
        return o

    def mount(self, name, obj, point=(0, 0, 0), props=("location", "scale")):
        return self.pivot(name, [obj], point, props)

    def lift(self, obj, on, off, below=0.18, side=0.67, extra=0, bend=None):
        """Unroll a piece around its base, slacking a little after it stands."""
        s = self.s
        s.track(obj, "location", "scale")
        p, rot, z = self.home[obj]
        if bend:
            s.track(obj, "rotation_euler")

        def do(i):
            b = smooth(on, off, i)
            rise = settle(i, on, off, 0.335)
            obj.location = (p.x, p.y, p.z - (1 - b) * below)
            fat = side + (1 - side) * b + extra * sin(pi * b) - 0.31 * (rise - b)
            obj.scale = (z.x * fat, z.y * fat, z.z * (0.025 + 0.975 * rise))
            if bend:
                obj.rotation_euler = (rot.x, rot.y + bend * (1 - rise), rot.z)

        return do


def valley(parts):
    s = parts.s
    hills = parts.grab("Folded hills")
    seams = parts.grab("Hill | seam")
    funcs = []
    for k, o in enumerate(hills):
        start = 21.5 + abs(o.location.x) * 0.399 + (2.35 if k >= 5 else 0)
        objs = [o]
        if k >= 5 and seams:
            objs.append(seams[k - 5])
        g = parts.pivot("Valley • %02d" % k, objs, (o.location.x, o.location.y, 0))
        funcs.append(parts.lift(g, start, start + 9.3, 0.24, 0.93, extra=0.08))
    lawn = parts.one("Castle lawn")
    funcs.append(parts.lift(lawn, 20, 29, 0.139, 0.109, 0.087))
    stop = parts.one("Post stop")
    funcs.append(parts.lift(stop, 106, 117, 0.14, 0.165, 0.095))
    clouds = []
    for j, o in enumerate(parts.grab("Combed cloud")):
        clouds.append((s.track(o, "location", "scale"), o.location.copy(), j))
    balloon = s.track(parts.one("Lantern balloon"), "scale")
    prior = balloon.scale.copy()

    def pose(i):
        for f in funcs:
            f(i)
        for obj, p, k in clouds:
            a = smooth(20 + k * 2.23, 45 + k * 2.63, i)
            # Little wisps roll in from above the cut line of the set.
            d = 1 if k > 1 else -1
            obj.location = (p.x + d * 5.78 * (1 - a), p.y, p.z + 4.927 * (1 - a) - 0.28 * sin(pi * a))
            obj.scale = (1 + 0.93 * (1 - a), 1 - 0.33 * (1 - a), 0.36 + 0.64 * a)
        fly = settle(i, 87, 113, 0.257)
        balloon.location.x += 1.724 * (1 - fly)
        balloon.location.z -= 7.66 * (1 - fly)
        balloon.rotation_euler.y += 0.32 * sin(fly * T)
        balloon.scale = (prior.x * (0.78 + 0.22 * fly), prior.y, prior.z * (0.89 + 0.11 * fly))

    return pose


def brook(parts):
    s = parts.s
    strips = parts.grab("Water • felt strip", "Current")
    front = surface_group(s, "Unroll the stream", strips, "brook")
    bits = []
    for o in parts.grab("Wavelet", "Pad", "Blossom"):
        t = 38.6 + abs(o.location.x + 2.74) * 1.51
        bits.append(parts.lift(o, t, t + 4.03, 0.383, 0.51, 0.19))
    g = parts.one("Star bridge")
    items = list(g.children)
    for o in items:
        key = prefix(o)
        if key == "Plank":
            delay = abs(o.location.y) * 0.02 + (o.location.y + 0.862) * 2.53
            bits.append(
                parts.lift(
                    o, 41.3 + delay, 45.71 + delay, 0.596, 0.854, 0.087, bend=0.13 * cos(9 * o.location.y)
                )
            )
        elif key == "Underlay":
            bits.append(parts.lift(o, 41, 47, 0.39, 0.468))
        elif key == "Post":
            delay = (o.location.y + 0.84) * 1.57
            bits.append(parts.lift(o, 45 + delay, 48.98 + delay, 0.394, 0.72))
        elif key == "Cap":
            delay = (o.location.y + 0.84) * 1.57
            bits.append(parts.lift(o, 46 + delay, 49.78 + delay, 1.14, 0.46, 0.24))
        elif key == "Handrail":
            bits.append(parts.lift(o, 47, 52, 0.211, 0.42))
    for j, o in enumerate(parts.grab("Paver")):
        bits.append(parts.lift(o, 46 + j * 0.72, 50 + j * 0.72, 0.18, 0.46))
    bank = shoreline(s)

    def pose(i):
        bank(i)
        front.default_value = lerp(-0.83, 7.187, smooth(35.02, 47.86, i))
        for f in bits:
            f(i)

    return pose


def grove(parts):
    s = parts.s
    actions = []
    for n, o in enumerate(parts.grab("Topiary")):
        x, y, z = o.location
        arrival = (31 if y > 2 else 100) + abs(x + 3.44) * 0.775 + n * 0.3
        actions.append(parts.lift(o, arrival, arrival + 6.085, 0.57, 0.674, 0.26, 0.205 * sin(x)))
    hedge = parts.grab("Hedge")
    for j in range(10):
        batch = [o for o in hedge if j == max(0, min(9, int((parts.home[o][0].x + 8.0) / 1.6)))]
        if not batch:
            continue
        x = sum(o.location.x for o in batch) / len(batch)
        y = sum(o.location.y for o in batch) / len(batch)
        g = parts.pivot("Border foliage " + str(j), batch, (x, y, 0))
        start = 45.677 + 0.878 * j
        actions.append(parts.lift(g, start, start + 6.14, 0.21, 0.748, 0.256))
    for j, o in enumerate(parts.grab("Border")):
        x, y, z = o.location
        start = (105.11 + abs(6.6 - x) * 0.791) if y > -2 else 117.984 + abs(6.1 - x) * 0.938
        actions.append(parts.lift(o, start, start + 6.386, z + 0.201, 0.893, 0.11, bend=0.218 * sin(x)))
    grass = parts.grab("Grass")
    for j in range(7):
        batch = [o for o in grass if j == max(0, min(6, int((parts.home[o][0].x + 7.0) / 2.0)))]
        if not batch:
            continue
        g = parts.pivot("First leaves %d" % j, batch, (2 * j - 6, -2.7, 0))
        actions.append(parts.lift(g, 23 + j, 30 + j, 0.086, 0.859))
    blossoms = []
    for j, g in enumerate(parts.grab("Cherry")):
        side = 1 if g.location.x > 0 else -1
        start = 102.43 if side > 0 else 105.83
        s.track(g, "location", "scale", "rotation_euler")
        children = list(g.children)
        buds = [o for o in children if prefix(o) in ("Leaf", "Blossom", "Crown • sprays")]
        crowns = [o for o in children if prefix(o) == "Wool crown"]
        for q, crown in enumerate(crowns):
            # Each large blossom grows from the fork of an actual sewn branch.
            s.track(crown, "location", "scale")
            fluff = Batting(s, "Cotton candy " + str(j) + "." + str(q), radius=0.49)
            fluff.bind(crown, 0.22, 0.043, steps=7)
            blossoms.append((crown, start + 1.2 + q * 0.616, fluff))
        for q, o in enumerate(buds):
            t = start + 7.28 + q * 0.179
            s.track(o, "scale", "location")
            a = parts.home[o][0].copy()

            def bloom(i, o=o, t=t, a=a):
                u = settle(i, t, t + 3.74, 0.525)
                v = 0.008 + 0.992 * u
                o.scale = (v, v, v)
                o.location = a + Vector((-0.144 * a.x, 0.394, 0.166 * (2.971 - a.z))) * (1 - u)

            actions.append(bloom)
        g0 = parts.home[g]

        def grow(i, start=start, side=side, g=g, g0=g0):
            u = settle(i, start, start + 8.935, 0.33)
            v = smooth(start, start + 8.35, i)
            z = g0[2].x
            g.scale = (z * (0.498 + 0.502 * v), z * (0.67 + 0.33 * v), z * (0.043 + 0.957 * u))
            g.location = (g0[0].x, g0[0].y, -0.301 * (1 - v))
            g.rotation_euler.y = -side * 0.155 * (1 - u)

        actions.append(grow)

    def pose(i):
        for f in actions:
            f(i)
        for o, start, flt in blossoms:
            a = settle(i, start, start + 6.07, 0.236)
            p = parts.home[o][0]
            o.location = (p.x * a, p.y * a, lerp(1.342, p.z, a))
            w = 0.079 + 0.921 * a
            o.scale = (w, w, w)
            flt.pose(smooth(start + 2, start + 10, i))

    return pose


def railbed(parts):
    s = parts.s
    geo = parts.grab("Walk border")
    rolling = surface_group(s, "Stitch by stitch", geo, "flow") if geo else None
    ties = []
    for obj in parts.grab("Rail tie"):
        x = obj.location.x
        start = 112.7 + smooth(-10, 11, x) * 21.33
        ties.append(parts.lift(obj, start, start + 3.08, 0.195, 0.51, 0.064, 0.34))
    lines = parts.grab("Timber rail", "Rail • highlight")
    for o in lines:
        s.track(o.data, "bevel_factor_end")
        s.track(o, "location")
    road = Rail()
    points = []
    for j in [-1, 1]:
        o = s.track(s.group("Moving stitch • " + str(j)), "location", "rotation_euler")
        s.puff("A copper loop", (0, 0, 0), (0.278, 0.125, 0.127), "#BF7349", o, fuzz="soft", density=2.677)
        for k in range(4):
            p = [
                ((k - 1.5) * 0.071 + 0.008 * sin(a * 2), 0.125 * cos(a), 0.126 * sin(a))
                for a in [T * n / 20 for n in range(20)]
            ]
            s.cord("Twist", p, 0.018, "#F6B452", o, cyclic=True)
        points.append((j, o))

    def pose(i):
        for f in ties:
            f(i)
        u = smooth(115.05, 139.04, i)
        for obj in lines:
            obj.data.bevel_factor_end = max(0.0001, u)
            obj.location.z = -0.31 * (1 - smooth(114.3, 117, i))
        if rolling:
            rolling.default_value = road.at(-10.3 + 23.78 * u)[0] - 0.58
        for d, g in points:
            t = -10.3 + 23.78 * u
            x, y, a = road.at(t, d * 0.472)
            g.location = (x, y, 0.189 - 0.446 * smooth(137, 141, i))
            g.rotation_euler = (6.8 * t, 0, a)

    return pose


def shoreline(s):
    """Make the river come from two banks of pebbles, down and hand-felted reeds."""
    from meadow import blossom

    bank = []
    for k, (x, y, dx) in enumerate([(-7.588, -0.288, 1), (3.557, 0.403, -1)]):
        g = s.track(s.group("Reed bed", (x, y, 0)), "location", "scale")
        for n, (a, b, r, c) in enumerate(
            [
                (-0.261, 0.074, 0.476, "#4F8448"),
                (-0.339, -0.201, 0.342, "#98A547"),
                (0.068, 0.166, 0.408, "#478451"),
                (0.073, -0.154, 0.268, "#D1A372"),
                (0.337, -0.243, 0.163, "#D4B797"),
                (-0.087, -0.341, 0.171, "#729E53"),
            ]
        ):
            s.puff(
                "Woolly pebble",
                (a * dx, b, r * 0.439),
                (r, r * 0.777, r * 0.744),
                c,
                g,
                shape=0.862,
                wobble=0.065,
                fuzz="soft",
                length=0.788,
                density=0.67,
                sides=23,
            )
        for n in range(6):
            p = sin(2.02 * n)
            s.puff(
                "Water iris",
                (dx * (-0.08 + 0.148 * p), -0.131, 0.471 + 0.118 * cos(n)),
                (0.078, 0.052, 0.376 + (n % 3) * 0.061),
                "#83A93D" if n % 2 else "#407738",
                g,
                rot=(0.084 * p, 0.764 * p, 0.26 * n),
                taper=0.44,
                fuzz="pressed",
                length=0.61,
                sides=16,
            )
        for n in (0, 1):
            top = (dx * (-0.235 + 0.32 * n), -0.056, 1.135 - n * 0.17)
            s.cord(
                "Bulrush stem",
                [(0, -0.071, 0.205), (dx * (n - 0.72) * 0.092, -0.05, 0.61), top],
                0.019,
                "#4A7537",
                g,
                precision=3,
            )
            s.puff(
                "Bulrush",
                (top[0], top[1], top[2] - 0.064),
                (0.055, 0.049, 0.161),
                "#A55D35",
                g,
                rot=(0.024, dx * (n - 0.45) * 0.355, 0),
                fuzz="soft",
                length=0.63,
                sides=16,
            )
        for n in (-1, 1):
            blossom(
                s,
                g,
                (-0.115 + dx * n * 0.176, -0.322, 0.331 + 0.104 * n),
                0.113,
                "#FFF2C9" if n < 0 else "#FB7972",
                spin=0.475 * n,
                lean=-0.53,
            )
        bank.append((g, 40.693 + 1.854 * k, x, y))
    beads = []
    for k in range(9):
        sign = 1 if k % 2 else -1
        a = 0.226 + k * 2.736
        dest = Vector((-2.718 + sign * (0.517 + 0.466 * k), -0.951 + 0.407 * sin(a), 0.097))
        knot = s.track(
            s.puff(
                "Water bead",
                (-2.74, -0.915, 0.376),
                0.118 + 0.047 * sin(a),
                ["#8EDFE3", "#37ADC7", "#DEEFD4"][k % 3],
                fuzz="wool",
                length=0.588,
                density=1.07,
                sides=18,
            ),
            "location",
            "scale",
        )
        beads.append((knot, dest, a, k * 0.449))

    def pose(i):
        for g, start, x, y in bank:
            u = settle(i, start, start + 5.56, 0.492)
            g.location = (x, y, -0.146 * (1 - u))
            g.scale = (0.596 + 0.404 * u, 0.708 + 0.292 * u, 0.066 + 0.934 * u)
        for obj, d, a, delay in beads:
            f = smooth(35.74 + delay, 41.676 + delay, i)
            obj.location = arc((-2.74, -0.847, 0.496), d, f, 0.736 + 0.385 * cos(a))
            obj.location.z -= 0.946 * (1 - smooth(34.7, 36.23, i)) + 0.547 * smooth(
                41.212 + delay, 44.326 + delay, i
            )
            obj.scale = (1 - 0.292 * f, 1 - 0.165 * f, 1 + 0.328 * sin(f * pi) - 0.514 * f)

    return pose
