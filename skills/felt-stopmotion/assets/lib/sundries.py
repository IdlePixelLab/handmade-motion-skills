"""Small reusable handwork for the theatre. All faces point to -Y before posing."""

from wool import clamp, rand, ring, softened, star2

cream = "#FFE9BC"
flax = "#F6D18D"
honey = "#F3A734"
scarlet = "#D73A33"
cherry = "#A72C3B"
ink = "#3C2330"
midnight = "#1B395B"


def button(s, parent, loc, size, c=flax, thread=cherry, name="Wood button"):
    root = s.group(name, loc, parent)
    s.puff(
        "Turned disc", (0, 0, 0), (size, size * 0.34, size), c, root, shape=0.69, fuzz=None, kind="plain"
    )
    s.cord(
        "Raised rim", ring((0, -0.267 * size, 0), 0.745 * size, 32, "y"), size * 0.066, c, root, cyclic=True
    )
    for sign in (-1, 1):
        s.puff(
            "Button eye",
            (sign * 0.316 * size, -0.336 * size, 0),
            (size * 0.119, size * 0.057, size * 0.142),
            ink,
            root,
            fuzz=None,
            kind="plain",
            sides=14,
        )
    s.cord(
        "Anchor thread",
        [
            (-0.314 * size, -size * 0.335, 0),
            (0, -size * 0.548, 0.03 * size),
            (0.314 * size, -size * 0.335, 0),
        ],
        0.084 * size,
        thread,
        root,
        precision=3,
    )
    return root


def stitch_star(s, root, loc, r, c=honey, rim=cream, rot=None, depth=0.31, density=0.85):
    o = s.patch(
        "Padded star",
        loc,
        star2(r, 0.56),
        r * depth,
        c,
        root,
        rot,
        soften=2,
        dome=0.41,
        fuzz="wool",
        density=density,
        length=clamp(r * 1.99, 0.37, 0.96),
    )
    if rim and r > 0.10:
        pts = [(x, -depth * r * 0.74, z) for x, z in softened(star2(0.67 * r, 0.56), 2)]
        s.stitch("Stem stitch", pts, rim, o, step=r * 0.245, r=r * 0.027, closed=True)
    return o


def envelope(s, parent, loc, w=0.48, turn=0):
    """A layered envelope with a stitched triangular flap and a wax-red button."""
    root = s.group("Letter", loc, parent, (0, turn, 0))
    h = 0.636 * w
    s.block(
        "Oat felt",
        (0, 0, 0),
        (0.5 * w, 0.049 * w, 0.5 * h),
        cream,
        root,
        bevel=0.045 * w,
        fuzz="pressed",
        length=0.45,
    )
    s.cord(
        "Flap piping",
        [
            (-0.47 * w, -0.057 * w, 0.411 * h),
            (0, -0.058 * w, -0.126 * h),
            (0.47 * w, -0.057 * w, 0.411 * h),
        ],
        w * 0.015,
        "#B96A42",
        root,
    )
    for d in (-1, 1):
        s.stitch(
            "Letter corner",
            [(0.47 * w * d, -0.055 * w, -0.431 * h), (0.063 * w * d, -0.056 * w, 0.018 * h)],
            "#C48B5D",
            root,
            step=0.105 * w,
            r=0.009 * w,
        )
    s.puff("Wax", (0, -0.072 * w, -0.083 * h), (0.099 * w, 0.026 * w, 0.099 * w), scarlet, root, fuzz=None)
    s.patch(
        "Gold seal",
        (0, -0.102 * w, -0.083 * h),
        star2(0.069 * w),
        0.009 * w,
        flax,
        root,
        fuzz=None,
        soften=1,
    )
    return root


def blanket(s, parent, loc, rx, ry, c, r=0.016, step=0.12, turn=0.0, loop=0.0):
    return s.stitch(
        "Blanket stitch",
        ring(loc, (rx, ry), 72, "z", turn),
        c,
        parent,
        step=step,
        r=r,
        closed=True,
        loop=loop,
        normal=lambda v: ((v.x - loc[0]) / rx, (v.y - loc[1]) / ry, 0),
    )


def wool_cloud(s, root, loc, size, c="#FFFAED", seed=12, fuzz="soft"):
    g = s.group("Combed cloud", loc, root)
    gen = rand("Cloud" + str(seed))
    chunks = [
        (-0.66, 0.055, 0.225),
        (-0.30, 0.145, 0.353),
        (0.052, 0.20, 0.394),
        (0.390, 0.111, 0.30),
        (0.626, 0.045, 0.217),
    ]
    for x, z, r in chunks:
        s.puff(
            "Cotton",
            ((x + 0.034 * gen.random()) * size, 0.085 * gen.uniform(-1, 1) * size, z * size),
            (r * size * 1.35, r * size * 0.84, r * size * (0.88 + 0.16 * gen.random())),
            c,
            g,
            shape=0.92,
            wobble=0.066,
            taper=0.058,
            fuzz=fuzz,
            density=0.51,
            length=1.38,
        )
    return g
