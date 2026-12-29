"""Clay Theatre · short resonances, rolling friction and a miniature steam engine. All pressure, noise and impact events are synthesized from scratch."""

from pathlib import Path
import argparse
import wave
import sys
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets" / "scenes"))
from travel import distance, at  # noqa: E402

RATE = 48000
SEC = 22
COUNT = RATE * SEC
tau = np.pi * 2


def curve(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3.0 - 2.0 * t)


def clock(d):
    return np.arange(round(d * RATE)) / RATE


class Foley:
    def __init__(self):
        self.rng = np.random.default_rng(7123)
        self.buffer = np.zeros((COUNT, 2))

    def noise(self, t, center, width):
        f = np.fft.rfftfreq(len(t), 1.0 / RATE)
        sig = self.rng.normal(size=len(t))
        curve_db = np.exp(-0.5 * ((f - center) / width) ** 2) * curve(38, 98, f)
        buf = np.fft.irfft(np.fft.rfft(sig) * curve_db, n=len(t))
        return buf / np.std(buf)

    def cue(self, pose, signal, pan, gain):
        start = round(pose * RATE / 12)
        length = min(len(signal), COUNT - start)
        if length <= 0 or start < 0:
            return
        pan = np.broadcast_to(np.clip(pan, -1, 1), signal.shape)
        ang = (pan + 1) * np.pi / 4
        channels = np.column_stack([np.cos(ang), np.sin(ang)])
        self.buffer[start : start + length] += signal[:length, None] * gain * channels[:length]

    def brush(self, i, seconds, pan, level, timbre=1.0):
        t = clock(seconds)
        u = t / seconds
        evolve = np.interp(u, np.linspace(0, 1, 25), self.rng.uniform(0.55, 1, 25))
        rasp = (
            self.noise(t, 536 * timbre, 323) * 0.49
            + self.noise(t, 1222 * timbre, 557) * 0.422
            + self.noise(t, 3500 * timbre, 1641) * 0.163
        )
        crunch = self.noise(t, 4150 * timbre, 1495) * 0.136
        spots = self.rng.uniform(size=len(t)) > 0.997
        grit = np.convolve(
            spots * self.rng.uniform(0.1, 0.84, len(t)), np.exp(-np.arange(170) / 39), "same"
        )
        air = rasp * evolve + crunch * grit * 5 + self.noise(t, 177, 111) * 0.31
        env = np.sin(np.pi * u) ** 2.65
        self.cue(i, air * env, np.interp(u, [0, 1], pan), level * 0.382)

    def wood(self, i, pan, level, ratio=1.0, glass=False):
        t = clock(0.227)
        if not glass:
            sounds = [
                (137, 0.036, 1.14),
                (290, 0.019, 0.64),
                (612, 0.017, 0.33),
                (1440, 0.011, 0.23),
                (2493, 0.009, 0.085),
            ]
        else:
            sounds = [
                (573, 0.017, 0.75),
                (1453, 0.019, 0.46),
                (3104, 0.029, 0.56),
                (4615, 0.012, 0.39),
                (5653, 0.009, 0.17),
            ]
        pressure = 1 - np.exp(-t * 2301)
        wavelet = sum(
            g * np.exp(-t / k) * np.sin(tau * t * h * ratio + self.rng.uniform(-0.27, 0.24))
            for h, k, g in sounds
        )
        pulse = self.noise(t, 1922, 940) * np.exp(-t * 128) * 0.485 + self.noise(
            t, 331, 157
        ) * 0.755 * np.exp(-t * 66)
        self.cue(i, pressure * (wavelet + pulse) * (1 - curve(0.174, 0.223, t)), pan, level)

    def boop(self, i, pan, level, ratio):
        t = clock(0.195)
        bend = ratio * (810 * np.exp(-t * 26) + 248 + 48 * np.sin(44 * t))
        env = curve(0, 0.004, t) * np.exp(-t / 0.03) * (1 - curve(0.156, 0.191, t))
        sig = (np.sin(tau * np.cumsum(bend) / RATE) + 0.18 * self.noise(t, 1457, 751)) * env
        self.cue(i, sig, pan, level)

    def room(self):
        t = clock(SEC)
        for d in (-1, 1):
            air = (
                self.noise(t, 310, 160)
                + 0.205 * self.noise(t, 1627, 824)
                + 0.145 * self.noise(t, 4514, 1648)
            )
            self.cue(
                0,
                air * (0.65 + 0.12 * np.sin(t * 1.99 + d) + 0.057 * np.cos(t * 4.2 - d)),
                0.734 * d,
                0.0074,
            )
        # Sparrows through the open window
        for instant, length, h, pan, g in [
            (1.4, 0.156, 2893, -0.46, 0.015),
            (4.8, 0.115, 2454, -0.46, 0.009),
            (29.28, 0.116, 3543, 0.63, 0.011),
            (31.64, 0.16, 3238, 0.65, 0.008),
            (99.74, 0.143, 2857, -0.48, 0.011),
        ]:
            t = clock(length)
            u = t / length
            f = h + 396 * np.sin(u * 3.4) - 1025 * u**2 + 35 * np.sin(136 * t)
            sig = np.sin(tau * np.cumsum(f) / RATE) + 0.055 * self.noise(t, h, 449)
            self.cue(instant, sig * np.sin(np.pi * u) ** 2.4, pan, g)

    def drop(self, i, pan, level, ratio):
        """Air escaping a rolled pellet as it settles into a coil."""
        t = clock(0.135)
        pitch = ratio * (473 + 762 * (1 - np.exp(-t * 56)) + 20 * np.sin(t * 117))
        hiss = 0.24 * self.noise(t, 1940, 804)
        env = curve(0, 0.003, t) * np.exp(-t / 0.022) * (1 - curve(0.091, 0.129, t))
        self.cue(i, (np.sin(tau * np.cumsum(pitch) / RATE) + hiss) * env, pan, level)

    def pin(self, i, pan, level):
        """The brass star snaps into the highest roof."""
        t = clock(0.66)
        modes = [
            (987, 0.13, 0.69),
            (2319, 0.246, 0.403),
            (3501, 0.084, 0.29),
            (4712, 0.069, 0.077),
            (6621, 0.04, 0.042),
        ]
        ping = sum(np.exp(-t / decay) * strength * np.sin(tau * h * t) for h, decay, strength in modes)
        self.cue(i, ping * curve(0, 0.003, t) * (1 - curve(0.392, 0.64, t)), pan, level)
        self.wood(i - 0.226, pan, level * 0.66, 1.1, True)

    def clay(self, i, pan, level, rate=1.0, release=False):
        """A yielding body, a crushed high-frequency edge, then a tiny air pocket."""
        t = clock(0.294 / rate)
        x = t * rate
        freq = rate * (74 + 168 * np.exp(-x * 47))
        env = curve(0, 0.0049, x) * np.exp(-x * 26.5) * (1 - curve(0.131, 0.281, x))
        sound = 0.817 * np.sin(tau * np.cumsum(freq) / RATE + 0.34) + 0.677 * self.noise(t, 239 * rate, 142)
        sound += 0.473 * self.noise(t, 1186 * rate, 1046) * np.exp(-x * 32)
        spot = self.noise(t, 590, 328) * np.maximum(0, np.sin(x * 97 - 1.2)) ** 3
        self.cue(i, env * (sound + 0.529 * spot), pan, level)
        if release:
            self.drop(i + 0.46 / rate, pan + 0.05, level * 0.58, rate * 0.788)
            self.boop(i + 0.72 / rate, pan, level * 0.257, rate * 0.851)

    def peel(self, i, seconds, pan, level, factor=1):
        """Clay stretches into a point, under a little torsion."""
        t = clock(seconds)
        u = t / seconds
        env = np.sin(u * np.pi) ** 1.82
        f0 = factor * (128 + 662 * curve(0.03, 1, u) ** 1.486 + 27 * np.sin(t * 53) + 4 * np.cos(t * 516))
        cycle = np.cumsum(f0 / RATE)
        comb = np.sin(tau * cycle) + 0.511 * np.sin(tau * cycle * 1.987)
        sound = (
            comb * 0.283 * self.noise(t, 91, 57)
            + self.noise(t, 1232, 754) * 0.322
            + self.noise(t, 334, 220) * 0.5
        )
        self.cue(i, env * sound, np.linspace(*pan, len(t)), level)
        for j in range(round(seconds * 11)):
            q = self.rng.uniform(0.16, 0.84)
            self.drop(
                i + q * seconds * 12,
                np.interp(q, [0, 1], pan),
                self.rng.uniform(0.119, 0.263) * level,
                factor * (q + 0.53),
            )

    def roller(self):
        self.brush(0.1, 0.591, [0.31, 0.095], 0.079, 0.857)
        self.wood(3.33, -0.344, 0.061, 1.34)
        self.clay(3.704, -0.31, 0.074, 0.831)
        self.brush(4.082, 0.419, [-0.036, 0.142], 0.111, 0.717)
        self.wood(8.808, -0.04, 0.128, 0.895)
        self.clay(9.19, -0.01, 0.238, 0.71)
        t = clock(2.04)
        u = t / 2.04
        # The axle accelerates as the pin moves towards the viewer.
        phi = tau * (2 * t + 2.312 * t * t)
        grain = self.noise(t, 1324, 727)
        near = self.noise(t, 218, 154) + 0.441 * self.noise(t, 562, 206)
        env = curve(0, 0.115, u) * (1 - curve(0.669, 0.963, u))
        body = (0.805 + 0.173 * np.sin(phi) + 0.148 * np.sin(phi * 1.41)) * (0.629 + 0.482 * u)
        self.cue(8.911, (0.158 * grain + 0.763 * near) * env * body, np.sin(phi * 0.424) * 0.18, 0.072)
        for j, frame in enumerate(
            (
                10.441,
                13.05,
                15.822,
                18.34,
                20.31,
                22.15,
                23.521,
                24.762,
                26.13,
                27.251,
                28.168,
                28.941,
                29.735,
            )
        ):
            self.wood(
                frame, (-1) ** j * 0.481, 0.032 + 0.017 * np.cos(j * 0.541), self.rng.uniform(0.593, 1.09)
            )
        self.clay(21.893, 0.109, 0.093, 0.82)
        self.clay(27.148, -0.166, 0.094, 0.612)
        self.wood(30.729, 0.283, 0.057, 0.82)

    def motions(self):
        # Spiral into the water and settle the island.
        self.peel(28.82, 1.474, [-0.242, 0.212], 0.061, 1.141)
        for j in range(17):
            a = j * (np.pi * 6.31 / 16)
            v = 0.5 + 0.493 * np.sin(a)
            self.drop(31 + j * 0.999, np.sin(a) * 0.562, 0.049 + 0.031 * (j % 4 == 1), 0.835 + 0.377 * v)
        self.brush(39.472, 0.491, [-0.651, 0.107], 0.059)
        self.clay(46.955, -0.01, 0.226, 0.832, True)
        self.brush(47.311, 0.922, [0.041, -0.197], 0.073, 0.552)
        for j in range(9):
            self.wood(53.377 + j * 1.15, 0, 0.037 + 0.054 * j / 9, 0.924 + j * 0.055)
        # Throws share the arrival time of each of the thirteen tower blanks.
        offsets = [0.01, 3.713, 5.16, 6.408, 6.134, 8.843, 9.79, 8.711, 8.17, 11.524, 12.836, 4.324, 9.318]
        xs = [
            -0.164,
            -1.469,
            0.921,
            1.947,
            -2.238,
            -1.857,
            1.737,
            1.428,
            -1.441,
            -3.498,
            3.449,
            -0.891,
            2.664,
        ]
        self.brush(58.531, 0.489, [0.406, -0.019], 0.077, 0.819)
        self.clay(64.753, -0.031, 0.149, 0.759)
        self.peel(65.713, 1.481, [-0.572, 0.633], 0.057, 0.706)
        for j, (dt, x) in enumerate(zip(offsets, xs)):
            gain = self.rng.uniform(0.043, 0.105) * (0.728 if j in (4, 6, 7) else 1)
            self.clay(65.173 + dt, 0.163 * x, gain, 0.906 + dt * 0.035, j in (1, 3, 7, 10))
            if j % 2 == 0:
                self.wood(79.54 + dt, 0.157 * x, 0.057, 1.344, True)
            self.boop(94.51 + 0.833 * dt, x * 0.174, 0.061 if j else 0.162, 1.21 if x > 0 else 0.711)
        self.wood(80.709, -0.045, 0.093, 0.896)
        self.brush(84.62, 0.668, [0.276, -0.006], 0.043, 0.712)
        self.wood(87.471, 0.041, 0.095, 0.871)
        self.peel(92.477, 1.226, [-0.41, 0.323], 0.069, 1.278)
        for j in range(9):
            self.wood(98.411 + j * 1.119, (-1) ** j * 0.288, 0.027, 1.441 + 0.271 * np.cos(j * 0.587))
        self.pin(108.704, 0.021, 0.067)
        # Macro cut on the stamp: an intake, two contacts and the release.
        self.brush(111.347, 0.413, [0.415, -0.031], 0.102, 0.877)
        self.clay(116.738, 0.053, 0.132, 0.975, True)
        self.brush(116.893, 0.294, [-0.546, -0.092], 0.121, 0.69)
        self.wood(119.118, -0.127, 0.118, 0.84)
        self.clay(119.67, -0.12, 0.172, 0.744)
        self.peel(119.72, 0.337, [-0.151, 0.049], 0.075, 0.765)
        self.wood(122.843, 0.02, 0.176, 0.835)
        self.clay(123.102, 0.024, 0.167, 0.731)
        self.boop(124.493, -0.134, 0.16, 0.866)
        self.brush(125.027, 0.332, [-0.204, -0.618], 0.101, 1.236)
        self.pin(126.664, 0.026, 0.11)
        self.drop(129.218, 0.154, 0.046, 1.625)

    def parade(self):
        self.clay(134.677, -0.513, 0.127, 0.743)
        self.wood(135.164, -0.632, 0.091, 0.922)
        self.boop(136.473, -0.618, 0.139, 0.811)
        self.clay(139.413, 0.588, 0.149, 0.821)
        self.wood(140.283, 0.531, 0.107, 1.147)
        self.brush(131.178, 1.42, [-0.561, 0.714], 0.056, 1.342)
        for j in range(31):
            u = j / 31
            self.wood(
                134.221 + 31.767 * u + self.rng.uniform(-0.187, 0.166),
                -0.702 * np.sin(tau * u),
                self.rng.uniform(0.024, 0.054),
                self.rng.uniform(0.958, 1.607),
            )
            if j % 4 == 0:
                self.drop(
                    141.493 + u * 22.146, (-1) ** (j // 4) * 0.54, 0.044, self.rng.uniform(0.813, 1.73)
                )
        self.pin(144.114, -0.624, 0.076)
        self.boop(150.423, 0.659, 0.102, 0.743)
        self.wood(152.692, 0.67, 0.117, 0.952)
        self.brush(148.736, 1.132, [-0.019, -0.687], 0.045, 1.222)
        for j in range(18):
            self.wood(
                154.412 + 5.51 * j, 0.573, 0.028 if j % 2 == 0 else 0.017, 0.728 + (0.02 if j % 2 else 0.12)
            )
        self.boop(166.582, 0.171, 0.071, 0.774)
        self.boop(169.374, 0.324, 0.086, 1.042)
        self.peel(170.967, 0.887, [0.097, 0.519], 0.041, 1.621)
        for j in range(3):
            self.drop(177.841 + 1.42 * j, 0.315 + j * 0.087, 0.069, self.rng.uniform(0.694, 1.044))
            self.boop(180.861 + 1.42 * j, 0.339 + j * 0.087, 0.051, 1.132 + j * 0.072)
        self.wood(185.571, 0.164, 0.046, 1.219, True)
        self.brush(188.15, 0.64, [0.615, -0.509], 0.052, 0.78)

    def whistle(self, i, d, pan, level):
        t = clock(d)
        u = t / d
        steam = curve(0, 0.187, u) * (1 - curve(0.719, 1, u))
        f = 557 + 11 * np.sin(23 * t) - 71 * (1 - steam)
        phase = tau * np.cumsum(f / RATE)
        tone = np.sin(phase) + 0.371 * np.sin(1.914 * phase) + 0.178 * np.sin(phase * 2.769)
        air = self.noise(t, 1762, 743) * 0.385 + self.noise(t, 781, 322) * 0.469
        self.cue(i, (tone + 0.438 * air) * steam**1.65, pan, level)

    def railway(self):
        # Travel and wheelbase are defined by the sculpted track itself.
        start = 154
        t = clock(SEC - start / 12)
        casts = np.linspace(start, 264, 719)
        space = np.array([distance(u) for u in casts])
        pan = np.array([at(q)[0] / 10.2 for q in space])
        zoom = curve(155, 176, casts) * (1 - 0.449 * curve(219, 238, casts))
        envelope = np.interp(start + t * 12, casts, zoom)
        wheels = (
            self.noise(t, 257, 178) + 0.348 * self.noise(t, 1069, 481) + 0.116 * self.noise(t, 3873, 1931)
        )
        self.cue(start, wheels * envelope, np.interp(start + t * 12, casts, pan), 0.021)
        # Two axles over each joint. Do not quantise these impulses to film poses.
        for h in np.arange(space[0], space[-1], 0.918):
            i = np.interp(h, space, casts)
            x = np.interp(i, casts, pan)
            level = np.interp(i, casts, zoom)
            gap = np.interp(h + 0.295, space, casts) - i
            self.wood(i, x, 0.041 * level, 0.753)
            self.wood(i + gap, x, 0.027 * level, 0.864)
        for i in np.arange(157, 264, 4):
            x = np.interp(i, casts, pan)
            h = self.rng.uniform(0.137, 0.199)
            t = clock(h)
            air = self.noise(t, 1697, 895) + 0.616 * self.noise(t, 219, 102)
            u = t / h
            self.cue(
                i,
                air * (1 - np.exp(-t * 186)) * np.exp(-u * 4.32) * (1 - curve(0.811, 1, u)),
                x,
                0.043 * np.interp(i, casts, zoom),
            )
        self.whistle(161.972, 0.364, -0.633, 0.037)
        self.whistle(191.68, 0.497, -0.314, 0.056)
        self.whistle(198.483, 0.304, -0.198, 0.041)
        self.pin(211.171, -0.086, 0.049)
        self.brush(212.311, 1.241, [0.047, 0.751], 0.072, 1.423)
        self.pin(219.612, 0.513, 0.041)

    def firework(self, i, pan, weight):
        # Thin fuse whistle, soft impact, granular pops. No musical samples.
        t = clock(0.729)
        u = t / 0.729
        f = 823 + 516 * u + 281 * u**3 + 46 * np.sin(31 * t)
        air = self.noise(t, 1894, 1111) * 0.363 + 0.41 * np.sin(tau * np.cumsum(f) / RATE)
        self.cue(i - 8.5, air * np.sin(np.pi * u) ** 2.428, pan, 0.053 * weight)
        t = clock(1.369)
        pressure = (1 - np.exp(-t * 319)) * np.exp(-t * 4.619) * (1 - curve(0.896, 1.327, t))
        thunder = (
            self.noise(t, 118, 85) * 0.747
            + self.noise(t, 472, 287) * 0.418 * np.exp(-t * 4.1)
            + self.noise(t, 3986, 2340) * 0.469 * np.exp(-t * 28)
        )
        self.cue(i + 0.249, thunder * pressure, pan, 0.118 * weight)
        self.clay(i + 0.162, pan, 0.117 * weight, 0.816)
        h = clock(0.096)
        for j in range(round(51 * weight)):
            start = i + 1.427 + self.rng.random() ** 1.291 * 13.334
            hf = self.rng.uniform(1885, 6468)
            click = (
                self.noise(h, hf, hf * 0.289)
                * np.exp(-h * self.rng.uniform(72, 173))
                * (1 - np.exp(-1800 * h))
            )
            self.cue(
                start, click, pan + self.rng.uniform(-0.21, 0.22), self.rng.uniform(0.009, 0.037) * weight
            )
        self.wood(i + 0.921, pan, 0.068 * weight, 0.718, True)
        self.wood(i + 1.108, -0.53 * pan, 0.028 * weight, 1.247, True)

    def mix(self):
        self.room()
        self.roller()
        self.motions()
        self.parade()
        self.railway()
        for frame, pan, strength in [
            (225.701, 0.681, 0.622),
            (238.962, -0.431, 1.0),
            (242.471, 0.409, 0.89),
            (245.834, 0.716, 0.625),
        ]:
            self.firework(frame, pan, strength)
        self.pin(253.223, 0.035, 0.074)
        clean = self.buffer.copy()
        for lag, weight in [
            (16.71, 0.103),
            (27.41, 0.068),
            (43.221, 0.047),
            (79.3, 0.033),
            (138.2, 0.024),
            (237.36, 0.014),
        ]:
            n = round(lag * RATE * 0.001)
            self.buffer[n:] += weight * clean[:-n, ::-1]
        t = clock(SEC)
        fade = curve(0, 0.084, t) * (1 - curve(SEC - 0.461, SEC, t))
        return 0.923 * np.tanh(self.buffer * 3.568) * fade[:, None]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    arg = cli.parse_args()
    if arg.output.exists() or arg.output.suffix.lower() != ".wav":
        cli.error("Choose a new WAVE file")
    samples = Foley().mix()
    if not np.isfinite(samples).all() or np.max(np.abs(samples)) >= 1:
        raise ValueError("Out of range")
    arg.output.parent.mkdir(exist_ok=True, parents=True)
    with wave.open(str(arg.output), "wb") as target:
        target.setparams((2, 2, RATE, COUNT, "NONE", "not compressed"))
        target.writeframes(np.round(samples * 32767).astype("<i2").tobytes())
    print(SEC, "s / 48 kHz • peak", np.max(np.abs(samples)))


if __name__ == "__main__":
    main()
