"""What can be checked without SteamVR:  python -m unittest discover tests"""
import ctypes
import math
import os
import re
import sys
import unittest
from unittest import mock

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vremu import paths   # noqa: E402
from vremu.aim import laser   # noqa: E402
from vremu.body import lens, memory, player, turns   # noqa: E402
from vremu.moves import steps   # noqa: E402
from vremu.sight import depth, eyes   # noqa: E402
from vremu.steam import steamvr   # noqa: E402


class Person(unittest.TestCase):
    def test_angles_come_back(self):
        for yaw, pitch in (0, 0), (90, 0), (-120, 35), (15, -60):
            with self.subTest(yaw=yaw, pitch=pitch):
                self.assertTrue(np.allclose(turns.angles(turns.turned(yaw, pitch)), (yaw, pitch), atol=1e-4))

    def test_layout_is_the_drivers(self):
        """memory.py and shared_state.h describe the same block of memory."""
        with open(os.path.join(paths.ROOT, "src", "shared_state.h"), encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(memory.MAGIC, int(re.search(r"kMagic = (0x\w+)", text)[1], 16))
        self.assertEqual(memory.LAYOUT, int(re.search(r"kLayout = (\d+)", text)[1]))
        self.assertIn(memory.BLOCK.replace("\\", "\\\\"), text)
        for struct in memory.Pose, memory.Hand, memory.State:
            name = "SharedState" if struct is memory.State else struct.__name__
            body = re.search(r"struct %s\n\{(.*?)\n\};" % name, text, re.S)[1]
            theirs = re.findall(r"^\s+\w+ (\w+)(?:\[\d+\])?;", body, re.M)
            self.assertEqual([field[0] for field in struct._fields_], theirs)
        self.assertEqual(ctypes.sizeof(memory.Hand), 4 + 28 + 4 + 4 + 4 + 4 + 8)

    def test_no_driver_is_said_plainly(self):
        with mock.patch.object(memory, "BLOCK", "Local\\NobodyMadeThis"), self.assertRaisesRegex(RuntimeError, "isn't running"):
            player.Player()


class Rays(unittest.TestCase):
    def setUp(self):
        patch = mock.patch.object(laser, "FILE", paths.data("test_lasers.json"))
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(lambda: os.path.exists(paths.data("test_lasers.json")) and os.remove(paths.data("test_lasers.json")))

    def test_learns_a_games_laser(self):
        """A game whose laser leaves the controller differently is hit after a few shots."""
        true, hand = np.array([.01, -.02, .05, math.radians(2), math.radians(-50)]), np.array([.2, 1.3, -.3])
        it = laser.Laser()
        for x, y in (-.5, 1.2), (.4, 1.9), (0, 1.5), (.6, 1.1), (-.3, 1.8):
            yaw, pitch = it.turned("game.exe", "index", hand, (x, y, -1.8))
            r = laser.turn(yaw, pitch)
            start, way = hand + r @ true[:3], r @ laser.turn(true[3], true[4]) @ np.array([0, 0, -1])
            it.was("game.exe", "index", hand, yaw, pitch, start + way * ((-1.8 - start[2]) / way[2]))
        yaw, pitch = it.turned("game.exe", "index", hand, (.2, 1.6, -1.8))
        self.assertLess(np.abs(laser._missed(true, hand, yaw, pitch, np.array([.2, 1.6, -1.8]))).max(), .01)


class Depth(unittest.TestCase):
    def test_a_wall_two_metres_away(self):
        """The same picture in both eyes, moved as far as two metres ask for."""
        noise = np.random.default_rng(1).integers(0, 255, (140, 200, 3), np.uint8)
        wide = np.asarray(Image.fromarray(noise).resize((2000, 1120), Image.BICUBIC))
        by = round(depth.SKEW + depth.SHIFT / 2)
        left, right = Image.fromarray(wide[:, 300:300 + depth.W]), Image.fromarray(wide[:, 300 + by:300 + by + depth.W])
        self.assertAlmostEqual(depth.at(depth.metres(left, right), lens.WIDE // 2, lens.TALL // 2), 2, delta=.2)


class Moves(unittest.TestCase):
    def test_a_list_of_moves(self):
        person = mock.Mock()
        with mock.patch.object(steps, "Player", return_value=person), \
                mock.patch.object(eyes, "left", return_value=Image.new("RGB", eyes.FULL)):
            sheet, said = steps.play(["press l lower 900  # a menu", "", "see menu", "see"])
            person.press.assert_called_once_with("l", "lower", "900")
            self.assertEqual(sheet.width, 800)
            self.assertEqual(said, [])
            with self.assertRaisesRegex(RuntimeError, "no such step"):
                steps.play(["click"])   # whoever clicks has to look first


class Switch(unittest.TestCase):
    def test_refuses_while_steamvr_runs(self):
        with mock.patch.object(steamvr, "running", return_value=True), self.assertRaisesRegex(RuntimeError, "Close SteamVR"):
            steamvr.switch(True)


if __name__ == "__main__":
    unittest.main()
