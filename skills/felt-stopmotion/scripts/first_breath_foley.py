"""Toy-room Foley. All pressure, noise and impact events are synthesized from scratch."""

from pathlib import Path
import argparse
import wave
import numpy as np

RATE = 48000
SEC = 9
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
        crunch = self.noise(t, 4150 * timbre, 1495) * 0.207
        spots = self.rng.uniform(size=len(t)) > 0.997
        grit = np.convolve(
            spots * self.rng.uniform(0.1, 0.84, len(t)), np.exp(-np.arange(170) / 39), "same"
        )
        air = rasp * evolve + crunch * grit * 5 + self.noise(t, 177, 111) * 0.31
        env = np.sin(np.pi * u) ** 2.65
        self.cue(i, air * env, np.interp(u, [0, 1], pan), level * 0.44)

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
                0.011,
            )
        # Sparrows through the open window
        for at, length, h, pan, g in [
            (1.4, 0.156, 2893, -0.46, 0.015),
            (4.8, 0.115, 2454, -0.46, 0.009),
            (91, 0.116, 3543, 0.63, 0.011),
            (93, 0.16, 3238, 0.65, 0.008),
            (102, 0.143, 2857, -0.48, 0.011),
        ]:
            t = clock(length)
            u = t / length
            f = h + 396 * np.sin(u * 3.4) - 1025 * u**2 + 35 * np.sin(136 * t)
            sig = np.sin(tau * np.cumsum(f) / RATE) + 0.055 * self.noise(t, h, 449)
            self.cue(at, sig * np.sin(np.pi * u) ** 2.4, pan, g)

    def mix(self):
        self.room()
        self.brush(2.1, 0.677, [-0.73, 0.025], 0.032, 1.3)
        self.brush(6.4, 1.0, [-0.8, 0.033], 0.074, 0.95)
        self.brush(10.8, 0.866, [0.715, -0.033], 0.079, 0.84)
        self.wood(17.31, -0.084, 0.087, 0.661)
        self.wood(20.58, 0.14, 0.067, 0.75)
        for k, at in enumerate((22, 28, 34, 40, 46)):
            self.poke(at, [-0.136, 0.103, -0.065, 0.146, 0.006][k], (0.127, 0.138, 0.164, 0.139, 0.17)[k])
        for at, pos, k in [(35, -0.11, 0.75), (39, 0.11, 0.83)]:
            self.wood(at, pos, 0.042, k)
        for at, pos, k in [(49.26, -0.151, 0.91), (53.2, 0.155, 1.22)]:
            self.brush(at - 1.69, 0.323, [0, pos], 0.062, 1.33)
            self.boop(at, pos, 0.143, k)
        for at, d in [(54, -1), (58.5, 1)]:
            self.brush(at - 5.1, 0.43, [0.48 * d, 0.31 * d], 0.03, 1.21)
            self.wood(at - 0.11, 0.372 * d, 0.038, 1.06, True)
            self.brush(at - 0.6, 0.38, [0.31 * d, 0.12 * d], 0.033, 1.433)
            self.wood(at + 7, 0.11 * d, 0.128, 1.06 if d > 0 else 0.875, True)
            self.boop(at + 7.24, 0.094 * d, 0.057, 0.625)
        self.brush(63.5, 1.13, [-0.693, 0], 0.066, 1.12)
        self.wood(76.6, -0.047, 0.091, 0.763)
        self.brush(77, 0.328, [-0.09, 0.067], 0.042, 1.641)
        for i in (82, 85.8):
            t = clock(0.262)
            f = 79 + 49 * np.exp(-t * 44)
            throb = (
                (np.sin(tau * np.cumsum(f) / RATE) + 0.143 * self.noise(t, 216, 86))
                * curve(0, 0.012, t)
                * np.exp(-t / 0.07)
            )
            self.cue(i - 0.183, throb * (1 - curve(0.184, 0.26, t)), 0, 0.264 if i == 82 else 0.209)
            self.wood(i, 0, 0.071, 0.671)
        for i in [84, 98]:
            self.brush(i - 0.767, 0.138, [0.01, 0.082], 0.047, 1.437)
        self.brush(86.3, 0.68, [-0.09, 0.37], 0.054, 0.77)
        for i in (93.47, 97.55, 101.11, 104.64):
            self.brush(i - 1.25, 0.24, [0.33, 0.23], 0.033, 1.15)
        clean = self.buffer.copy()
        for delay, weight in [(14.9, 0.105), (28.4, 0.081), (48.3, 0.048), (84.6, 0.034), (141.1, 0.021)]:
            j = round(delay * RATE * 0.001)
            self.buffer[j:] += clean[:-j, ::-1] * weight
        times = clock(SEC)
        fade = curve(0, 0.071, times) * (1 - curve(SEC - 0.11, SEC, times))
        return 0.999 * np.tanh(self.buffer * 2.8) * fade[:, None]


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
    print("9 s / 48 kHz • peak", np.max(np.abs(samples)))


if __name__ == "__main__":
    main()
