"""Tools for pages: aim, look, click."""
import time

from mcp.server.fastmcp import Image

from ..aim import aiming
from ..aim.laser import Laser
from ..body.lens import FULL
from ..sight import eyes
from .app import Session, jpeg, mcp, moved


laser = Laser()

@mcp.tool()
def vr_aim(x: int, y: int, metres: float = 0) -> list:
    """Point the right hand's laser at a pixel of the left eye picture. Both eyes measure how far that is, unless |metres| says it; the
    aim corrects itself and learns every game's laser. Returns what was measured and the 400 x 280 pixels around it: see for yourself
    that the laser is on it."""
    told = aiming.aim(moved(), laser, x, y, metres)
    x0, y0 = max(0, min(FULL[0] - 400, x - 200)), max(0, min(FULL[1] - 280, y - 140))
    picture = jpeg(eyes.left().crop((x0, y0, x0 + 400, y0 + 280)), 1000)
    Session.aimed = True
    return [told, picture]


@mcp.tool()
def vr_click(wait: float = 2) -> Image:
    """Pull the right trigger on what the last vr_aim showed. Only right after vr_aim. Returns the view |wait| seconds later."""
    if not Session.aimed:
        raise RuntimeError("Aim first, and look where the laser is.")
    moved().press("r", "trigger", 150)
    time.sleep(min(wait, 60))
    return jpeg(eyes.left(), 1000)


@mcp.tool()
def vr_forget_aim() -> str:
    """Forget what was learnt about the lasers of all games."""
    laser.forget()
    return "forgotten"
