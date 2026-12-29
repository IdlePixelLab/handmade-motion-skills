"""36 poses. A simple second subject for the library. One blank and no park modules."""

from math import cos, sin, atan2
import numpy as np
from knead import profile_volume, rounded, mould, peg
from clay import T

POSES = 36


def build(s):
    s.block("Desk", (0, 0, -0.22), (22, 22, 0.19), "#F6DDC1", kind="stage")
    s.area("Window", (-3.6, -3.5, 5.8), (0, 0, 0.7), 643, 4.1, "#FFE3C8")
    s.area("Reflector", (3.5, -2.7, 4.2), (0, 0, 0.76), 296, 4.5, "#E6F2FF")
    s.area("Rim", (1.2, 3.6, 4.3), (0, 0, 0.63), 524, 3.05, "#FFF1CA")
    s.camera((1.14, -7.16, 4.248), (0, 0, 0.826), lens=42.8, fstop=0.49, focus=(0, -0.66, 1.1))
    plate = s.group("A little saucer")
    s.tablet("Mint", (0, 0, -0.045), 1.751, 0.196, "#42ACAE", plate, edge=0.094, sides=106, wobble=0.003)
    s.tablet(
        "Porcelain", (0, 0, 0.033), 1.594, 0.141, "#FFF1CA", plate, edge=0.058, sides=106, wobble=0.001
    )
    s.loop("Rolled edge", (0, 0, 0.138), 1.653, 0.068, "#70D7C3", plate, n=123, roundness=5)
    for j in range(36):
        a = T * j / 36
        s.ball(
            "Inlay",
            (1.469 * cos(a), 1.469 * sin(a), 0.171),
            (0.058, 0.036, 0.016),
            "#DF6843" if j % 3 == 0 else "#399F9B",
            plate,
            (0, 0, a + 0.53),
        )
    root = s.group("A small strawberry", (0, 0, 0.157))
    arc = np.linspace(-1.521, 1.543, 79)
    rings = [(0.823 * cos(a) ** 0.87 * (1 + 0.352 * sin(a)), 0.894 * (1 + sin(a))) for a in arc]
    fruit = s.lathe(
        "Strawberry", (0, 0, 0), rings, "#D83541", root, sides=131, wobble=0.023, lean=0.084, kind="fixed"
    )
    before, volume = profile_volume(fruit)
    n = len(before) // len(rings)
    after = before.copy()
    # Match every seed to a dimple in the same closed mesh.
    for row, (k, count) in enumerate([(18, 6), (27, 9), (35, 12), (43, 13), (51, 14), (59, 12), (66, 9)]):
        for j in range(count):
            m = round((j + 0.45 * (row % 2) + 0.094 * sin(13 * j + row)) * n / count) % n
            i = k * n + m
            p = before[i]
            da = before[k * n + (m + 1) % n] - before[k * n + (m - 1) % n]
            normal = np.cross(da, before[i + n] - before[i - n])
            normal /= np.linalg.norm(normal)
            delta = (before - p) / np.array([0.084, 0.084, 0.116])
            d2 = np.sum(delta * delta, axis=1)
            after -= np.exp(-d2[:, None]) * normal * 0.059
            angle = atan2(normal[1], normal[0])
            rot = (0.23 * sin(i), -atan2(normal[2], np.linalg.norm(normal[:2])), angle)
            seed = s.ball(
                "Seed",
                p - normal * 0.025,
                (0.037, 0.039, 0.066),
                "#FFCE74",
                root,
                rot,
                shape=0.9,
                taper=0.19,
                sides=20,
            )
            start = 16.5 + row * 0.554 + 0.45 * cos(j * 1.283)
            peg(s, seed, start, start + 2.7, from_offset=normal * 0.12)
    fruit.data.vertices.foreach_set("co", np.ascontiguousarray(after, dtype=np.float32).ravel())
    mass = volume(after)
    sphere = rounded(rings, n, volume, mass, ratio=0.93, seed=3)
    pressed = rounded(rings, n, volume, mass, ratio=0.54, square=0.81, seed=3)
    mould(
        s,
        fruit,
        [(1, "Roll", sphere), (5, "Press", pressed), (13, "Pinch", before), (18, "Pit", after)],
        volume,
    )
    # Radiating bent strips of green clay and finer rolls along each leaf.
    for j in range(6):
        leaf = s.group("Leaf", (0.072, 0, 1.766), root, (0, 0.038 * sin(9 * j), j * T / 6 + 0.24))
        s.sweep(
            "Leaf blade",
            [
                (0, 0, 0),
                (0.19, 0.01, 0.063),
                (0.376, 0.043, 0.042),
                (0.59, 0.063, -0.072),
                (0.745, 0.094, -0.17),
            ],
            [0.043, 0.079, 0.067, 0.048, 0.004],
            "#619E36" if j % 2 else "#84BC33",
            leaf,
            flatten=2.53,
        )
        s.cord(
            "Midrib",
            [
                (0.041, 0.0, 0.073),
                (0.19, 0.01, 0.136),
                (0.382, 0.043, 0.106),
                (0.59, 0.063, -0.032),
                (0.66, 0.075, -0.089),
            ],
            0.017,
            "#B9DB5B",
            leaf,
            precision=5,
            tapers=[1, 1, 0.87, 0.68, 0.25],
        )
        start = 22.5 + 0.85 * j
        peg(s, leaf, start, start + 4, from_offset=(0, 0, 0.254), twist=0.38, vertical=True)
    tip = s.group("Curl", (0.072, 0, 1.747), root)
    s.sweep(
        "Stem",
        [
            (0, 0, 0),
            (0.03, 0.0, 0.137),
            (-0.02, 0.013, 0.299),
            (-0.122, 0.032, 0.415),
            (-0.185, 0.036, 0.454),
            (-0.202, 0.036, 0.456),
        ],
        [0.094, 0.094, 0.087, 0.084, 0.062, 0.014],
        "#5C902F",
        tip,
    )
    peg(s, tip, 28, 33, from_offset=(0, 0, 0.142), vertical=True)
    for i, note in [(0, "泥球"), (5, "压扁"), (13, "捏形"), (18, "压凹"), (23, "叶子"), (33, "收梗")]:
        s.mark(i, note)
    return lambda t: s.pose(round(t * POSES))
