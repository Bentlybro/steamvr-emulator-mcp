"""Pictures kept: both eyes to a file, many on one sheet."""
import time

from PIL import Image, ImageDraw

from .. import paths
from ..body.lens import FULL
from . import eyes


def save(name):
    a, b = eyes.both()
    whole = Image.new("RGB", (a.width + b.width, a.height))
    whole.paste(a, (0, 0))
    whole.paste(b, (a.width, 0))
    path = paths.picture(name)
    whole.save(path)
    return path


def sheet(pictures, names, across=4, wide=400):
    """Many pictures on one, each with its name."""
    tall = round(wide * FULL[1] / FULL[0])
    rows = -(-len(pictures) // across)
    whole = Image.new("RGB", (wide * min(across, len(pictures)), tall * rows))
    pen = ImageDraw.Draw(whole)
    for i, (p, name) in enumerate(zip(pictures, names)):
        x, y = i % across * wide, i // across * tall
        whole.paste(p.resize((wide, tall)), (x, y))
        pen.rectangle((x, y, x + 7 * len(name) + 8, y + 16), fill=(0, 0, 0))
        pen.text((x + 4, y + 3), name, fill=(255, 255, 255))
    return whole


def watch(seconds, count=8):
    """|count| pictures spread over the time, on one sheet."""
    start, taken, names = time.time(), [], []
    for i in range(count):
        time.sleep(max(0, start + seconds * i / max(1, count - 1) - time.time()))
        taken.append(eyes.left())
        names.append(f"{time.time() - start:.1f} s")
    return sheet(taken, names)
