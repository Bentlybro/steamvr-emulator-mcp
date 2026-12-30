"""The block of memory shared with the driver: where the head and hands are, and what is pressed."""
import ctypes
import mmap

MAGIC, LAYOUT, BLOCK = 0x56524D55, 1, "Local\\DreamVrEmulator"


# the same layout as src/shared_state.h
class Pose(ctypes.Structure):
    _pack_ = 4
    _fields_ = [("position", ctypes.c_float * 3), ("rotation", ctypes.c_float * 4)]


class Hand(ctypes.Structure):
    _pack_ = 4
    _fields_ = [("tracked", ctypes.c_uint32), ("pose", Pose), ("pressed", ctypes.c_uint32), ("touched", ctypes.c_uint32),
                ("trigger", ctypes.c_float), ("grip", ctypes.c_float), ("stick", ctypes.c_float * 2)]


class State(ctypes.Structure):
    _pack_ = 4
    _fields_ = [("magic", ctypes.c_uint32), ("layout", ctypes.c_uint32), ("worn", ctypes.c_uint32), ("head", Pose),
                ("hands", Hand * 2), ("running", ctypes.c_uint32), ("presented", ctypes.c_uint32),
                ("buzzes", ctypes.c_uint32 * 2)]


def attach():
    """The block, and what keeps it open."""
    block = mmap.mmap(-1, ctypes.sizeof(State), tagname=BLOCK)
    state = State.from_buffer(block)
    if state.magic != MAGIC or state.layout != LAYOUT:
        raise RuntimeError("The emulator isn't running: vr.py on (SteamVR closed), then vr.py steamvr")
    return state, block
