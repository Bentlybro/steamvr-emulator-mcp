"""SteamVR itself: start it, and choose between the emulator and a real headset."""
import json
import os
import subprocess

from .. import paths
from . import autostart

QUIET = {"stdin": subprocess.DEVNULL, "capture_output": True}


def registry():
    """SteamVR's own list of where it is and which extra drivers it loads."""
    path = os.path.join(os.environ["LOCALAPPDATA"], "openvr", "openvrpaths.vrpath")
    if not os.path.exists(path):
        raise RuntimeError("SteamVR isn't installed, or was never started: install it from Steam and start it once.")
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def runtime():
    return next((r for r in registry()["runtime"] if os.path.isdir(r)), registry()["runtime"][0])


def drivers():
    """The extra drivers SteamVR loads: the emulator while it is on, and other people's."""
    return registry().get("external_drivers") or []


def _mine(folder):
    return os.path.normcase(os.path.normpath(folder)) == os.path.normcase(paths.DRIVER)


def is_on():
    return any(map(_mine, drivers()))


def copies():
    """Other copies of this emulator that are switched on: two at once get in each other's way."""
    return [d for d in drivers() if not _mine(d) and os.path.exists(os.path.join(d, "bin", "win64", "driver_dreamvr.dll"))]


def running(name="vrserver.exe"):
    found = subprocess.run(["tasklist", "/fi", "imagename eq " + name], text=True, **QUIET).stdout
    return name.lower() in found.lower()


def switch(on):
    """Says what it did."""
    if running():
        raise RuntimeError("Close SteamVR first.")
    if on and not os.path.exists(os.path.join(paths.DRIVER, "bin", "win64", "driver_dreamvr.dll")):
        raise RuntimeError("The driver isn't there yet: run  python setup.py  first")
    if on and copies():
        raise RuntimeError(f"Another copy of the emulator is on, switch that one off first: {copies()[0]}")
    if on != is_on():
        tool = os.path.join(runtime(), "bin", "win64", "vrpathreg.exe")
        subprocess.run([tool, "adddriver" if on else "removedriver", paths.DRIVER], check=True, **QUIET)
    said = ["SteamVR will use " + ("the emulator" if on else "the real headset")]
    names = autostart.sleep() if on else autostart.wake()
    if names:
        said.append(f"SteamVR's own extra programs {'stay closed' if on else 'start again'}: "
                    + ", ".join(n[:-len(".vrappconfig")] for n in names))
    return "\n".join(said)


def start():
    subprocess.Popen([os.path.join(runtime(), "bin", "win64", "vrstartup.exe")], stdin=subprocess.DEVNULL)


def view():
    """A window on what the left eye sees, for whoever watches."""
    subprocess.Popen([paths.tool("view.exe")], stdin=subprocess.DEVNULL)
