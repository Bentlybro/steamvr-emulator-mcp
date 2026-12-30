"""Finds where a game's laser ends, by comparing a picture without it to one with it. SteamVR's own: disc.py."""
import math

import cv2
import numpy as np

from ..body.lens import FULL

FAINT = 7      # how much brighter of 255 a thin laser makes a pixel at least
HAND = 330     # pixels: how far beside the hand the line may start, lasers don't all leave it at the same spot
NEAR = 420     # how far beside the wanted pixel it may pass
GAP = 26       # a gap in the line that is no end yet
WIDE = 6       # pixels to each side in which the line is followed


def _line(mask, hand, x, y):
    """The longest line that comes from the hand and passes the wanted pixel: a point on it, and its direction."""
    found = cv2.HoughLinesP(mask, 1, math.pi / 720, 50, minLineLength=80, maxLineGap=12)
    best, score = None, 0
    for x1, y1, x2, y2 in (found.reshape(-1, 4).astype(float) if found is not None else ()):
        if y1 < y2:
            x1, y1, x2, y2 = x2, y2, x1, y1
        long = math.hypot(x2 - x1, y2 - y1)
        dx, dy = (x2 - x1) / long, (y2 - y1) / long
        if dy > -.3 or abs(x1 + dx * (hand[1] - y1) / dy - hand[0]) > HAND or abs((x - x1) * dy - (y - y1) * dx) > NEAR:
            continue
        if long > score:
            best, score = (x1, y1, dx, dy), long
    return best


def end(without, with_it, x, y, before=None, hand=(1367, 2090)):
    """The pixel the laser ends at, or None.

    |before|: another picture without it, to know what moves by itself. |hand|: where the hand is."""
    a, b = (cv2.resize(np.asarray(p), FULL, interpolation=cv2.INTER_AREA).astype(np.int16) for p in (without, with_it))
    unknown = np.zeros(a.shape[:2], bool)
    if before is not None:
        c = cv2.resize(np.asarray(before), FULL, interpolation=cv2.INTER_AREA).astype(np.int16)
        unknown = cv2.dilate((np.abs(a - c).max(axis=2) > FAINT).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    for grew in ((b - a).min(axis=2), (b - a).max(axis=2)):      # a white laser, not a coloured glow; else a coloured laser
        thin = cv2.morphologyEx(np.clip(grew, 0, 255).astype(np.uint8), cv2.MORPH_TOPHAT, np.ones((25, 25), np.uint8))
        thin[unknown] = 0                                        # lines and dots, not whole pictures
        got = _line((thin > FAINT).astype(np.uint8) * 255, hand, x, y)
        if got:
            break
    if not got:
        return None
    x1, y1, dx, dy = got
    last = missed = aside = 0
    k = 0
    while missed <= GAP:
        k += 1
        px, py = x1 + dx * k - dy * aside, y1 + dy * k + dx * aside
        if not (WIDE < px < FULL[0] - WIDE and WIDE < py):
            break
        if py >= FULL[1] - WIDE:
            continue
        side = np.array([thin[int(py + dx * s), int(px - dy * s)] for s in range(-WIDE, WIDE + 1)], float)
        if side.max() > FAINT:
            last, missed = k, 0
            at = (side * np.arange(-WIDE, WIDE + 1)).sum() / side.sum()
            aside += max(-.3, min(.3, at * .2))                    # stays in the middle of it
            held = aside
        elif not unknown[int(py), int(px)]:
            missed += 1
    if last < 80:
        return None
    ex, ey = x1 + dx * (last - 2) - dy * held, y1 + dy * (last - 2) + dx * held
    return _over_white(a, ex, ey, dx, dy, x, y)


def _over_white(a, ex, ey, dx, dy, x, y):
    """A white laser cannot be seen on a white button: there the line goes on, to the spot nearest to the wanted one."""
    def white(k):
        px, py = int(ex + dx * k), int(ey + dy * k)
        return 0 <= px < FULL[0] and 0 <= py < FULL[1] and a[py, px].min() > 205
    reach = 6
    if not any(white(k) for k in range(2, 9)):
        return round(ex), round(ey)
    while white(reach) and reach < 400:
        reach += 1
    k = max(0, min(reach, (x - ex) * dx + (y - ey) * dy))
    return round(ex + dx * k), round(ey + dy * k)
