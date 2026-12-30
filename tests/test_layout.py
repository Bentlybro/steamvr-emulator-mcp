"""Keeps the code in small modules: no file does everything, and folders only use those before them."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vremu import paths   # noqa: E402

ORDER = ["paths", "body", "steam", "sight", "aim", "moves", "tools"]   # each may use itself and what stands before it
LINES, LONG = 200, 140


def sources():
    for folder in "vremu", "src", "tests", ".":
        for at, _, names in os.walk(os.path.join(paths.ROOT, folder)):
            for name in names:
                if name.endswith((".py", ".cpp", ".h")):
                    yield os.path.join(at, name)
            if folder == ".":
                break


class Layout(unittest.TestCase):
    def test_files_stay_small(self):
        for path in sources():
            with open(path, encoding="utf-8") as f:
                lines = f.read().split("\n")
            with self.subTest(file=os.path.relpath(path, paths.ROOT)):
                self.assertLessEqual(len(lines), LINES)
                self.assertLessEqual(max(map(len, lines)), LONG)

    def test_folders_only_use_those_before_them(self):
        for folder in ORDER[1:]:
            base = os.path.join(paths.ROOT, "vremu", folder)
            for name in (n for n in os.listdir(base) if n.endswith(".py")):
                with open(os.path.join(base, name), encoding="utf-8") as f:
                    text = f.read()
                used = re.findall(r"^\s*from \.\.(\w+)", text, re.M)
                for names in re.findall(r"^\s*from \.\. import (.+)", text, re.M):
                    used += [n.strip() for n in names.split(",")]
                for other in used:
                    with self.subTest(file=f"{folder}/{name}", uses=other):
                        self.assertLess(ORDER.index(other), ORDER.index(folder))


if __name__ == "__main__":
    unittest.main()
