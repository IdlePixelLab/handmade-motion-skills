from felting import Batting

POSES = 4
ASPECT = 1.36


def build(s):
    w = Batting(s, "Swatch", 0.61)
    body = s.puff(
        "Sample",
        (0, 0, 0.78),
        (0.95, 0.81, 0.8),
        "#FFEDCF",
        fuzz="soft",
        density=3,
        length=1.13,
        sides=72,
        shape=0.92,
    )
    w.bind(body, span=0.33, rumple=0.073)
    s.block("Mat", (0, 0, -0.2), (4, 4, 0.2), "#428276", fuzz="fleck", density=0.5)
    s.studio_light(0.6, (0, 0, 0.82), 1.0, bounce=0.26)
    s.camera((0, -6.9, 3.5), (0, 0, 0.88), lens=67, focus=(0, -0.37, 0.86), fstop=1.2)

    def pose(t):
        i = round(t * 4)
        w.pose((0, 0.51, 0.76, 1.0)[i], (0.22, -0.40, 0.71), 0.37 if i == 2 else 0.0)

    return pose
