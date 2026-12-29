"""One clay ball, one wooden die and a travelling lip. No park dependencies."""

from math import cos, sin, tau
from clay import smooth
from imprint import pressed_puck

POSES = 30
SEED = 57


def build(s):
    s.block("Mat", (0, 0, -0.18), (20, 20, 0.18), "#F4C995", kind="stage")
    s.area("Large window", (-3.9, -2, 3.6), (0, 0, 0.5), 504, 3.3, "#FFE4CC")
    s.area("Cool card", (3.1, -2.6, 3.5), (0, 0, 0.6), 187, 4.7, "#E4F3FF")
    s.area("Edge", (1.3, 3.4, 3.4), (0, 0, 0.48), 394, 3.1, "#FFF1CE")
    s.camera((1.6, -5.1, 3.0), (0, 0, 0.41), lens=55, fstop=1.3, focus=(0, -0.48, 0.34))

    support = s.group("Potter's board")
    s.tablet("Ceramic", (0, 0, 0), 1.68, 0.13, "#D75839", support, edge=0.057, sides=112, wobble=0.002)
    s.tablet("Ivory", (0, 0, 0.1), 1.62, 0.075, "#FFF0CE", support, edge=0.032, sides=112, wobble=0.002)
    for k in range(36):
        a = tau * k / 36
        s.ball(
            "Rice grain",
            (1.465 * cos(a), 1.465 * sin(a), 0.174),
            (0.028, 0.062, 0.012),
            "#D85D38" if k % 2 else "#287C75",
            support,
            (0, 0, a - 0.48),
            sides=12,
        )
    work = s.group("Clay bench", (0, 0, 0.175), support)
    _, height = pressed_puck(
        s,
        "Sea glass",
        work,
        "#279A92",
        0.76,
        (7, 14, 20),
        spread=0.214,
        recovery=0.36,
        uneven=0.235,
        petals=7,
    )
    # The plunger is a sibling, not a child of the volume-compensated blank.
    die = s.track(s.group("Plunger", (0, 0, 0), work), "location", "rotation_euler")
    s.tablet(
        "Copper foot",
        (0, 0, 0),
        0.755,
        0.135,
        "#BA541E",
        die,
        edge=0.024,
        sides=96,
        kind="foil",
        wobble=0.001,
    )
    s.tablet(
        "Maple drum",
        (0, 0, 0.079),
        0.747,
        0.203,
        "#CE8045",
        die,
        edge=0.045,
        sides=96,
        kind="wood",
        wobble=0.005,
    )
    s.tablet("Grip", (0, 0, 0.24), 0.265, 0.625, "#CE8045", die, edge=0.059, kind="wood")
    s.loop("Cream stripe", (0, 0, 0.182), 0.745, 0.019, "#FFE6BA", die)
    s.loop("Red collar", (0, 0, 0.304), 0.271, 0.048, "#D8502D", die)
    s.ball("Knob", (0, 0, 0.809), (0.465, 0.465, 0.348), "#DB5431", die, kind="glaze")

    @s.cue
    def place(i):
        incoming = 1 - smooth(0, 7, i)
        outgoing = smooth(14, 23, i)
        die.location = (0, 0, height() + 1.81 * incoming + 2.35 * outgoing - 0.003)
        die.rotation_euler.z = 0.28 * smooth(7, 14, i) - 0.09 * smooth(14, 21, i)

    for j, label in ((7, "接触"), (14, "挤出外沿"), (20, "回缩停止")):
        s.mark(j, label)
    return lambda t: s.pose(round(t * POSES))
