"""Packs what setup.py downloads: build/binaries.zip."""
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from setup import WANTED   # noqa: E402

with zipfile.ZipFile(os.path.join(ROOT, "build", "binaries.zip"), "w", zipfile.ZIP_DEFLATED) as packed:
    for name in sorted(WANTED):
        packed.write(os.path.join(ROOT, name), name)
        print(name, os.path.getsize(os.path.join(ROOT, name)))
