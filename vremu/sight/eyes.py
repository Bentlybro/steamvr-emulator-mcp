"""What the eyes see, and how fast the game draws, through eyes.exe, which stays open between pictures."""
import atexit
import os
import subprocess
import threading

from PIL import Image

from .. import paths
from ..body.lens import FULL

RAW = paths.data(f"eyes{os.getpid()}.raw")
BGR = (87, 88, 90, 91, 93)   # DXGI formats that start with blue
_tool = None
_lock = threading.Lock()


def _close():
    if _tool:
        _tool.kill()
    if os.path.exists(RAW):
        os.remove(RAW)


atexit.register(_close)


def _answer():
    line = _tool.stdout.readline().strip()
    if not line.startswith("ok"):
        raise RuntimeError("SteamVR: " + (line[3:] or "it closed"))
    return line[3:]


def _ask(words):
    global _tool
    with _lock:
        if not _tool or _tool.poll() is not None:
            _tool = subprocess.Popen([paths.tool("eyes.exe")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                     creationflags=subprocess.CREATE_NO_WINDOW)
            _answer()
        _tool.stdin.write(words + "\n")
        _tool.stdin.flush()
        return _answer()


def both():
    """The left and the right picture."""
    w, h, kind = map(int, _ask("take " + RAW).split())
    order = "BGRX" if kind in BGR else "RGBX"
    with open(RAW, "rb") as f:
        return [Image.frombytes("RGB", (w, h), f.read(w * h * 4), "raw", order) for _ in range(2)]


def left():
    picture = both()[0]
    return picture if picture.size == FULL else picture.resize(FULL)


def who():
    """Whose laser it is: SteamVR's own menu, or the game's program."""
    return _ask("who")


def fps(seconds=5):
    return _ask(f"fps {float(seconds)}")
