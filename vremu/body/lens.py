"""The left eye, as in src/driver/headset.cpp: tangents of its edges, and how far it is from the middle of the head, metres."""

OUTER, INNER, UP, DOWN, EYE = 1.28, .93, 1.19, 1.03, -.0315   # as games draw it: SteamVR swaps the driver's kUp and kDown
WIDE, TALL = FULL = 1512, 1680   # what every pixel in the tools means, whatever size SteamVR draws
