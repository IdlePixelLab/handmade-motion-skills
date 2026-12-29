"""Star Post | a toy-scale park by the first train of the morning."""

from math import cos, sin

from mailrail import railway
from meadow import gardens, sky, stream
from palace import palace
from postman import rabbit
from wool import T, look, rgb

SEED = 326
POSES = 96
ASPECT = 16 / 9


def build(s):
    sc = s.scene
    with s.layer("10 • Hills & wool sky"):
        balloon = sky(s)
        s.block(
            "Tabletop",
            (0, -0.5, -0.48),
            (18.0, 15.0, 0.47),
            "#70A543",
            bevel=0.16,
            fuzz="fleck",
            density=0.2,
        )
        s.puff(
            "Castle lawn",
            (-1.0, 2.72, 0.035),
            (5.38, 2.558, 0.369),
            "#93B94A",
            shape=0.686,
            fuzz="pressed",
            density=0.46,
        )
        s.puff(
            "Post stop",
            (4.022, -3.345, -0.141),
            (1.927, 1.125, 0.289),
            "#A7C966",
            shape=0.794,
            fuzz="pressed",
        )
    with s.layer("15 • The garden"):
        stream(s)
        gardens(s)
    with s.layer("20 • Rose palace"):
        palace(s)
    with s.layer("30 • Parcel railway"):
        drive = railway(s)
    with s.layer("40 • Pip"):
        figure, act = rabbit(s, (4.036, -3.296, 0.145), -0.241, 1.163)
    with s.layer("90 • Photography"):
        lights = s.studio_light(1.48, at=(0, 0, 2.35), power=1.197, bounce=0.186)
        lights[0].data.size = 5.389
        lights[0].location = (-9.3, -6.7, 10.51)
        look(lights[0], (-0.3, -0.15, 1.667))
        lights[0].data.color = rgb("#FFECD6")[:3]
        lights[1].data.energy *= 0.547
        lights[1].data.color = rgb("#CADAFF")[:3]
        lights[2].data.energy *= 0.856
        lights[2].data.size = 4.97
        lights[2].data.color = rgb("#FFDAAA")[:3]
        sc.view_settings.exposure = 0.052
        s.camera(
            (1.135, -24.997, 7.696), (0.129, 0, 2.75), lens=55.78, focus=(0, -1.696, 2.32), fstop=0.262
        )

    def pose(t, wind=None):
        act((t + 0.364) % 1)
        drive(t, wind)
        if wind is not None:
            t = wind
        balloon.location = (
            3.697 + 0.342 * sin(T * t),
            7.422 + 0.112 * cos(T * t),
            5.169 + 0.159 * sin(2 * T * t + 0.67),
        )
        balloon.rotation_euler = (0, 0.071 * cos(T * t), 0.166 * sin(T * t))
        for o, k in s.frames:
            o.rotation_euler = (
                0.022 * sin(T * t * 3 + k),
                0.139 * sin(T * t * 2 + k),
                0.07 + 0.13 * cos(T * t * 3 + k),
            )

    return pose
