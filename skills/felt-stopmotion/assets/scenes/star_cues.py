"""The Star Post exposure sheet, counted from zero at 12 poses per second."""

from beats import CueMap, clear_after

POSES = 216
TIME = CueMap(((0, 0), (14, 16), (30, 36), (53, 58), (215, 220)))
HITS = tuple(round(TIME.frame(i)) for i in (16, 36, 58, 81, 103, 128))
WIDE = clear_after({"ears": 139, "eyes": 138, "hat": 146}, read=4)
LETTER, RESPONSE, RETURN = 169, 182, 202
TOUCH = 193


def train_clock(frame):
    # Keep the axles turning at the same rate as the carriage decelerates.
    if frame <= 164:
        return TIME.action(frame)
    d = min(frame - 164, 42)
    return 169 + d - d * d / 84
