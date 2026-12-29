"""Shared pose landmarks for animators, foley and interaction. Standard Python."""

from bisect import bisect_right


class CueMap:
    """Piecewise-linear exposure sheet. Map output poses to source action poses.
    Both directions are continuous, monotone and extrapolate at the end slope.
    """

    def __init__(self, pairs):
        pairs = list(pairs)
        if len(pairs) < 2 or any(x >= X or y >= Y for (x, y), (X, Y) in zip(pairs, pairs[1:])):
            raise ValueError("Use at least two (output, action) pairs in strictly increasing order")
        self.output, self.source = map(tuple, zip(*pairs))

    @staticmethod
    def _at(n, a, b):
        i = max(0, min(len(a) - 2, bisect_right(a, n) - 1))
        return b[i] + (n - a[i]) * (b[i + 1] - b[i]) / (a[i + 1] - a[i])

    def action(self, frame):
        return self._at(frame, self.output, self.source)

    def frame(self, action):
        return self._at(action, self.source, self.output)


def ramp(a, b, t):
    if b <= a:
        raise ValueError("End must follow onset")
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def hold(t, on, land, leave, out):
    """Rise, stay, recover. All values depend on absolute time, including reverse scrubbing."""
    if not on < land <= leave < out:
        raise ValueError("Use onset < landing <= release < end")
    return ramp(on, land, t) * (1 - ramp(leave, out, t))


def clear_after(events, read=0):
    """First pose at which a camera can leave after the latest settling event."""
    if not events or read < 0:
        raise ValueError("Supply named settling poses and a nonnegative read time")
    return max(events.values()) + read
