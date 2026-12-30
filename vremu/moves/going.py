"""Walks with the stick, and looks with both eyes before every few steps."""
import time

from ..sight import depth, eyes, sheets

STOP, STEP = 1.1, .5     # metres that must stay free; seconds the stick is pushed between two looks


def ways(person):
    return depth.free(depth.metres(*eyes.both()), person.s.head)


def said(free):
    return ", ".join(f"{'ahead' if not t else f'{abs(t)} left' if t < 0 else f'{t} right'} {'far' if m >= depth.FAR else f'{m} m'}"
                     for t, m in free.items())


def go(person, seconds, push=1.):
    """Ahead until something is near or the time is over; what stopped it, the free ways, and the pictures on the way."""
    for hand, side in ('l', -.22), ('r', .22):       # arms down, out of the picture; the head keeps its direction
        person.hand(hand, side, -.6, .1)
        person.aim(hand, 0, 0)
    start, seen, names, stick = time.time(), [], [], person.s.hands[0].stick
    why = "time over"
    try:
        while time.time() - start < seconds:
            a, b = eyes.both()
            free = depth.free(depth.metres(a, b), person.s.head)
            if not seen or time.time() - start > len(seen) * seconds / 6:
                seen.append(a)
                names.append(f"{time.time() - start:.1f} s, {free[0]} m")
            if free[0] < STOP:
                why = "something is in the way"
                break
            stick[:] = (0, push if free[0] > 3 else push * .6)
            time.sleep(STEP if free[0] > 3 else STEP / 2)
    finally:
        stick[:] = (0, 0)
    time.sleep(.3)
    seen.append(eyes.left())
    names.append("end")
    return why, ways(person), sheets.sheet(seen, names)
