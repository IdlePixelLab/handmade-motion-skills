"""Toy-room Foley. All pressure, noise and impact events are synthesized from scratch."""

from pathlib import Path
import argparse
import wave
import sys
import numpy as np

sys.dont_write_bytecode = True
base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base / "assets" / "lib"))
sys.path.insert(0, str(base / "assets" / "scenes"))
from star_cues import TIME, TOUCH, train_clock, POSES  # noqa: E402
import starpost_foley as train  # noqa: E402

RATE = 48000
SEC = POSES // 12
COUNT = RATE * SEC
tau = np.pi * 2


def curve(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3.0 - 2.0 * t)


def clock(d):
    return np.arange(round(d * RATE)) / RATE


class Foley:
    def __init__(self):
        self.rng = np.random.default_rng(235)
        self.buffer = np.zeros((COUNT, 2))

    def noise(self, t, center, width):
        f = np.fft.rfftfreq(len(t), 1.0 / RATE)
        sig = self.rng.normal(size=len(t))
        curve_db = np.exp(-0.5 * ((f - center) / width) ** 2) * curve(38, 98, f)
        buf = np.fft.irfft(np.fft.rfft(sig) * curve_db, n=len(t))
        return buf / np.std(buf)

    def cue(self, pose, signal, pan, gain):
        start = round(TIME.frame(pose) * RATE / 12)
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

    def poke(self, i, pan, level):
        self.brush(i - 1.48, 0.162, [pan + 0.06, pan], level * 0.78, 1.18)
        self.wood(i - 0.063, pan, level * 0.75, 1.027 + self.rng.uniform(-0.085, 0.066))
        t = clock(0.255)
        knee = curve(0, 0.006, t) * np.exp(-t / 0.051) * (1 - curve(0.2, 0.25, t))
        tear = (
            0.41 * self.noise(t, 470, 256)
            + 0.32 * self.noise(t, 2615, 1365)
            + 0.24 * self.noise(t, 7201, 1736)
        )
        self.cue(i, tear * knee, pan, level * 0.603)
        self.brush(i + 0.61, 0.119, [pan, pan + 0.09], level * 0.346, 1.43)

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
        for at, length, h, pan, g in [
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
            self.cue(at, sig * np.sin(np.pi * u) ** 2.4, pan, g)

    def drop(self, i, pan, level, ratio):
        """Air escaping a wool bubble as it settles into the brook."""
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

    def mix(self):
        # The score below uses pose numbers, not presentation frames.
        self.room()
        self.brush(0.93, 0.39, [0.56, 0.18], 0.027, 1.22)
        for hit, pan, approach, mass in (
            (16, 0.0, -0.83, 1.0),
            (36, -0.307, -0.93, 0.844),
            (58, -0.112, 0.915, 1.08),
            (81, -0.153, -0.879, 0.805),
            (103, 0.671, 0.954, 0.905),
            (128, 0.129, -0.835, 1.163),
        ):
            self.brush(hit - 12.27, 0.853, [approach, pan], 0.094 * mass, 1.0 / mass)
            self.brush(hit - 9.38, 0.683, [approach * 0.685, pan], 0.056 * mass, 1.45)
            self.wood(hit - 4.39, pan, 0.054 * mass, 0.76 / mass)
            self.poke(hit, pan, 0.171 * mass)
            self.brush(hit + 1.005, 0.383, [pan, pan * 0.84], 0.059 * mass, 0.905)
        # The green fringe unrolls past both sides of the lens.
        for d in (-1, 1):
            self.brush(16.56, 0.929, [0, 0.83 * d], 0.089, 0.776)
            self.brush(21.68, 0.853, [0.28 * d, 0.55 * d], 0.047, 1.27)
            self.wood(26.98 + d * 0.818, 0.48 * d, 0.054, 0.67 + d * 0.023)
        # Blue ripples travel out from the strike. The bridge is laid in staggered pairs.
        self.brush(37.78, 0.731, [-0.41, 0.583], 0.064, 1.314)
        for at, pos, v, h in [
            (38.79, -0.275, 0.114, 0.681),
            (40.127, -0.403, 0.089, 1.011),
            (40.886, -0.212, 0.057, 1.336),
            (42.311, 0.013, 0.08, 0.855),
            (43.72, 0.225, 0.097, 1.21),
            (45.05, 0.406, 0.064, 0.799),
        ]:
            self.drop(at, pos, v, h)
        for j in range(7):
            self.wood(
                45.02 + 0.745 * j,
                -0.06 + j * 0.008,
                0.048 + 0.019 * (j % 2),
                1.36 + self.rng.normal(0, 0.091),
            )
        self.wood(51.84, -0.04, 0.077, 0.939)
        # Raise the gate, walls, little turrets, and rotating brass rosette.
        self.brush(59.07, 0.911, [-0.206, 0.008], 0.089, 0.659)
        for at, pos, k in (
            (62.21, -0.089, 0.729),
            (65.45, -0.303, 0.89),
            (67.335, 0.218, 0.878),
            (69.71, -0.192, 1.131),
            (71.467, 0.194, 1.28),
        ):
            self.wood(at, pos, 0.094 if at < 69 else 0.064, k)
        self.brush(68.9, 0.38, [0.136, -0.053], 0.043, 1.73)
        self.wood(73.89, -0.056, 0.085, 0.851, True)
        # Caps curl into place, followed by a small metal snap.
        self.brush(82.31, 0.622, [-0.13, 0.24], 0.059, 1.19)
        for j, pos in enumerate((-0.146, 0.143, -0.357, 0.265, -0.476, 0.382)):
            self.wood(85.85 + 1.043 * j, pos, 0.055, 1.087 + self.rng.uniform(-0.184, 0.073))
        self.pin(92.88, -0.101, 0.102)
        # Two crowns rebound in succession, flowers open one petal at a time.
        self.brush(94.372, 0.823, [-0.878, -0.61], 0.058, 0.928)
        self.brush(105.21, 0.665, [0.68, -0.69], 0.068, 1.26)
        for j, d in enumerate((1, -1)):
            self.boop(108.57 + 2.533 * j, 0.67 * d, 0.117, 0.841 + 0.109 * j)
            for u in (0.5, 1.94, 2.709, 3.139, 4.534):
                self.boop(
                    110.35 + 2.852 * j + u,
                    d * (0.693 + self.rng.uniform(-0.2, 0.15)),
                    0.046,
                    self.rng.uniform(1.153, 1.954),
                )
        # Rails are stitched left to right; leave room for the final stroke.
        self.brush(114.24, 1.93, [-0.832, 0.871], 0.056, 1.442)
        for k in range(24):
            at = 115.066 + 0.973 * k + self.rng.uniform(-0.126, 0.123)
            vol = (0.037 + 0.021 * (k % 3 == 0)) * (0.38 if abs(at - 128) < 1.73 else 1)
            self.wood(at, -0.873 + 1.71 * k / 23, vol, self.rng.uniform(1.23, 1.58))
        self.brush(129.16, 0.812, [0.375, 0.041], 0.092, 0.684)
        for j in (0, 1):
            self.wood(132.92 + 1.531 * j, 0.096 + j * 0.168, 0.092, 0.87 + j * 0.046)
            self.boop(139.12 + 2.344 * j, 0.121 + j * 0.17, 0.133, 0.945 + 0.31 * j)
            self.wood(140.85 + 2.072 * j, 0.156 + j * 0.131, 0.083, 1.059, True)
        self.brush(138.62, 0.644, [0.919, 0.236], 0.072, 1.354)
        self.wood(145.963, 0.279, 0.126, 0.717)
        self.wood(148.77, 0.301, 0.066, 0.948)
        self.brush(147.768, 0.485, [0.202, 0.551], 0.049, 1.085)
        # Air and whistle keep their pitch. Only the rail texture follows the
        # train's slowing wheels. Crossfade it out as the carriage comes to rest.
        train.mix.fill(0)
        train.rng = np.random.default_rng(8745)
        train.scenery()
        train.steam_call(7.15, 0.34, 0.074)
        train.steam_call(7.59, 0.21, 0.058)
        t = clock(SEC)
        enter = curve(144 / 12, 158 / 12, t)[:, None]
        pos = (np.arange(COUNT) - 182 * (RATE // 12)) % train.N
        self.buffer = self.buffer * (1 - 0.58 * enter) + 0.725 * train.mix[pos] * enter
        train.mix.fill(0)
        train.roll()
        grid = np.arange(POSES + 1)
        travel = np.interp(t * 12, grid, [train_clock(j) for j in grid])
        index = ((travel - 187) * (RATE / 12)) % train.N
        lo = index.astype(int)
        alpha = (index - lo)[:, None]
        rails = train.mix[lo] * (1 - alpha) + train.mix[(lo + 1) % train.N] * alpha
        self.buffer += 0.73 * enter * (1 - curve(175 / 12, 202 / 12, t)[:, None]) * rails
        # Letter, paw brushing the bag, padded tap, then the answering wave.
        self.brush(TIME.action(169), 0.279, [-0.36, 0.17], 0.081, 1.26)
        self.wood(TIME.action(177.74), 0.06, 0.065, 1.06)
        self.brush(TIME.action(186), 0.327, [0.29, 0.58], 0.054, 0.82)
        self.brush(TIME.action(TOUCH - 0.52), 0.222, [0.46, 0.38], 0.101, 0.56)
        self.wood(TIME.action(TOUCH), 0.415, 0.132, 0.606)
        self.wood(TIME.action(TOUCH + 1.84), 0.446, 0.044, 1.255, True)
        for k in (201, 205.32, 209.04, 212.19):
            self.brush(TIME.action(k), 0.229, [0.387, 0.506], 0.043, 1.13)
        clean = self.buffer.copy()
        for delay, weight in [(14.9, 0.105), (28.4, 0.081), (48.3, 0.048), (84.6, 0.034), (141.1, 0.021)]:
            j = round(delay * RATE * 0.001)
            self.buffer[j:] += clean[:-j, ::-1] * weight
        fade = curve(0, 0.081, t) * (1 - curve(SEC - 0.17, SEC, t))
        return 0.967 * np.tanh(self.buffer * 2.76) * fade[:, None]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    arg = cli.parse_args()
    if arg.output.exists() or arg.output.suffix.lower() != ".wav":
        cli.error("Choose a new WAVE file")
    samples = Foley().mix()
    arg.output.parent.mkdir(exist_ok=True, parents=True)
    with wave.open(str(arg.output), "wb") as target:
        target.setparams((2, 2, RATE, COUNT, "NONE", "not compressed"))
        target.writeframes(np.round(samples * 32767).astype("<i2").tobytes())
    print(SEC, "s / 48 kHz • peak", np.max(np.abs(samples)))


if __name__ == "__main__":
    main()
