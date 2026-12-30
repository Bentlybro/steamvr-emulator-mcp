"""The pretend person: moves the head and hands, and presses buttons."""
import math
import time

from . import memory
from .lens import DOWN, EYE, INNER, OUTER, TALL, UP, WIDE
from .turns import angles, turned

BUTTONS = {"lower": 1, "upper": 2, "stick": 4, "system": 8, "rest": 16}
TICK = 1 / 90


class Player:
    def __init__(self):
        self.s, self.block = memory.attach()

    def side(self, word):
        return self.s.hands["lr".index(word[0].lower())]

    def yaw(self):
        return angles(self.s.head.rotation)[0]

    def over(self, seconds, step):
        """step(0..1), gently."""
        start = time.perf_counter()
        while True:
            t = 1 if seconds <= 0 else min(1, (time.perf_counter() - start) / seconds)
            step(t * t * (3 - 2 * t))
            if t >= 1:
                return
            time.sleep(TICK)

    def from_head(self, right, up, ahead):
        a, (x, y, z) = math.radians(self.yaw()), self.s.head.position
        return x + right * math.cos(a) + ahead * math.sin(a), y + up, z + right * math.sin(a) - ahead * math.cos(a)

    def stand(self):
        s = self.s
        s.worn = 1
        s.head.position[:], s.head.rotation[:] = (0, 1.7, 0), (1, 0, 0, 0)
        for i, h in enumerate(s.hands):
            h.tracked, h.pressed, h.touched, h.trigger, h.grip = 1, 0, 0, 0, 0
            h.stick[:] = (0, 0)
            h.pose.position[:], h.pose.rotation[:] = ((-.22, .22)[i], 1.15, -.35), (1, 0, 0, 0)

    def look(self, yaw, pitch, seconds=.5):
        y0, p0 = angles(self.s.head.rotation)
        yaw = y0 + (float(yaw) - y0 + 180) % 360 - 180

        def step(t):
            self.s.head.rotation[:] = turned(y0 + (yaw - y0) * t, p0 + (float(pitch) - p0) * t)
        self.over(float(seconds), step)

    def walk(self, x, z, seconds=1):
        parts = [self.s.head] + [h.pose for h in self.s.hands]
        was = [tuple(p.position) for p in parts]

        def step(t):
            for p, w in zip(parts, was):
                p.position[:] = (w[0] + float(x) * t, w[1], w[2] - float(z) * t)
        self.over(float(seconds), step)

    def aim(self, hand, yaw, pitch):
        self.side(hand).pose.rotation[:] = turned(self.yaw() + float(yaw), float(pitch))

    def hand(self, hand, right, up, ahead):
        self.side(hand).pose.position[:] = self.from_head(float(right), float(up), float(ahead))

    def spot(self, px, py, metres):
        """Where in the room that pixel of the left eye is, so far ahead."""
        d = float(metres)
        right, up = (float(px) / WIDE * (OUTER + INNER) - OUTER) * d + EYE, (UP - float(py) / TALL * (UP + DOWN)) * d
        pitch = math.radians(angles(self.s.head.rotation)[1])
        return self.from_head(right, up * math.cos(pitch) + d * math.sin(pitch), d * math.cos(pitch) - up * math.sin(pitch))

    def turn(self, hand, yaw, pitch):
        """A hand to radians in the room."""
        self.side(hand).pose.rotation[:] = turned(math.degrees(yaw), math.degrees(pitch))

    def hold(self, hand, button, on=1):
        """Pressed until let go of: `hold l grip`, `hold l grip 0`."""
        h, on = self.side(hand), int(on)
        if button in ("trigger", "grip"):
            setattr(h, button, on)
        elif on:
            h.pressed |= BUTTONS[button]
        else:
            h.pressed &= ~BUTTONS[button]

    def press(self, hand, button, ms=120):
        self.hold(hand, button)
        time.sleep(float(ms) / 1000)
        self.hold(hand, button, 0)

    def stick(self, hand, x, y, ms=300):
        h = self.side(hand)
        h.stick[:] = (float(x), float(y))
        time.sleep(float(ms) / 1000)
        h.stick[:] = (0, 0)

    def state(self):
        s, before, shown = self.s, self.s.running, self.s.presented
        time.sleep(.5)
        rows = ["driver " + ("running" if s.running != before else "STOPPED") + f", screen {(s.presented - shown) * 2} pictures a second"]
        for name, p in ("head", s.head), ("left", s.hands[0].pose), ("right", s.hands[1].pose):
            yaw, pitch = angles(p.rotation)
            rows.append(f"{name} at {[round(v, 2) for v in p.position]} yaw {yaw:.0f} pitch {pitch:.0f}")
        return "\n".join(rows + [f"buzzes {list(s.buzzes)}"])
