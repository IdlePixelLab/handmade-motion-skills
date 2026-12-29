"""Analytic motion shared by the animation and its mechanical sound cues."""

from math import sin, cos, atan2, pi
import numpy as np

RX, RY = 8.248, 5.481
theta = np.linspace(-pi, pi, 4097)
length = np.r_[0, np.hypot(np.diff(RX * np.sin(theta)), np.diff(RY * np.cos(theta))).cumsum()]
circuit = length[-1]
length -= circuit / 2


def at(d, off=0):
    a = np.interp((d + circuit / 2) % circuit - circuit / 2, length, theta)
    yaw = atan2(RY * sin(a), RX * cos(a))
    return (RX * sin(a) + off * sin(yaw), -RY * cos(a) - off * cos(yaw), yaw)


def distance(i):
    def ramp(a, b, u):
        t = min(1, max(0, (u - a) / (b - a)))
        return (b - a) * (0.5 * t * t * t * (2 - t)) + max(0, u - b)

    return -1.42 + 0.427 * (i - 200) - 0.339 * (ramp(172, 204, i) - 12.06) + 0.098 * ramp(211, 235, i)
