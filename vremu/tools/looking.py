"""Tools that look: pictures, distances, speed."""
import time

from mcp.server.fastmcp import Image

from ..body.player import Player
from ..moves import going
from ..sight import depth, eyes, sheets
from .app import jpeg, mcp


@mcp.tool()
def vr_see(left: int = 0, top: int = 0, right: int = 1512, bottom: int = 1680, wait: float = 0) -> Image:
    """What the left eye sees, or a part of it, after |wait| seconds."""
    time.sleep(min(wait, 60))
    return jpeg(eyes.left().crop((left, top, right, bottom)), 1000)


@mcp.tool()
def vr_watch(seconds: float = 8, pictures: int = 8) -> Image:
    """Pictures spread over the next seconds on one sheet, each with its time: for loading, flicker, movement."""
    return jpeg(sheets.watch(min(seconds, 90), max(2, min(pictures, 16))))


@mcp.tool()
def vr_depth(points: list[list[int]] | None = None) -> list:
    """How far away things are, from both eyes: the metres at each [x, y] (full picture pixels), how much way is free, and the view
    tinted from red (near) to blue (far). Untinted: not known. In a game with its own scale the metres are the player's."""
    a, b = eyes.both()
    field = depth.metres(a, b)
    rows = [f"{x}, {y}: " + (f"{m:.2f} m" if (m := depth.at(field, x, y)) else "not known") for x, y in points or []]
    return ["\n".join(rows + ["free: " + going.said(depth.free(field, Player().s.head))]), jpeg(depth.picture(a, field), 800)]


@mcp.tool()
def vr_state() -> str:
    """Whether the driver runs, and where head and hands are."""
    return Player().state()


@mcp.tool()
def vr_fps(seconds: float = 5) -> str:
    """How many new pictures a second the game really draws, and the graphics card's time for one. A game that is too slow for the
    headset is shown twice as often as it draws; that is told apart here."""
    return eyes.fps(min(seconds, 30))


@mcp.tool()
def vr_save(name: str) -> str:
    """Save both eyes at full size to pictures/<name>.png."""
    return sheets.save("".join(c for c in name if c.isalnum() or c in "-_"))
