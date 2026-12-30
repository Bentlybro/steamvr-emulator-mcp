"""Degrees to quaternions and back."""
import math


def turned(yaw, pitch):
    """Degrees to w x y z: right and up are positive, -z is ahead."""
    y, p = math.radians(-yaw) / 2, math.radians(pitch) / 2
    return (math.cos(y) * math.cos(p), math.cos(y) * math.sin(p), math.sin(y) * math.cos(p), -math.sin(y) * math.sin(p))


def angles(q):
    w, x, y, z = q
    ahead = (-2 * (x * z + w * y), -2 * (y * z - w * x), -(1 - 2 * (x * x + y * y)))
    return math.degrees(math.atan2(ahead[0], -ahead[2])), math.degrees(math.asin(max(-1, min(1, ahead[1]))))
