"""A puck pressed with a circular tool. Local +Z faces the tool.
The thin floor and free lip belong to the same closed, constant-volume mesh.
"""

import numpy as np
from knead import mould, profile_volume, rounded
from math import pi


def lip_profile(radius, depth, lip, spread):
    """Rows travel along the back, around the free edge, then into the well."""
    r, h = radius, depth
    return [
        (r * 0.05, 0),
        (r * 0.38, 0),
        (r * 0.76, 0),
        (r * 0.98, 0),
        (r + spread * 0.52, 0.008 * r),
        (r + spread * 0.79, 0.025 * r),
        (r + spread * 0.95, 0.055 * r),
        (r + spread, 0.49 * (h + lip)),
        (r + spread * 0.96, 0.72 * (h + lip)),
        (r + spread * 0.83, 0.89 * (h + lip)),
        (r + spread * 0.67, h + lip),
        (r + spread * 0.46, h + lip * 0.97),
        (r + spread * 0.30, h + lip * 0.83),
        (r + spread * 0.17, h + lip * 0.58),
        (r + spread * 0.09, h + lip * 0.27),
        (r + spread * 0.04, h + lip * 0.06),
        (r * 0.995, h),
        (r * 0.91, h * 0.988),
        (r * 0.72, h * 0.981),
        (r * 0.55, h * 0.986),
        (r * 0.38, h * 0.994),
        (r * 0.17, h),
        (r * 0.035, h),
    ]


def pressed_puck(
    s,
    name,
    parent,
    color,
    radius,
    times,
    *,
    sides=96,
    spread=0.145,
    recovery=0.29,
    uneven=0.16,
    face_depth=0.15,
    petals=10,
):
    """Place a round blank at the origin of parent. Times are onset, peak, rest.
    Spread, face_depth are relative to tool radius. Recovery controls lip retraction.
    Returns (mesh, current die height). Evaluate height after the shape callback.
    """
    a, peak, b = times
    if not (
        a < peak < b
        and radius > 0
        and 0 < spread < 0.55
        and 0 <= recovery < 0.85
        and 0 <= uneven <= 0.32
        and 0.08 < face_depth < 0.32
    ):
        raise ValueError("Check time order, radius, spread, recovery, unevenness and depth")

    def profile(p):
        return lip_profile(
            radius,
            radius * face_depth * (1 - 0.26 * p),
            radius * (0.095 + 0.051 * p),
            radius * spread * (1 - recovery * (1 - p)),
        )

    final_rows = profile(0)
    obj = s.lathe(name, (0, 0, 0), final_rows, color, parent, sides=sides, wobble=0, kind="fixed")
    original, volume = profile_volume(obj)
    per_ring = len(original) // len(final_rows)
    phi = np.arange(per_ring) * (2 * pi / per_ring)

    def blank(p):
        rs, zs = (np.array(v)[:, None] for v in zip(*profile(p)))
        # A broad finger drag and fine ridges have the same phase on release.
        edge = np.clip((rs / radius - 0.983) / (0.72 * spread * (1 - recovery * (1 - p))), 0, 1)
        waves = (
            0.76 * np.sin(3 * phi + 0.3)
            + 0.44 * np.sin(5 * phi - 1.55)
            + 0.55 * np.sin(petals * phi + 0.18)
            + 0.17 * np.cos(19 * phi)
        )
        r = rs * (1 + 0.007 * np.sin(3 * phi - 0.7)) + edge * radius * spread * uneven * waves
        z = zs * (1 + uneven * edge * (0.7 * np.sin(4 * phi + 0.9) + 0.28 * np.cos(petals * phi - 0.71)))
        return np.stack((r * np.cos(phi), r * np.sin(phi), z), axis=2).reshape(-1, 3)

    settled, pressed = blank(0), blank(1)
    mass = volume(settled)
    # Keep the tool's footprint fixed. Compensate the peak profile in Z only.
    pressed[:, 2] *= mass / volume(pressed)
    obj.data.vertices.foreach_set("co", np.ascontiguousarray(settled, np.float32).ravel())
    obj.data.update()
    ball = rounded(final_rows, per_ring, volume, mass, ratio=0.89, square=0.94, tilt=0.057, seed=1)
    pad = rounded(final_rows, per_ring, volume, mass, ratio=0.345, square=0.78, tilt=-0.018, seed=1)
    stations = [
        (a, "Rolled clay", ball),
        (a + 0.48 * (peak - a), "Sitting flat", pad),
        (peak, "Displaced edge", pressed),
        (b, "Set", settled),
    ]
    mould(s, obj, stations, volume)
    keys = list(obj.data.shape_keys.key_blocks)[1:]
    changes = [p[2] - settled for p in stations[:-1]]

    def tool_height():
        verts = settled.copy()
        for key, delta in zip(keys, changes):
            verts += delta * key.value
        # A lifted free edge outside the circular die never drives the die.
        inside = (verts[:, 0] ** 2 + verts[:, 1] ** 2) * obj.scale.x**2 < (radius * 0.988) ** 2
        return float(verts[inside, 2].max()) * obj.scale.z

    return obj, tool_height
