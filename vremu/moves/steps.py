"""A list of moves in one go. Each step is a line of words, as for vr.py; every `see` puts a picture on the sheet."""
import shlex
import time

from ..body.player import Player
from ..sight import eyes, sheets

MOVES = ("stand", "look", "walk", "aim", "hand", "press", "hold", "stick")   # no laser here: whoever clicks has to look first


def play(lines):
    """The sheet, or None if nothing was looked at, and what was done."""
    person, pictures, names, said = Player(), [], [], []
    start = time.time()
    for line in lines:
        words = shlex.split(line, comments=True)
        if not words:
            continue
        verb, rest = words[0], words[1:]
        if verb == "wait":
            time.sleep(min(float(rest[0]), 120))
        elif verb == "see":
            pictures.append(eyes.left())
            names.append(" ".join(rest) or f"{time.time() - start:.1f} s")
        elif verb == "fps":
            said.append(eyes.fps(*rest))
        elif verb in MOVES:
            getattr(person, verb)(*rest)
        else:
            raise RuntimeError(f"no such step: {line}")
    return (sheets.sheet(pictures, names) if pictures else None), said
