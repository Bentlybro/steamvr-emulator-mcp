"""Finds the small light blue disc with a dark ring that SteamVR's own laser ends in."""
import cv2
import numpy as np

from ..body.lens import FULL

COLOUR = np.array([112, 200, 232])     # red, green, blue
LIKE = 42                              # how far a colour may be from it
SMALL, LARGE = 20, 160                 # pixels it covers


def end(without, with_it, x, y, _=None):
    """The middle of the disc nearest to the wanted pixel, or None."""
    a, b = (cv2.resize(np.asarray(p), FULL, interpolation=cv2.INTER_AREA).astype(np.int16) for p in (without, with_it))
    mask = (np.abs(b - COLOUR).max(axis=2) < LIKE) & (np.abs(b - a).max(axis=2) > 12)
    count, _, about, middles = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    best, far = None, 1e9
    for i in range(1, count):
        left, top, wide, tall, size = about[i]
        if not SMALL <= size <= LARGE or max(wide, tall) > 1.5 * min(wide, tall) or size < .6 * wide * tall:
            continue
        if not _ringed(b, left, top, wide, tall):
            continue
        off = np.hypot(middles[i][0] - x, middles[i][1] - y)
        if off < far:
            best, far = (round(middles[i][0]), round(middles[i][1])), off
    return best


def _ringed(b, left, top, wide, tall):
    """Darker all around than inside."""
    cx, cy, r = left + wide / 2 - .5, top + tall / 2 - .5, max(wide, tall) / 2 + 1.5
    turn = np.arange(16) * np.pi / 8
    px, py = (cx + r * np.cos(turn)).round().astype(int), (cy + r * np.sin(turn)).round().astype(int)
    if px.min() < 0 or py.min() < 0 or px.max() >= FULL[0] or py.max() >= FULL[1]:
        return False
    return np.median(b[py, px].sum(axis=1)) < .62 * COLOUR.sum()
