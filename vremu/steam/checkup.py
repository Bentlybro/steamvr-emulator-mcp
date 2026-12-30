"""Is everything there that the emulator needs? One line each, with what to do about it."""
import importlib.util
import os
import sys

from .. import paths
from . import sizes, steamvr

PACKAGES = {"mcp": "mcp", "numpy": "numpy", "cv2": "opencv-python", "PIL": "pillow"}
BUILT = (os.path.join(paths.BIN, "eyes.exe"), os.path.join(paths.BIN, "view.exe"), os.path.join(paths.BIN, "openvr_api.dll"),
         os.path.join(paths.DRIVER, "bin", "win64", "driver_dreamvr.dll"))


def run():
    """The lines, and whether the emulator can be used."""
    lines, good = [], True

    def say(fine, what, otherwise=""):
        nonlocal good
        good = good and fine
        lines.append(f"[{'ok' if fine else 'NO'}] {what}" + ("" if fine else f": {otherwise}"))

    say(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]}", "3.10 or newer is needed")
    absent = [name for module, name in PACKAGES.items() if not importlib.util.find_spec(module)]
    say(not absent, "Python packages", f"missing {', '.join(absent)}; run  python setup.py")
    absent = [os.path.relpath(p, paths.ROOT) for p in BUILT if not os.path.exists(p)]
    say(not absent, "driver and programs", f"missing {', '.join(absent)}; run  python setup.py")
    try:
        say(os.path.isdir(steamvr.runtime()), "SteamVR", "its folder is gone; start SteamVR once from Steam")
        lines.append(f"[--] the emulator is {'ON: SteamVR uses it instead of a real headset' if steamvr.is_on() else 'off'}")
        lines.append(f"[--] SteamVR is {'running' if steamvr.running() else 'closed'}")
        lines.append(f"[--] controllers: {sizes.controllers()}")
        twice = steamvr.copies()
        say(not twice, "only one copy of the emulator is on", "switch the other one off: " + ", ".join(twice))
    except RuntimeError as trouble:
        say(False, "SteamVR", str(trouble))
    return lines, good
