"""Points the laser at a pixel: measures how far that is with both eyes, looks where the laser ended, learns, and aims again."""
import math
import time

from ..sight import depth, eyes
from ..steam import sizes
from . import disc, dot
from .laser import Laser

GOOD, NEARLY, TRIES, GUESS = 6, 16, 5, 1.7         # pixels it may be off, and after three shots; metres when the eyes cannot tell
BESIDE = (0, 70), (0, -70), (0, 160), (0, -160)    # where to look for a laser that passed the page
SETTLE = .35
FADES = .4                                         # a laser that was gone needs so much longer to show again
FAR = 20                                           # metres


def aim(person, laser, x, y, metres=0.):
    """What was measured, in words."""
    name, kind = eyes.who(), sizes.controllers()
    hand = tuple(person.side("r").pose.position)
    person.aim("r", 150, 0)                        # the laser out of sight, to see the page without it
    time.sleep(SETTLE)
    if not laser.exact(name, kind):
        before = eyes.left()
        time.sleep(FADES)
    clean, other = eyes.both()
    field = depth.metres(clean, other)
    found = depth.at(field, x, y)
    if metres <= 0 and found and found >= FAR:
        return f"{name}: only sky or something very far there, no laser ends on it"
    metres = metres if metres > 0 else found or GUESS
    told = f"{name}, {metres:.2f} m away" + ("" if found else " (a guess)")
    if laser.exact(name, kind):
        person.turn("r", *laser.turned(name, kind, hand, person.spot(x, y, metres)))
        time.sleep(SETTLE)
        return f"{told}; aimed by this game's own numbers"
    find = disc.end if name == "SteamVR" else dot.end
    to = laser.turned(name, kind, hand, person.spot(x, y, metres))
    beside, best, shown, seen = iter(BESIDE), None, False, 0
    for _ in range(TRIES + len(BESIDE)):
        person.turn("r", *to)
        time.sleep(SETTLE if shown else SETTLE + FADES)
        ended = find(clean, eyes.both()[0], x, y, before)
        shown = bool(ended)
        if not ended:
            step = next(beside, None) if not best else None
            if not step:
                break
            to = laser.turned(name, kind, hand, person.spot(x + step[0], y + step[1], metres))
            continue
        off = math.hypot(ended[0] - x, ended[1] - y)
        if not best or off < best[0]:
            best = off, to, ended
        deep = depth.at(field, *ended)
        if deep and deep < FAR:
            laser.was(name, kind, hand, *to, person.spot(*ended, deep))
        seen += 1
        if off <= (GOOD if seen < 3 else NEARLY):
            return f"{told}; the laser ends at {ended[0]}, {ended[1]}: on it, {off:.0f} pixels off"
        want, had = (_angles(hand, person.spot(*pixel, metres)) for pixel in ((x, y), ended))
        share = 1 if seen < 2 else .55                                 # a glowing button hides the tip a little: don't swing around it
        to = to[0] + share * (want[0] - had[0]), to[1] + share * (want[1] - had[1])
    if not best:
        return f"{told}; the laser's end was not found: look for it in the picture"
    person.turn("r", *best[1])
    time.sleep(SETTLE)
    return f"{told}; the laser ends at {best[2][0]}, {best[2][1]}, {best[0]:.0f} pixels off: look"


def point(person, hand, px, py, metres=.9):
    """The laser to a pixel, as far as it is known by now: nothing is measured or learnt."""
    at = tuple(person.side(hand).pose.position)
    person.turn(hand, *Laser().turned(eyes.who(), sizes.controllers(), at, person.spot(px, py, metres)))


def _angles(hand, spot):
    right, up, back = (s - h for s, h in zip(spot, hand))
    return math.atan2(right, -back), math.atan2(up, math.hypot(right, back))
