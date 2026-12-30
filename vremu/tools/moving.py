"""Tools that move the person and press buttons."""
from ..moves import going, steps
from .app import jpeg, mcp, moved


@mcp.tool()
def vr_do(moves: list[str]) -> list:
    """Many moves in one go, one line each: `press l lower 900` (X or A for .9 s), `hold l grip` and `hold l grip 0`,
    `stick l 0 1 2000`, `look 90 0`, `hand r .2 -.2 .4` (right, up, ahead of the head), `aim r 0 50` (yaw, pitch), `walk 0 1`, `stand`,
    `wait 2`, `see <name>` (adds a picture to the sheet), `fps 5`."""
    moved()
    sheet, said = steps.play(moves)
    return ([jpeg(sheet)] if sheet else []) + ["\n".join(said) or "done"]


@mcp.tool()
def vr_press(hand: str, button: str, milliseconds: int = 150) -> str:
    """Press a button: hand l or r; trigger, grip, lower (X or A), upper (Y or B), stick, system. Not for pages: use vr_click there."""
    moved().press(hand, button, min(milliseconds, 10000))
    return "pressed"


@mcp.tool()
def vr_stick(hand: str, x: float, y: float, milliseconds: int = 300) -> str:
    """Push a stick (-1 to 1; right and forward are positive), then let it go."""
    moved().stick(hand, x, y, min(milliseconds, 20000))
    return "done"


@mcp.tool()
def vr_look(yaw: float, pitch: float = 0, seconds: float = .5) -> str:
    """Turn the head to these degrees in the room; right and up are positive."""
    moved().look(yaw, pitch, seconds)
    return "done"


@mcp.tool()
def vr_hand(hand: str, right: float, up: float, ahead: float, yaw: float = 0, pitch: float = 0) -> str:
    """Put a hand there, metres from the head, and turn it. Lasers leave a controller pointing down: a pitch of about 45 to 65 makes
    them level, whichever game it is. At rest: right .25 (left -.25), up -.75, ahead .05, pitch -70."""
    p = moved()
    p.hand(hand, right, up, ahead)
    p.aim(hand, yaw, pitch)
    return "done"


@mcp.tool()
def vr_walk(right: float, ahead: float, seconds: float = 1) -> str:
    """Step in the room with the body, metres. To cross a map use vr_stick."""
    moved().walk(right, ahead, seconds)
    return "done"


@mcp.tool()
def vr_go(seconds: float = 5, turn: float = 0, push: float = 1) -> list:
    """Walk ahead with the left stick, after turning |turn| degrees to the right, and stop before anything in the way. Returns why it
    stopped, how much way is free on each side, and pictures from the way. The hands go down first."""
    p = moved()
    if turn:
        p.look(p.yaw() + turn, 0)
    why, free, sheet = going.go(p, min(seconds, 40), max(.2, min(push, 1)))
    return [f"{why}; free: {going.said(free)}", jpeg(sheet)]


@mcp.tool()
def vr_stand() -> str:
    """Back to the start: standing, hands down, nothing pressed."""
    moved().stand()
    return "done"
