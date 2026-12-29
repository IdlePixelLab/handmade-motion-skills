"""Build the eight-second Star Post ambience and toy train from scratch.
Use Python 3.10+ and NumPy. No recordings or music. All delays wrap at the edit.
"""

from pathlib import Path
import wave
import argparse
import numpy as np

RATE = 48000
SEC = 8
N = RATE * SEC
TAU = np.pi * 2
rng = np.random.default_rng(8745)
mix = np.zeros((N, 2))
T = np.arange(N) / RATE


def clock(duration):
    return np.arange(round(duration * RATE)) / RATE


def soft(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def air(t, center, bandwidth):
    """A resonant air cavity excited by turbulent air."""
    f = np.fft.rfftfreq(len(t), 1 / RATE)
    shape = np.exp(-0.5 * ((f - center) / bandwidth) ** 2) * soft(52, 108, f)
    a = np.fft.irfft(np.fft.rfft(rng.normal(size=len(t))) * shape, n=len(t))
    return a / np.std(a)


def pan(pos):
    a = (np.clip(pos, -1, 1) + 1) * np.pi / 4
    return np.array([np.cos(a), np.sin(a)]).T


def spot(at, signal, pos, level):
    v = signal[:, None] * pan(pos) * level
    j = round(at * RATE) % N
    top = min(len(signal), N - j)
    mix[j : j + top] += v[:top]
    if len(signal) > top:
        mix[: len(signal) - top] += v[top:]


def track(t):
    v = ((t / SEC + 0.358) % 1) - 0.358
    return 26.98 * v - 14.08 * np.sin(TAU * v) / TAU


def travel(d):
    return -2.623 + 0.94 * d


def hearing(x):
    """Smooth spatial window. The jump to the far end happens in the silent region."""
    return (1 - soft(5, 9.50, np.abs(x))) / (1 + (0.12 * x) ** 2)


def scenery():
    for d in [-1, 1]:
        wind = air(T, 335, 235) + 0.31 * air(T, 1520, 820) + 0.1 * air(T, 5420, 1105)
        spot(
            0,
            wind * (1 + 0.19 * np.cos(T * TAU * 2 / SEC + 1.1 * d) + 0.11 * np.sin(T * TAU * 5 / SEC + d)),
            d * 0.71,
            0.010,
        )
    # Two distant birds call irregularly near the trees, away from the close whistle.
    for sec, length, p, h, z, a in [
        (3.98, 0.168, 0.53, 3350, -1200, 0.013),
        (4.187, 0.092, 0.48, 3030, -520, 0.011),
        (4.80, 0.135, -0.47, 2610, -770, 0.016),
        (5.02, 0.18, -0.48, 2757, -1040, 0.012),
        (7.57, 0.126, 0.46, 3220, -1290, 0.011),
        (0.303, 0.104, 0.45, 3300, -915, 0.008),
    ]:
        t = clock(length)
        u = t / length
        freq = h + z * u + np.sin(1.3 * np.pi * u) * 381 + np.sin(103 * t) * 44
        wavelet = np.sin(TAU * np.cumsum(freq) / RATE)
        b = (wavelet + 0.042 * air(t, 4012, 701)) * (np.sin(np.pi * u) ** 2.9)
        spot(sec, b, p, a)
        spot(sec + 0.072, b, -p * 0.25, a * 0.184)


def roll():
    # Close, short wooden chassis rumbles follow the arc-length speed.
    x = travel(track(T))
    norm = hearing(x)
    texture = 0.56 * air(T, 114, 49) + 0.25 * air(T, 332, 93) + 0.077 * air(T, 1118, 303)
    lateral = 1 + 0.31 * np.sin(track(T) * TAU / 0.702) + 0.12 * np.sin(track(T) * TAU / 0.332)
    spot(0, texture * norm * lateral, np.tanh(x / 7.4) * 0.84, 0.046)
    # Axles excite paired short knocks at the rail joints. The same travel law as mailrail.py.
    ts = np.linspace(-2.86, 5.134, 5101)
    ds = track(ts)
    for contact in np.arange(-9.22, 13, 0.391 * 2):
        for off, amp in [(-0.11, 1.0), (0.117, 0.64), (2.66, 0.304), (4.78, 0.28)]:
            k = contact + off
            if k <= ds[0] or k >= ds[-1]:
                continue
            sec = np.interp(k, ds, ts)
            x = travel(contact)
            intensity = amp * hearing(x) * rng.uniform(0.81, 1.19)
            if not intensity:
                continue
            t = clock(0.152)
            impulse = 1 - np.exp(-t * 1750)
            f = rng.uniform(0.932, 1.064)
            knock = sum(
                w * np.exp(-t / q) * np.sin(TAU * p * f * t + phase)
                for p, q, w, phase in [
                    (186, 0.025, 1.0, 0.2),
                    (438, 0.024, 0.55, -0.34),
                    (816, 0.02, 0.56, 0.5),
                    (1397, 0.014, 0.33, 0.81),
                    (2350, 0.008, 0.33, -0.09),
                    (4840, 0.006, 0.07, -0.42),
                ]
            )
            grit = 0.328 * air(t, 1730, 940) * np.exp(-t * 136) + 0.094 * air(t, 5209, 1634) * np.exp(
                -t * 262
            )
            spot(
                sec + rng.normal(0, 0.0015),
                impulse * (knock + grit),
                0.833 * np.tanh(x / 6),
                intensity * 0.173,
            )
    for j in range(16):
        # The steam wads emerge every half second, just above the stack.
        sec = 0.246 + j * 0.50
        x = travel(track(sec) + 0.83)
        t = clock(0.438)
        env = soft(0, 0.038, t) * np.exp(-t / (0.134 if j % 2 else 0.161)) * (1 - soft(0.23, 0.43, t))
        puff = (
            0.72 * air(t, 414, 154)
            + 0.66 * air(t, 1330, 580)
            + 0.24 * air(t, 3126, 1076)
            + 0.17 * air(t, 370, 87) * np.exp(-t * 22)
        )
        pos = 0.79 * np.tanh(x / 6.6)
        spot(sec - 0.023, puff * env, pos, hearing(x) * (0.070 if j % 2 else 0.089))
        spot(sec + 0.035, puff * env, -pos, 0.011 * hearing(x))


def steam_call(sec, length, level):
    """Air entering a small toy whistle. Pitch droops as pressure is released."""
    t = clock(length)
    u = t / length
    x = travel(track(sec) + 0.61)
    pos = 0.76 * np.tanh(x / 6.6)
    attack = soft(0.005, 0.146, u)
    shut = soft(0.58, 0.982, u)
    env = attack * (1 - shut) * (0.97 + 0.045 * np.cos(t * 32))
    flutter = np.interp(
        t, np.arange(0, length, 0.011), rng.normal(0, 1.24, len(np.arange(0, length, 0.011)))
    )
    f = (761 if sec < 3 else 726) - 67 * np.exp(-u * 18) + 8 * np.sin(25 * t) - shut * 68 + flutter
    signal = np.zeros(len(t))
    for mod, weight, phase in [
        (1.0, 1.0, 0.0),
        (1.016, 0.178, 0.3),
        (2.009, 0.162, 0.7),
        (3.037, 0.096, 1.5),
        (4.012, 0.028, 0.14),
    ]:
        signal += np.sin(TAU * np.cumsum(f * mod) / RATE + phase) * weight
    call = (signal + 0.065 * air(t, 847, 71) + 0.028 * air(t, 2405, 439)) * env
    for lag, lev, p in [
        (0, 1, pos),
        (0.044, 0.275, pos - 0.16),
        (0.083, 0.208, -pos + 0.09),
        (0.123, 0.129, pos),
        (0.225, 0.056, 0.01),
        (0.316, 0.033, -pos),
    ]:
        spot(sec + lag, call, p, level * lev)
    t = clock(length + 0.27)
    h = (
        (air(t, 2146, 996) + 0.48 * air(t, 4355, 622))
        * soft(0, 0.08, t)
        * np.exp(-t * 4.3)
        * (1 - soft(length, length + 0.27, t))
    )
    spot(sec - 0.048, h, pos, 0.24 * level)


def build(path):
    scenery()
    roll()
    steam_call(0.812, 0.509, 0.118)
    steam_call(6.051, 0.325, 0.072)
    # Short early reflections off the painted backdrop and the side flats.
    dry = mix.copy()
    for delta, scale in [
        (13.6, 0.109),
        (29.2, 0.091),
        (44.1, 0.059),
        (60.3, 0.048),
        (103.8, 0.031),
        (171.7, 0.02),
    ]:
        mix[:] += np.roll(dry[:, ::-1], round(delta * RATE * 0.001), axis=0) * scale
    out = np.tanh(mix * 2.315) * 0.93
    path.parent.mkdir(exist_ok=True, parents=True)
    with wave.open(str(path), "wb") as f:
        f.setparams((2, 2, RATE, N, "NONE", "not compressed"))
        f.writeframes(np.round(out * 32767).astype("<i2").tobytes())
    print(path, len(out), round(np.max(np.abs(out)), 4), round(np.std(out), 4))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    opt = cli.parse_args()
    if opt.output.suffix.lower() != ".wav" or opt.output.exists():
        cli.error("Choose a new .wav file")
    build(opt.output)
