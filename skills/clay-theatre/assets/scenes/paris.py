"""A day at the park. Hero shots are 196 (day), 223 (dusk), 255 (night). Timeline units are clay poses."""

from math import pi
from lightbox import set_light, backdrop, framing
from workshop import bench
from moat import table, bridge
from roundabout import ride
from clocktower import village
from rail import track, train
from gardens import plant
from visitors import guests
from sky import air
from firework import shower
from citadel import palace

POSES = 264
HERO = {"turn-day": 196, "turn-dusk": 223, "turn-night": 255}
TURN = 49
# Pose, focus, camera distance, azimuth, elevation, aperture.
DETAIL = [
    (9, (0.0, 0.02, 3.005), 26.557, -0.392, 0.393, 0.516),
    (40, (0, -0.249, 0.176), 17.319, -0.716, 0.601, 0.734),
    (103, (-0.169, 1.52, 5.971), 9.672, -0.205, 0.205, 1.15),
    (124, (-0.105, -1.64, 3.008), 6.874, 0.865, 0.131, 2.267),
    (130, (0.015, -1.73, 3.023), 5.09, 0.179, 0.181, 1.99),
    (196, (-5.882, 0.374, 1.887), 13.387, 0.176, 0.245, 1.293),
    (205, (5.957, 0.113, 1.982), 14.342, 0.394, 0.186, 1.346),
    (195, (2.661, -3.612, 1.635), 12.131, -0.213, 0.179, 1.339),
    (194, (-2.559, -5.578, 1.117), 10.644, 0.583, 0.26, 1.159),
    (246, (0.006, -0.65, 2.579), 11.817, -0.18, 0.336, 1.241),
    (198, (-6.933, 1.898, 5.427), 11.813, 0.364, -0.093, 1.386),
    (196, (5.746, 2.28, 5.698), 12.363, -0.218, 0.179, 0.956),
    (252, (-5.136, 1.494, 5.321), 16.224, 0.063, 0.267, 1.117),
]


def count(shot):
    if shot in HERO:
        return TURN
    if shot == "details":
        return len(DETAIL)
    if shot in ("main", "wide", "workshop"):
        return POSES
    raise ValueError("Paris shots: main, workshop, wide, turn-day, turn-dusk, turn-night, details")


def build(s):
    with s.layer("01 · Studio"):
        backdrop(s)
    with s.layer("02 · Roll and flatten"):
        bench(s)
    with s.layer("03 · Coil the moat"):
        table(s)
        bridge(s)
    with s.layer("04 · Carousel"):
        ride(s)
    with s.layer("05 · Clock and windmill"):
        village(s)
    with s.layer("06 · Sugar railway"):
        track(s)
        train(s)
    with s.layer("07 · A garden"):
        plant(s)
    with s.layer("08 · The balloon seller"):
        guests(s)
    with s.layer("09 · A wish"):
        rig = air(s)
        shower(s, rig)
    with s.layer("10 · Towers and stamp"):
        palace(s)
    with s.layer("11 · Cinematography"):
        place = framing(s)
        set_light(s)
    if s.shot in ("main", "wide", "workshop"):
        for a, desc in [
            (0, "一粒泥"),
            (8, "擀平"),
            (30, "盘出水面"),
            (46, "压成小岛"),
            (59, "搓圆"),
            (76, "拔起塔楼"),
            (95, "捏尖"),
            (111, "花窗特写"),
            (123, "印章落下"),
            (134, "钟楼与木马"),
            (149, "铺开花园"),
            (171, "气球升空"),
            (189, "开园"),
            (196, "晴日"),
            (216, "暮色"),
            (226, "晚场"),
            (239, "烟花绽放"),
            (255, "星夜"),
        ]:
            s.mark(a, desc)
    if s.shot == "main":
        for j, action in [
            (91, "指纹随泥球升起"),
            (126, "章离开，泥边留下"),
            (200, "沿铁轨跟车"),
            (223, "傍晚全景"),
        ]:
            s.mark(j, action)
    if s.shot.startswith("turn-"):
        s.track(rig, "rotation_euler")

    def pose(t):
        i = round(t * s.motions)
        s.turn = 0.0
        if s.shot.startswith("turn-"):
            s.turn = pi / 180 * (2 * i / (TURN - 1) - 1) * 28
            rig.rotation_euler.z = s.turn * 0.931
            s.pose(HERO[s.shot])
        elif s.shot == "details":
            v, center, d, y, p, f = DETAIL[i]
            s.pose(v)
            place(center, center, d, y, p, f)
        else:
            s.pose(i)

    return pose
