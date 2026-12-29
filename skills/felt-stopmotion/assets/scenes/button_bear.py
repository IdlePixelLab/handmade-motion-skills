"""Thirty-six poses. A bear notices a loose button and steadies it with one paw."""

from mathutils import Euler
from wool import ring, softened
from sundries import button, cream, ink, stitch_star
from puppet import aim_sleeve
from beats import hold, clear_after

POSES, SEED, ASPECT = 36, 347, 4 / 3
PINE, OAT, TOAST, RUST = "#146164", "#F5CA8B", "#AF6133", "#D9412B"
SETTLED = clear_after({"button": 13, "ear": 15}, read=3)


def build(s):
    s.loose = 0.52
    s.block("Mat", (0, 0, -0.165), (9, 8, 0.16), "#9FC5B1", fuzz="fleck")
    s.block("Sky", (0, 3.36, 2.2), (9, 0.1, 3.4), "#FFE5B5", fuzz=None, kind="plain")
    s.studio_light(0.59, (0, 0, 1.19), 1.02, bounce=0.31)
    s.camera((1.26, -7.48, 2.68), (0, -0.12, 1.178), lens=73, focus=(0.08, -0.49, 1.22), fstop=1.25)
    s.puff("Bib", (0, 0, 0.787), (0.539, 0.421, 0.61), PINE, shape=0.78, fuzz="wool", length=0.74)
    stitch_star(s, None, (0, -0.43, 0.648), 0.126, cream, "#EF923B")
    head = s.track(s.group("Look", (0, 0, 1.688)), "rotation_euler")
    s.puff(
        "Honey bun",
        (0, 0, 0),
        (0.681, 0.532, 0.57),
        TOAST,
        head,
        shape=0.91,
        fuzz="soft",
        density=1.93,
        length=0.68,
        wobble=0.012,
    )
    s.puff("Muzzle", (0, -0.48, -0.107), (0.293, 0.143, 0.215), OAT, head, fuzz="pressed", length=0.65)
    s.puff(
        "Nose", (0, -0.608, -0.042), (0.092, 0.057, 0.066), ink, head, kind="eye", fuzz=None, taper=-0.29
    )
    for d in (-1, 1):
        s.cord(
            "Smile",
            softened(
                [
                    (0, -0.625, -0.09),
                    (0, -0.632, -0.167),
                    (0.061 * d, -0.624, -0.201),
                    (0.109 * d, -0.61, -0.168),
                ],
                cyclic=False,
            ),
            0.010,
            ink,
            head,
        )
    eyes, ears = [], []
    for d in (-1, 1):
        ear = s.track(s.group("Rim", (0.465 * d, 0, 0.366), head), "rotation_euler")
        ears.append(ear)
        s.puff(
            "Round ear",
            (0.039 * d, 0, 0.036),
            (0.245, 0.157, 0.244),
            TOAST,
            ear,
            fuzz="soft",
            density=2.34,
        )
        s.puff("Ear patch", (0.039 * d, -0.13, 0.036), (0.147, 0.056, 0.148), OAT, ear, fuzz="pressed")
        s.stitch(
            "Hem",
            ring((0.039 * d, -0.16, 0.036), 0.129, axis="y"),
            cream,
            ear,
            closed=True,
            r=0.008,
            step=0.065,
        )
        eye = s.track(s.group("Blink", (0.264 * d, -0.493, 0.035), head), "scale")
        eyes.append(eye)
        s.puff("Eye", (0, 0, 0), (0.061, 0.05, 0.073), ink, eye, fuzz=None, kind="eye", wobble=0)
        s.puff("Key", (-0.013, -0.048, 0.021), 0.012, "#FFFDF1", eye, fuzz=None, kind="glow")
        s.puff(
            "Rouge",
            (0.404 * d, -0.429, -0.082),
            (0.094, 0.029, 0.052),
            "#F08D74",
            head,
            (0, 0, 0.58 * d),
            fuzz="pressed",
            length=0.49,
        )
        s.puff(
            "Boot",
            (0.26 * d, -0.091, 0.193),
            (0.254, 0.324, 0.205),
            TOAST,
            fuzz="soft",
            density=1.6,
            length=0.62,
        )
        strap = s.group("Strap", (0.254 * d, -0.35, 0.972), rot=(-0.22, 0.06 * d, 0))
        s.puff("Tape", (0, 0, 0), (0.143, 0.082, 0.31), "#389583", strap, shape=0.62, fuzz="pressed")
        s.stitch(
            "Gold thread",
            ring((0, -0.067, 0), (0.12, 0.254), axis="y"),
            cream,
            strap,
            closed=True,
            r=0.009,
            step=0.071,
        )
        b = button(s, None, (0.252 * d, -0.45, 0.91), 0.119, RUST, cream)
        if d > 0:
            loose = s.track(b, "rotation_euler", "location")
        joint = s.group("Shoulder", (0.479 * d, -0.039, 1.035), rot=(-0.535, -0.243 * d, 0))
        s.puff("Sleeve", (0, 0, -0.255), (0.163, 0.161, 0.36), OAT, joint, fuzz="wool", length=0.78)
        s.puff("Cuff", (0, -0.012, -0.454), (0.164, 0.16, 0.086), PINE, joint, shape=0.82, fuzz="pressed")
        paw = s.puff(
            "Paw",
            (0, -0.04, -0.616),
            (0.16, 0.16, 0.176),
            TOAST,
            joint,
            fuzz="soft",
            length=0.68,
            density=1.7,
        )
        if d > 0:
            shoulder = s.track(joint, "rotation_euler", "scale")
    home = Euler((-0.535, -0.243, 0))
    for i, name in ((3, "衣扣弹起"), (9, "低头看"), (SETTLED, "抬手"), (23, "按住"), (31, "抬眼")):
        s.scene.timeline_markers.new(name, frame=1 + i * s.opt.hold)

    def pose(t):
        j = round(t * POSES)
        flip = hold(j, 2, 5, 5.3, 9) - 0.33 * hold(j, 8, 10, 10.3, 13)
        down = hold(j, 5, 11, 25, 32)
        touch = hold(j, 21, 23, 24, 27)
        reach = hold(j, SETTLED - 1, 23, 24, 31)
        head.rotation_euler = (0.31 * down + 0.035 * touch, 0.103 * down, 0.426 * down - 0.04)
        for k, ear in enumerate(ears):
            ear.rotation_euler.x = -0.4 * hold(j - k * 2, 6, 9, 9.2, 13) + 0.21 * hold(
                j - k, 26, 29, 29.4, 34
            )
            eyes[k].scale.z = 1 - 0.92 * (hold(j, 5, 6, 6.3, 8) + hold(j, 23, 24, 24.4, 26))
        loose.rotation_euler = (1.08 * flip, 0.44 * flip - 0.09 * touch, 0)
        loose.location = (
            0.252,
            -0.45 - 0.097 * abs(flip) + 0.02 * touch,
            0.91 + 0.057 * flip - 0.024 * touch,
        )
        aim_sleeve(
            shoulder, paw.location, (0.529 - 0.2 * touch, -0.68 + 0.059 * touch, 0.888), reach, home
        )

    return pose
