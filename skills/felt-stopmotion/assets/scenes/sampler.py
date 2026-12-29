"""A 3-swatch test for fibre length, compressed edges and seam scale."""

from sundries import stitch_star
from wool import ring

ASPECT = 2
SEED = 116


def build(s):
    s.block("Oat batting", (0, 0, -0.30), (13, 13, 0.30), "#B2C27D", bevel=0.18, fuzz="fleck")
    for i, (c, f) in enumerate([("#e55549", "pressed"), ("#f6e3b8", "wool"), ("#33958F", "down")]):
        x = (i - 1) * 1.45
        s.puff("Sample %d" % i, (x, 0, 0.63), (0.677, 0.62, 0.641), c, shape=0.91, fuzz=f)
        s.stitch(
            "Belt %d" % i,
            ring((x, 0, 0.63), (0.679, 0.621), axis="z"),
            ("#FFD995", "#A64030", "#FFDB89")[i],
            step=0.143,
            r=0.017,
            normal=lambda p: (p.x - x, p.y, 0),
            closed=True,
        )
    stitch_star(s, None, (0, -0.877, 0.356), 0.504, "#FAB735", "#AF4B18", (-0.307, 0.071, 0), density=1.47)
    s.studio_light(0.49, at=(0, 0, 0.5))
    s.camera((1.17, -7.3, 3.37), (0, 0, 0.63), lens=60, focus=(0, -0.47, 0.67), fstop=1.45)
