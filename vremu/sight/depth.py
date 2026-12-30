"""How far away things are, from the shift between the left and the right eye."""
import math

import cv2
import numpy as np
from PIL import Image

from ..body.lens import DOWN, EYE, INNER, OUTER, TALL, UP, WIDE
from ..body.turns import angles

W, H = 1008, 1120                                # the size it is worked out at
APART = -2 * EYE                                 # metres between the eyes
SKEW = (OUTER - INNER) / (OUTER + INNER) * W     # the eyes look past each other by so many pixels, whatever the distance
SHIFT = APART / (OUTER + INNER) * W              # and by so many more at one metre
STEPS = 128                                      # the nearest it can tell: SHIFT / STEPS, 22 cm
OWN = .75                                        # nearer than this are one's own arms and laser
TURNS = (-30, -15, 0, 15, 30)
FAR = 25.                                        # beyond this one step of the shift is most of the distance


def _grey(picture):
    small = cv2.resize(np.asarray(picture), (W, H), interpolation=cv2.INTER_AREA)
    return cv2.createCLAHE(4, (8, 8)).apply(cv2.cvtColor(small, cv2.COLOR_RGB2GRAY))   # dark rooms have edges too


def metres(left, right):
    """For every pixel of W x H the metres straight ahead; nan where it cannot be told."""
    a, b = _grey(left), _grey(right)
    b = cv2.warpAffine(b, np.float32([[1, 0, SKEW], [0, 1, 0]]), (W, H))
    find = cv2.StereoSGBM_create(0, STEPS, 7, 8 * 49, 32 * 49, 1, 31, 8, 120, 2, cv2.STEREO_SGBM_MODE_SGBM_3WAY)
    # room at the left edge, or its first STEPS columns are never matched
    pad = [cv2.copyMakeBorder(p, 0, 0, STEPS, 0, cv2.BORDER_REPLICATE) for p in (a, b)]
    shift = find.compute(*pad)[:, STEPS:].astype(np.float32) / 16
    out = np.where(shift > SHIFT / FAR, SHIFT / np.maximum(shift, .01), FAR)
    out[shift < 0] = np.nan
    out[:, :int(SKEW) + 1] = np.nan   # only the left eye sees this strip
    return out


def at(field, x, y, most=60):
    """The metres at a pixel of the full left picture, from what is known around it; None if nothing is."""
    cx, cy = int(x * W / WIDE), int(y * H / TALL)
    for r in (4, 10, 25, most):
        cut = field[max(0, cy - r):cy + r + 1, max(0, cx - r):cx + r + 1]
        if np.isfinite(cut).sum() > cut.size * .3:
            return float(np.nanmedian(cut))
    return None


def free(field, head, wide=.35):
    """How many metres are free to walk, by degrees to the right of the view: things from the shin to the head count."""
    pitch, tall = math.radians(angles(head.rotation)[1]), head.position[1]
    tx = np.linspace(-OUTER, INNER, W, dtype=np.float32)[None, :]
    ty = np.linspace(UP, -DOWN, H, dtype=np.float32)[:, None]
    right, over = tx * field + EYE, ty * field
    up, ahead = over * math.cos(pitch) + field * math.sin(pitch), field * math.cos(pitch) - over * math.sin(pitch)
    body = np.isfinite(field) & (up > .35 - tall) & (up < .1) & (field < FAR)
    own = body & (field < OWN)
    if own.sum() > body.sum() * .4:
        return dict.fromkeys(TURNS, 0.)          # not an arm: a wall right before the eyes
    body &= ~own
    right, ahead = right[body], ahead[body]
    ways = {}
    for turn in TURNS:
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        aside, along = right * c - ahead * s, right * s + ahead * c
        met = np.sort(along[(abs(aside) < wide) & (along > .3)])
        ways[turn] = round(float(met[150]), 1) if len(met) > 150 else FAR   # a few lone pixels are mistakes
    return ways


def picture(left, field):
    """The left picture, tinted: red near, blue far, untouched where it is not known."""
    known = np.isfinite(field)
    near = np.where(known, 255 * np.clip(1 - np.log(np.where(known, field, 1) / .4) / math.log(FAR / .4), 0, 1), 0).astype(np.uint8)
    tint = cv2.cvtColor(cv2.applyColorMap(near, cv2.COLORMAP_JET), cv2.COLOR_BGR2RGB)
    base = cv2.resize(np.asarray(left), (W, H), interpolation=cv2.INTER_AREA)
    return Image.fromarray(np.where(known[..., None], (base * .45 + tint * .55).astype(np.uint8), base))
