"""How large the eyes are, and which controllers the hands hold. Both count from SteamVR's next start.

SteamVR draws about 1.5 times as many pixels each way as the driver asks for, on a fast card."""
import json

from .. import paths

SIZES = {"light": (1008, 1120, 72), "sharp": (1360, 1512, 72), "quest2": (1221, 1280, 72), "quest2-90": (1221, 1280, 90)}


def _read():
    with open(paths.SETTINGS, encoding="utf-8") as f:
        return json.load(f)


def _change(**new):
    all_of_it = _read()
    all_of_it["driver_dreamvr"].update(new)
    with open(paths.SETTINGS, "w", encoding="utf-8") as f:
        json.dump(all_of_it, f, indent="\t")


def controllers(name=None):
    """index or touch (Quest); without a name: which it is now."""
    if name:
        _change(index={"index": True, "touch": False}[name])
    return "index" if _read()["driver_dreamvr"].get("index") else "touch"


def choose(name):
    wide, tall, hertz = SIZES[name]
    _change(eyeWidth=wide, eyeHeight=tall, hertz=float(hertz))
    return f"{name}: about {round(wide * 1.5)} x {round(tall * 1.5)} an eye, {hertz} a second, from SteamVR's next start"
