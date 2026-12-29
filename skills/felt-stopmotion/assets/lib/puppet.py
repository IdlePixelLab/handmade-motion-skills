"""Camera placement and soft-limb contacts, independent of the puppet design."""

from math import asin, atan2, cos, sin
from mathutils import Vector
from wool import look


def frame_action(cam, target, focus, distance, yaw, pitch, fstop, lens):
    """Orbit about the movement but focus at a point on the visible surface."""
    target = Vector(target)
    offset = Vector((sin(yaw) * cos(pitch), -cos(yaw) * cos(pitch), sin(pitch)))
    cam.location = target + offset * distance
    look(cam, target)
    cam.data.lens = lens
    cam.data.dof.focus_distance = max(0.001, (cam.location - Vector(focus)).dot(offset))
    cam.data.dof.aperture_fstop = fstop


def aim_sleeve(shoulder, paw_offset, target, weight, home, *, stretch=0.085):
    """Aim local -Z at a contact in the shoulder parent's coordinates.
    Assumes the paw lies in the local YZ plane. Keep its twist and clamp extension.
    Interpolate from the authored rest orientation, never from the previous pose.
    """
    paw = Vector(paw_offset)
    v = Vector(target) - shoulder.location
    if (
        abs(paw.x) > 1.0e-5
        or paw.z >= 0
        or v.length < 1e-6
        or not 0 <= weight <= 1
        or not 0 <= stretch < 1
    ):
        raise ValueError("Expected a -Z sleeve and a reachable hand target")
    yaw = home.z
    x = cos(yaw) * v.x + sin(yaw) * v.y
    y = -sin(yaw) * v.x + cos(yaw) * v.y
    length = max(1 - stretch, min(1 + stretch, v.length / paw.length))
    ax = asin(max(-1.0, min(1.0, y / v.length))) - atan2(paw.y, -paw.z * length)
    ay = atan2(-x, -v.z)
    shoulder.rotation_euler = (home.x + (ax - home.x) * weight, home.y + (ay - home.y) * weight, yaw)
    shoulder.scale = (1, 1, 1 + (length - 1) * weight)
