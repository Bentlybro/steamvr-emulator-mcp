"""Where a game's laser leaves the controller, and which way. Every game has its own; a few shots seen are enough to work it out."""
import json
import math
import os

import numpy as np

from .. import paths

FILE = paths.data("lasers.json")
KEPT = 30                                                    # shots, the newest
# where a laser sits on the hand, before anything was seen: metres right, up, back; degrees right, up
START = {"SteamVR touch": (-.007, -.03, .01, 0, -40), "SteamVR index": (-.006, -.015, .02, -5, -40),
         "touch": (-.007, -.03, .01, 0, -57), "index": (-.006, -.015, .02, -3, -67)}
# the same for single games: these are used as they are, nothing is learnt
EXACT = {"Somnium Space VR.exe index": (0, -.015, .13, -2.37, -44.6)}
LOOSE = np.array([.03, .03, .03, .2, .4])                    # how far off that may be: metres and radians
SURE = 4                                                     # from so many shots on, one that fits nothing is not believed


def turn(yaw, pitch):
    """Radians, right and up, to a matrix; -z is ahead."""
    c, s, d, e = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) @ np.array([[1, 0, 0], [0, d, -e], [0, e, d]])


def _start(name, kind):
    v = EXACT.get(f"{name} {kind}") or START.get(f"{name} {kind}") or START[kind]
    return np.array([*v[:3], math.radians(v[3]), math.radians(v[4])])


def _missed(ray, hand, yaw, pitch, hit):
    """How far the ray passes the spot, right and up, over the distance."""
    r = turn(yaw, pitch)
    to = hit - hand - r @ ray[:3]
    way = (r @ turn(ray[3], ray[4])).T @ to
    return way[:2] / max(.05, -way[2])


class Laser:
    def __init__(self):
        self.shots = {}
        if os.path.exists(FILE):
            with open(FILE, encoding="utf-8") as f:
                self.shots = json.load(f)

    @staticmethod
    def exact(name, kind):
        return f"{name} {kind}" in EXACT

    def ray(self, name, kind):
        """Where it starts in the controller, and its direction."""
        start = _start(name, kind)
        ray, rows = start.copy(), [(np.array(h), y, p, np.array(t)) for h, y, p, t in self.shots.get(f"{name} {kind}", [])]
        if not rows or self.exact(name, kind):
            return ray

        def off(v):
            return np.concatenate([_missed(v, *row) / .004 for row in rows] + [(v - start) / LOOSE])

        def weighed(v):
            now, w = off(v), np.ones(len(rows) * 2 + 5)
            if len(rows) >= SURE:                            # a shot that fits nothing was seen wrong
                far = np.hypot(now[:-5:2], now[1:-5:2])
                w[:-5] = np.repeat(1 / np.sqrt(1 + (far / 6) ** 2), 2)
            return now * w, w
        brake = 1e-2
        now, w = weighed(ray)
        for _ in range(40):
            slope = np.array([(off(ray + step) * w - now) / 1e-5 for step in np.eye(5) * 1e-5]).T
            square = slope.T @ slope
            new = ray - np.linalg.solve(square + brake * np.diag(np.diag(square)), slope.T @ now)
            then, w_new = weighed(new)
            if then @ then < now @ now:                      # only steps that make it better
                ray, now, w, brake = new, then, w_new, brake / 5
            else:
                brake *= 8
            if brake > 1e6:
                break
        return ray

    def turned(self, name, kind, hand, spot):
        """The controller's yaw and pitch, radians, so that the laser from |hand| ends at |spot|."""
        ray, hand, spot = self.ray(name, kind), np.array(hand), np.array(spot)
        d = spot - hand
        at = np.array([math.atan2(d[0], -d[2]) - ray[3], math.atan2(d[1], math.hypot(d[0], d[2])) - ray[4]])
        for _ in range(12):
            now = _missed(ray, hand, *at, spot)
            slope = np.array([(_missed(ray, hand, *(at + step), spot) - now) / 1e-5 for step in np.eye(2) * 1e-5]).T
            at = at - np.linalg.lstsq(slope, now, rcond=None)[0]
        return at

    def was(self, name, kind, hand, yaw, pitch, hit):
        """Held like this, it was seen to end there."""
        key = f"{name} {kind}"
        shot = [[float(v) for v in hand], float(yaw), float(pitch), [float(v) for v in hit]]
        self.shots[key] = (self.shots.get(key, []) + [shot])[-KEPT:]
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(self.shots, f)

    def forget(self, name="", kind=""):
        self.shots = {k: v for k, v in self.shots.items() if name and k != f"{name} {kind}"}
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(self.shots, f)
