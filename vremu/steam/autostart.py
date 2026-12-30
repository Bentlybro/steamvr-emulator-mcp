"""The programs SteamVR starts by itself (overlays, trackers). Not wanted with the emulator: put to sleep, and woken for the headset."""
import glob
import json
import os

from .. import paths

SLEEPING = paths.data("asleep.json")   # who was put to sleep here, so that only they are woken


def _folder():
    with open(os.path.join(os.environ["LOCALAPPDATA"], "openvr", "openvrpaths.vrpath"), encoding="utf-8-sig") as f:
        return os.path.join(json.load(f)["config"][0], "vrappconfig")


def _asleep():
    if not os.path.exists(SLEEPING):
        return []
    with open(SLEEPING, encoding="utf-8") as f:
        return json.load(f)


def _set(path, on):
    with open(path, encoding="utf-8-sig") as f:
        about = json.load(f)
    about["autolaunch"] = on
    with open(path, "w", encoding="utf-8") as f:
        json.dump(about, f, indent=3)


def _wanted(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f).get("autolaunch") is True


def sleep():
    """SteamVR must be closed. Says who."""
    now = [os.path.basename(p) for p in glob.glob(os.path.join(_folder(), "*.vrappconfig")) if _wanted(p)]
    everyone = sorted(set(_asleep()) | set(now))
    with open(SLEEPING, "w", encoding="utf-8") as f:   # first the list, so that nobody is forgotten
        json.dump(everyone, f)
    for name in now:
        _set(os.path.join(_folder(), name), False)
    return now


def wake():
    """SteamVR must be closed. Says who."""
    names = _asleep()
    for name in names:
        path = os.path.join(_folder(), name)
        if os.path.exists(path):
            _set(path, True)
    if names:
        os.remove(SLEEPING)
    return names
