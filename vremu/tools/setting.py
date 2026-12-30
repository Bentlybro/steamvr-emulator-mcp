"""Tools for SteamVR and the emulator's settings."""
from ..steam import checkup, sizes, steamvr
from .app import mcp


@mcp.tool()
def vr_check() -> str:
    """Is everything installed, is the emulator on, does SteamVR run? Start here when something doesn't work. Works without SteamVR."""
    return "\n".join(checkup.run()[0])


@mcp.tool()
def vr_controllers(kind: str = "") -> str:
    """Which controllers the hands hold: index (Valve Index) or touch (Quest). Counts from SteamVR's next start; empty: tell only."""
    return sizes.controllers(kind)


@mcp.tool()
def vr_size(name: str) -> str:
    """How large the eyes are: light (fps tests), sharp (nice to watch), quest2 or quest2-90. Counts from SteamVR's next start."""
    return sizes.choose(name)


@mcp.tool()
def vr_switch(on: bool) -> str:
    """Let SteamVR use the emulator, or the user's real headset again. SteamVR must be closed. Switch it off when the tests are done."""
    return steamvr.switch(on)


@mcp.tool()
def vr_view() -> str:
    """Open the window in which the user can watch the left eye, sharp and smooth."""
    steamvr.view()
    return "open"


@mcp.tool()
def vr_steamvr() -> str:
    """Start SteamVR with the emulator, which must be switched on (vr_switch)."""
    if not steamvr.is_on():
        raise RuntimeError("The emulator is off: vr_switch first, or SteamVR would start with the real headset.")
    steamvr.start()
    return "starting"
