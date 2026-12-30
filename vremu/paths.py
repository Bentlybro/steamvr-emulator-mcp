"""Where everything is."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "bin")                # eyes.exe, view.exe
DRIVER = os.path.join(ROOT, "driver")          # what SteamVR loads
SETTINGS = os.path.join(DRIVER, "resources", "settings", "default.vrsettings")


def _folder(name):
    path = os.path.join(ROOT, name)
    os.makedirs(path, exist_ok=True)
    return path


def data(name):
    """A file the tools keep for themselves."""
    return os.path.join(_folder("data"), name)


def picture(name):
    return os.path.join(_folder("pictures"), name + ".png")


def tool(name):
    """One of the built programs."""
    path = os.path.join(BIN, name)
    if not os.path.exists(path):
        raise RuntimeError(f"bin/{name} is missing: run  python setup.py  first")
    return path
