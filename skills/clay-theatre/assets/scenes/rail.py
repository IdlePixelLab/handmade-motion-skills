"""Railway rolled from two strings. Use arc length for the axles and drawbars."""

from math import cos, sin, pi, atan2
from travel import distance, at, circuit
from clay import smooth, clamp, rand
from knead import flow
from press import (
    seal,
    cream,
    vanilla,
    red,
    gold,
    rasp,
    lemon,
    sky,
    aqua,
    plum,
    ivory,
    sea,
    bark,
    night,
)

GAUGE = 0.281
DECK = 0.164


def track(s):
    hub = s.group("Around the kingdom", (0.0, 0.0, 0))
    for j, c in enumerate([-1, 1]):
        pts = []
        for k in range(321):
            x, y, angle = at(circuit * (k / 320 - 0.5), GAUGE * c)
            pts.append((x, y, 0.113 + 0.003 * sin(k * 0.31)))
        wire = s.cord("Coil · polished rail", pts, 0.052, "#D18B50", hub, kind="foil", roundness=3)
        flow(s, wire, 134.6 + j * 1.5, 171.7 + j * 1.5)
    sticks = []
    R = rand("Timbers")
    for j in range(106):
        x, y, a = at(circuit * ((j + 0.25) / 106 - 0.5))
        o = s.block(
            "Caramel sleeper",
            (x, y, 0.038),
            (0.094, 0.423, 0.047),
            bark if j % 3 else "#A54A34",
            hub,
            (0, 0, a + R.uniform(-0.025, 0.025)),
            bevel=0.046,
        )
        s.track(o, "scale", "location")
        sticks.append((o, (j + 0.25) / 106))

    @s.cue
    def wake(i):
        lead = 1.038 * smooth(131, 169, i) - 0.038
        for obj, u in sticks:
            q = smooth(-0.03, 0.004, lead - u)
            obj.scale = (0.0002 + 0.9998 * q, 0.0002 + 0.9998 * q, 1 + 0.32 * sin(pi * q))
            obj.location.z = 0.038 - 0.151 * (1 - q) + 0.1 * sin(pi * q)


def chassis(s, car, trailer=0):
    # Axle positions relative to each body. Wheels run on the rail heads.
    wheels = []
    rods = []
    axle = (
        [(-0.561, 0.184), (0.561, 0.184)] if trailer else [(-0.616, 0.243), (0.038, 0.243), (0.695, 0.176)]
    )
    for k, (x, r) in enumerate(axle):
        s.roller("Axle", (x, -0.297, r), (x, 0.297, r), 0.064, night, car, sides=14)
        for d in (-1, 1):
            w = s.group("Turning wheel", (x, GAUGE * d, r), car)
            s.track(w, "rotation_euler")
            wheels.append((w, r))
            s.tablet(
                "Wheel",
                (0, 0.085, 0),
                r,
                0.17,
                night,
                w,
                edge=0.039,
                rot=(pi / 2, 0, 0),
                sides=28,
                wobble=0.004,
            )
            s.loop("Tyre", (0, 0.062 * d, 0), r * 0.886, 0.021, gold, w, axis="y", n=24, kind="foil")
            s.ball(
                "Hub plate",
                (0, 0.084 * d, 0),
                (r * 0.764, 0.036, r * 0.764),
                red if k != 2 and not trailer else sea,
                w,
                sides=20,
            )
            s.ball("Axle cap", (0, 0.111 * d, 0), (r * 0.312, 0.032, r * 0.312), gold, w, sides=16)
            if trailer or k == 2:
                spokes = []
                for f in range(6):
                    spokes.append(
                        [
                            (sin(f * pi / 3) * r * t, d * 0.115, cos(f * pi / 3) * r * t)
                            for t in (0.29, 0.67)
                        ]
                    )
                s.cords("Spokes", spokes, 0.013, cream, w, roundness=1)
            else:
                s.ball("Crankpin", (0, d * 0.127, 0.104), 0.037, lemon, w, sides=13)
    if not trailer:
        for sign in (-1, 1):
            rod = s.group("Link", (-0.616, sign * 0.43, 0.243), car)
            s.roller(
                "Connecting rod", (-0.04, 0.0, 0), (0.694, 0, 0), 0.037, ivory, rod, kind="foil", sides=12
            )
            for x in (0, 0.654):
                s.ball("Button", (x, 0, 0), (0.054, 0.044, 0.054), gold, rod, sides=12)
            s.track(rod, "location")
            rods.append(rod)

    @s.cue
    def rolling(i):
        u = distance(i)
        for w, r in wheels:
            w.rotation_euler.y = u / r
        for o in rods:
            o.location.x = -0.616 + sin(u / 0.243) * 0.104
            o.location.z = 0.243 + cos(u / 0.243) * 0.104

    return car


def light(s, p, r, root, c=gold):
    s.ball("Headlight", p, (r * 0.957, r, r), c, root, kind="light")


def cab(s, car):
    chassis(s, car)
    s.block("Engine frame", (-0.012, 0, 0.397), (1.087, 0.328, 0.103), plum, car, bevel=0.059)
    s.block("Running board", (-0.016, 0, 0.483), (1.087, 0.381, 0.069), red, car, bevel=0.052)
    s.block("Gold trim", (-0.052, 0, 0.542), (1.059, 0.385, 0.026), gold, car, bevel=0.024)
    # Lacquer-red cab with portholes punched in both sides.
    s.block("Strawberry cab", (-0.639, 0, 0.881), (0.402, 0.35, 0.452), red, car, bevel=0.101)
    s.ball("Striped canopy", (-0.631, 0, 1.307), (0.521, 0.475, 0.113), gold, car, shape=0.583)
    s.ball("Roof", (-0.639, 0.0, 1.349), (0.541, 0.497, 0.136), sea, car, shape=0.592)
    for d in (-1, 1):
        s.ball("Window", (-0.636, 0.339 * d, 1.014), (0.226, 0.059, 0.226), night, car)
        s.loop("Porthole", (-0.636, 0.384 * d, 1.014), 0.227, 0.031, cream, car, axis="y", n=32)
        s.ball("Reflection", (-0.69, 0.39 * d, 1.079), (0.122, 0.029, 0.103), sky, car)
        s.ball("Light inside", (-0.614, 0.394 * d, 0.975), (0.115, 0.029, 0.116), lemon, car, kind="light")
        s.block("Sill", (-0.64, d * 0.339, 0.691), (0.299, 0.036, 0.029), gold, car, bevel=0.025)
        s.roller(
            "Boiler handrail",
            (-0.242, 0.369 * d, 0.603),
            (0.942, 0.369 * d, 0.603),
            0.023,
            gold,
            car,
            kind="foil",
            sides=12,
        )
    # Split boiler with candy-colored bands and a front medallion.
    s.tablet(
        "Enamel boiler",
        (-0.364, 0, 0.828),
        0.336,
        1.292,
        "#068290",
        car,
        rot=(0, pi / 2, 0),
        edge=0.108,
        kind="enamel",
    )
    for j, x in enumerate([-0.178, 0.104, 0.51, 0.804, 0.903]):
        s.loop(
            "Brass band",
            (x, 0, 0.828),
            0.333 if j < 4 else 0.284,
            0.034 if j != 3 else 0.049,
            gold,
            car,
            axis="x",
            kind="foil",
        )
    s.tablet(
        "Front drum", (0.844, 0, 0.828), 0.286, 0.151, plum, car, rot=(0, pi / 2, 0), edge=0.057, sides=32
    )
    seal(
        s,
        "Un petit soleil",
        (1.01, 0, 0.83),
        0.195,
        lemon,
        car,
        rot=(0, 0, pi / 2),
        depth=0.065,
        kind="light",
    )
    s.ball("Dome", (0.064, 0, 1.193), (0.148, 0.147, 0.184), rasp, car, shape=0.747, taper=0.118)
    s.loop("Dome rim", (0.064, 0.0, 1.134), 0.136, 0.026, gold, car, n=24)
    s.ball("Whistle", (-0.079, 0.0, 1.266), 0.059, gold, car)
    s.lathe(
        "Little chimney",
        (0.635, 0.0, 1.064),
        [
            (0.158, 0),
            (0.196, 0.03),
            (0.185, 0.096),
            (0.114, 0.126),
            (0.127, 0.255),
            (0.183, 0.338),
            (0.216, 0.431),
            (0.196, 0.497),
            (0.141, 0.507),
        ],
        red,
        car,
        sides=29,
    )
    for z, r in [(1.153, 0.169), (1.377, 0.18), (1.517, 0.201)]:
        s.loop("Copper rim", (0.635, 0, z), r, 0.035, gold, car, n=32)
    s.ball("Mouth", (0.635, 0.0, 1.561), (0.161, 0.153, 0.022), plum, car)
    s.ball("Lantern base", (0.996, 0, 1.114), (0.156, 0.14, 0.146), gold, car)
    light(s, (1.092, 0, 1.12), 0.111, car, vanilla)
    s.block("Pilot", (1.078, 0.0, 0.282), (0.161, 0.395, 0.111), red, car, rot=(0, -0.439, 0), bevel=0.071)
    for j in range(-2, 3):
        s.roller("Strut", (1.259, 0.145 * j, 0.208), (1.117, 0.128 * j, 0.43), 0.028, gold, car, sides=12)
    for d in (-1, 1):
        s.ball("Bumper", (1.108, 0.228 * d, 0.46), 0.086, night, car)


def carriages(s, car, j):
    chassis(s, car, j)
    coat = [rasp, sea][j - 1]
    stripe = [aqua, red][j - 1]
    s.block("Lower chassis", (0.0, 0, 0.365), (0.827, 0.321, 0.088), night, car, bevel=0.059)
    s.block("Body", (0.0, 0, 0.546), (0.84, 0.345, 0.183), coat, car, bevel=0.079)
    s.block("Window line", (0.0, 0, 0.684), (0.867, 0.37, 0.043), gold, car, bevel=0.042)
    s.block("Cabin", (0.0, 0, 0.898), (0.794, 0.314, 0.239), cream, car, bevel=0.105)
    for d in (-1, 1):
        for q in (-1, 0, 1):
            x = q * 0.477
            for n, col in enumerate((stripe, night, sky if (q + j) % 2 else lemon)):
                w = 0.416 - n * 0.06
                s.ball(
                    "Round window",
                    (x, d * (0.306 + 0.026 * n), 0.89),
                    (w / 2, 0.033, 0.214 - n * 0.023),
                    col,
                    car,
                    shape=0.598,
                    kind="light" if n == 2 and col == lemon else "clay",
                    sides=18,
                )
            s.block("Astragal", (x, 0.386 * d, 0.89), (0.015, 0.017, 0.175), ivory, car, bevel=0.013)
            seal(s, "Tickets", (x, d * 0.35, 0.54), 0.103, cream, car, angle=j * 0.138, depth=0.024, soft=1)
        s.ball("Lamp", (0.0, d * 0.112, 0.887), 0.09, gold, car)
    s.ball("Roof moulding", (0, 0, 1.105), (0.913, 0.421, 0.092), gold, car, shape=0.552, sides=28)
    s.ball("Round roof", (0, 0, 1.16), (0.919, 0.439, 0.139), stripe, car, shape=0.62, sides=32)
    s.ball("Clerestory", (-0.018, 0.0, 1.274), (0.647, 0.246, 0.066), coat, car, shape=0.627, sides=24)
    for d in (-1, 1):
        s.ball("Connector", (0.856 * d, 0, 0.416), (0.119, 0.122, 0.098), plum, car)


def train(s):
    parts = []
    for j, u in enumerate([0, -2.142, -4.132]):
        cart = s.track(s.group(["Express", "Sweet carriage", "Tea carriage"][j]))
        if not j:
            cab(s, cart)
        else:
            carriages(s, cart, j)
        parts.append((cart, u))
    couplers = [
        s.track(s.ball("Concertina", (0, 0, 0.56), (0.351, 0.097, 0.074), night, sides=16)) for j in (1, 2)
    ]

    @s.cue
    def conduct(i):
        travel = distance(i)
        t = 0.0001 + 0.9999 * smooth(145, 154, i)
        for j, (cart, u) in enumerate(parts):
            x, y, a = at(travel + u, -0.036)
            cart.location = (x, y, DECK - 0.9 * (1 - t) + 0.009 * cos(28 * (travel + u)))
            cart.rotation_euler = (
                0.018 * sin(travel * 7 - j * 1.6),
                0.014 * sin(travel * 13.47 + j * 2.31),
                a,
            )
            cart.scale = (t, t, t)
            if j:
                pt = parts[j - 1][0]
                con = couplers[j - 1]
                con.location = (pt.location + cart.location) * 0.5
                con.location.z += 0.41 * t
                con.rotation_euler.z = atan2(
                    pt.location.y - cart.location.y, pt.location.x - cart.location.x
                )
                con.scale = (t, t, t)

    steam = []
    R = rand("Steam bubbles")
    for f in range(157, 264, 4):
        x, y, a = at(distance(f) + 0.636, -0.015)
        steam.append(
            (
                s.track(
                    s.ball(
                        "Puff",
                        (x, y, 1.683),
                        (1.05, 0.885, 1.07),
                        vanilla,
                        shape=0.899,
                        sides=20,
                        wobble=0.084,
                    )
                ),
                x,
                y,
                a,
                f,
                R.uniform(0.927, 1.175),
            )
        )

    @s.cue
    def puffs(i):
        for o, x, y, a, f, k in steam:
            u = clamp((i - f) / 13.0)
            r = (
                (0.001 + 0.13 * smooth(0, 0.189, u) + 0.039 * sin(pi * u))
                * (1.0 - 0.999 * smooth(0.53, 1, u))
                * k
            )
            o.location = (
                x - 0.43 * u * cos(a) - 0.051 * sin(9 * u),
                y - 0.556 * u * sin(a) + 0.075 * sin(3 * u * k),
                1.702 + 1.139 * u * k,
            )
            o.rotation_euler = (u * 1.53, k * u * 3, 0.2 * u)
            o.scale = (r, r, r * (1.23 - 0.27 * sin(pi * u)))
