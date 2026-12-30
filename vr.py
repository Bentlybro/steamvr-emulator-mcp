"""Moves the pretend headset and controllers, and takes pictures of what the eyes see. No game knows about it.

  vr.py check                      is everything there? is the emulator on?
  vr.py on | off                   let SteamVR use the emulator, or the real headset again (SteamVR must be closed)
  vr.py steamvr                    start SteamVR
  vr.py state                      where everything is, and whether SteamVR is listening
  vr.py stand                      back to the start, hands down, nothing pressed
  vr.py look <yaw> <pitch> [s]     turn the head (degrees; right and up are positive)
  vr.py walk <x> <z> [s]           step in the room (metres; right and ahead), hands come along
  vr.py aim l|r <yaw> <pitch>      point a hand, seen from the head's yaw
  vr.py point l|r <px> <py> [m]    point the game's laser at a pixel of the left eye's picture, m metres off (.9)
  vr.py hand l|r <x> <y> <z>       put a hand there: right, up, ahead of the head
  vr.py press l|r <button> [ms]    trigger grip lower upper stick system (lower is X or A, upper is Y or B)
  vr.py stick l|r <x> <y> [ms]     push a stick, then let it go
  vr.py pic <name>                 both eyes to pictures/<name>.png
  vr.py fps [s]                    how fast the game really draws in VR
  vr.py run <file>                 a line for each move, and: wait <seconds>, see <name>; the sheet goes to pictures/run.png
  vr.py watch <s> <name>           8 pictures over that time on one sheet
  vr.py size light|sharp|quest2|quest2-90
  vr.py controllers index|touch    Valve Index or Quest; from SteamVR's next start
  vr.py view                       a window on what the left eye sees
  vr.py hold one|all ...           pictures of things in the hand: docs/HOLDING-ITEMS.md
"""
import sys

from vremu import paths
from vremu.aim import aiming
from vremu.body.player import Player
from vremu.moves import holding, steps
from vremu.sight import eyes, sheets
from vremu.steam import checkup, sizes, steamvr

MOVES = ("stand", "look", "walk", "aim", "hand", "press", "stick")


def do(words):
    verb, rest = words[0], words[1:]
    if verb == "check":
        lines, good = checkup.run()
        print("\n".join(lines))
        sys.exit(not good)
    if verb in ("on", "off"):
        print(steamvr.switch(verb == "on"))
    elif verb == "steamvr":
        steamvr.start()
    elif verb == "view":
        steamvr.view()
    elif verb == "state":
        print(Player().state())
    elif verb == "pic":
        print(sheets.save(*rest))
    elif verb == "fps":
        print(eyes.fps(*rest))
    elif verb == "watch":
        sheets.watch(float(rest[0])).save(paths.picture(rest[1]))
    elif verb == "size":
        print(sizes.choose(*rest))
    elif verb == "controllers":
        print(sizes.controllers(*rest))
    elif verb == "run":
        with open(rest[0], encoding="utf-8") as f:
            sheet, said = steps.play(f)
        if sheet:
            sheet.save(paths.picture("run"))
        print("\n".join(said) or "done")
    elif verb == "hold" and rest[:1] and rest[0] in ("one", "all"):
        holding.main(rest)
    elif verb == "point":
        aiming.point(Player(), *rest)
    elif verb in MOVES:
        getattr(Player(), verb)(*rest)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    try:
        do(sys.argv[1:] or ["help"])
    except RuntimeError as trouble:
        sys.exit(str(trouble))
