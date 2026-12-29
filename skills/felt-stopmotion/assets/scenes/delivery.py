"""A star seal on the wagon prompts a glance at the matching satchel badge."""

from math import sin
from mathutils import Vector
from beats import hold, ramp
from puppet import aim_sleeve, frame_action
from star_cues import WIDE, LETTER, RESPONSE, RETURN, TOUCH


def actions(parts):
    s = parts.s
    bag = parts.one("Mail satchel")
    torso = parts.one("Coat pivot")
    neck = parts.one("Neck")
    arms = sorted(parts.all("Shoulder"), key=lambda g: g.location.x)
    wave, reach = arms
    paw = next(child for child in reach.children if child.name.split(".")[0] == "Paw")
    ears = parts.all("Ear base")
    eyes = parts.all("Blink")
    car = parts.one("Mail wagon 0")
    letter = max((o for o in parts.all("Letter") if o.parent == car), key=lambda o: o.location.x)
    # Strengthen the same star on both wax seals without adding a second symbol.
    for envelope in [letter] + [o for o in parts.all("Letter") if o.parent == bag]:
        for patch in envelope.children:
            if patch.name.split(".")[0] in ("Wax", "Gold seal"):
                patch.scale.x *= 1.46
                patch.scale.z *= 1.46
    s.track(letter, "location", "rotation_euler")
    s.track(bag, "location", "rotation_euler", "scale")
    s.track(reach, "rotation_euler", "scale")
    rest = parts.home
    rest_arm = rest[reach][1].copy()
    rest_arm.x, rest_arm.y = -0.41, -1.339

    def pose(j):
        # All offsets on joints with an existing action are applied on top of
        # this pose's base animation, which is rebuilt on every call.
        look_train = ramp(147, 158, j)
        down = hold(j, 184, 192, 196, 203)
        hit = hold(j, TOUCH - 2.3, TOUCH, TOUCH + 0.2, TOUCH + 3.6)
        bounce = hold(j, 194, 196.6, 196.9, 200)
        arrive = hold(j, 165.7, 171.4, 172, 178)
        secondary = hold(j, 176.3, 179.2, 179.3, 182.4)
        letter.location = rest[letter][0] + Vector(
            (-0.055 * arrive, -0.043 * arrive, 0.198 * arrive + 0.047 * secondary)
        )
        letter.rotation_euler = rest[letter][1]
        letter.rotation_euler.y += -0.23 * arrive + 0.073 * secondary
        letter.rotation_euler.x += 0.065 * arrive
        bag.location = rest[bag][0] + Vector((0.009 * hit, 0.022 * hit, -0.044 * hit + 0.012 * bounce))
        bag.rotation_euler = rest[bag][1]
        bag.rotation_euler.y += 0.072 * hit - 0.022 * bounce
        bag.scale = (1 + 0.035 * hit, 1 + 0.042 * hit, 1 - 0.079 * hit)
        # Raise a mitten, swing over the top seam and compress both soft parts.
        lift = hold(j, 183, 188, 189, 193) + 0.36 * hold(j, 195, 198, 198.1, 202)
        reach_in = hold(j, 183, 188, 197, 203)
        target = (
            0.727 + 0.207 * lift,
            -0.475 + 0.138 * lift,
            0.657 + 0.296 * lift - 0.067 * hit + 0.052 * bounce,
        )
        aim_sleeve(reach, paw.location, target, reach_in, rest_arm, stretch=0.086)
        if look_train <= 0:
            return
        # Looking left, nod down and right, then lift the eyes before the hand.
        neck.rotation_euler.z -= 0.37 * look_train
        neck.rotation_euler.z += 1.183 * hold(j, 182.5, 190, 196, 202)
        neck.rotation_euler.x += (
            0.07 * look_train + 0.329 * down + 0.046 * hit - 0.126 * hold(j, 198, 202, 203, 211)
        )
        neck.rotation_euler.y += 0.046 * look_train + 0.093 * down
        torso.rotation_euler.z += 0.125 * down - 0.052 * look_train
        torso.rotation_euler.x += 0.044 * down
        torso.location.z -= 0.041 * hit
        for n, ear in enumerate(ears):
            delay = j - n * 1.56
            ear.rotation_euler.x -= 0.204 * hold(delay, 185, 193, 195, 202)
            ear.rotation_euler.y += (-1 if n == 0 else 1) * (
                0.103 * hold(delay, 190, 194, 195, 199) + 0.112 * hold(delay, 199, 202, 202.1, 206)
            )
        for eye in eyes:
            amt = hold(j, 184, 185.3, 185.4, 187) + hold(j, 194, 195, 195.4, 198)
            eye.scale.z = 1 - 0.942 * amt
            eye.scale.x = 1 + 0.12 * amt
        # The other paw waits until the bag touch is legible, then waves.
        send = ramp(198, 205, j)
        wave.rotation_euler.y = (1 - look_train) * wave.rotation_euler.y + look_train * (
            0.57 + 0.123 * sin(0.35 * j) + send * (1.46 + 0.335 * sin((j - 204) * 0.83))
        )
        wave.rotation_euler.x = -0.384 - 0.115 * send

    return pose


def cinema(s):
    cam = s.camera_object
    s.track(cam.data, "lens")
    base = cam.data.lens
    wagon = s.scene.objects["Mail wagon 0"]

    def shoot(j, i):
        cam.data.lens = base
        if s.shot == "workshop":
            return
        if 75 <= i < 96:
            rise = ramp(83, 94, i)
            u = (i - 75) / 23
            frame_action(
                cam,
                (-1.31 - 0.09 * u, 3.39, 5.01 + 0.38 * rise),
                (-1.426, 2.827 + 0.50 * rise, 5.20 + 1.1 * rise),
                11.34 + 0.765 * u,
                -0.29 + 0.225 * u,
                0.119 - 0.085 * u,
                0.748,
                61,
            )
        elif i >= 122 and j < WIDE:
            rise = ramp(131, 141.33, i)
            u = ramp(122, 153, i)
            frame_action(
                cam,
                (3.705, -3.34, 1.083 + 1.154 * rise),
                (3.92, -3.68 - 0.314 * rise, 0.865 + 1.348 * rise),
                9.97 + 5.32 * rise - 0.17 * u,
                -0.23 + 0.135 * u,
                0.31 - 0.189 * rise,
                0.497,
                61,
            )
        elif LETTER <= j < RESPONSE:
            x, y, _ = wagon.location
            u = ramp(168, 184, j)
            frame_action(
                cam,
                (x + 0.18 + 0.16 * u, y, 1.253 - 0.071 * u),
                (x + 0.37, y - 0.167, 1.47),
                6.12 + 0.41 * u,
                0.032 - 0.153 * u,
                0.21 - 0.073 * u,
                1.22,
                62,
            )
        elif RESPONSE <= j < RETURN:
            down = hold(j, 184, 192, 195, 201)
            u = ramp(RESPONSE, RETURN, j)
            frame_action(
                cam,
                (3.935 + 0.18 * down, -3.51, 2.182 - 0.071 * down),
                (3.73 + 1.006 * down, -3.96, 0.985 + 1.291 * (1 - down)),
                13.78 + 0.31 * u,
                -0.169 + 0.302 * u,
                0.094 + 0.101 * down,
                0.92,
                62,
            )

    return shoot
