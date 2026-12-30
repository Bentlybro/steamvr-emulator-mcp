"""Sets everything up. It never switches the emulator on, and SteamVR's settings stay as they are.

  python setup.py              packages (into .venv), the ready made programs, the MCP server and the skill for Claude Code
  python setup.py --build      build the programs from src instead (Visual Studio 2022 with C++)
  python setup.py --no-claude  leave Claude Code alone
"""
import io
import os
import shutil
import subprocess
import sys
import urllib.request
import venv
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
PYTHON = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
REPOSITORY = "https://github.com/Bentlybro/steamvr-emulator-mcp"
WANTED = {"bin/eyes.exe", "bin/view.exe", "bin/openvr_api.dll", "driver/bin/win64/driver_dreamvr.dll"}
NAME = "vr-emulator"


def step(words):
    print(f"\n== {words}", flush=True)


def run(*words):
    subprocess.run(words, check=True, cwd=ROOT)


def version():
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def closed():
    """SteamVR holds on to the driver's file while it runs."""
    found = subprocess.run(["tasklist", "/fi", "imagename eq vrserver.exe"], capture_output=True, text=True).stdout
    if "vrserver.exe" in found.lower():
        raise SystemExit("Close SteamVR first.")


def packages():
    step("Python packages, into .venv")
    if not os.path.exists(PYTHON):
        venv.create(os.path.join(ROOT, ".venv"), with_pip=True)
    run(PYTHON, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-r", "requirements.txt")


def download():
    address = f"{REPOSITORY}/releases/download/v{version()}/binaries.zip"
    step(f"The driver and programs, from {address}")
    with urllib.request.urlopen(address, timeout=60) as answer:
        packed = zipfile.ZipFile(io.BytesIO(answer.read()))
    if set(packed.namelist()) != WANTED:
        raise SystemExit(f"That archive holds something else than expected: {packed.namelist()}")
    packed.extractall(ROOT)


def build():
    step("Building the driver and programs")
    run("cmd", "/c", os.path.join(ROOT, "build.bat"))


def claude():
    step("Claude Code: the skill and the MCP server, for all projects")
    skill = os.path.join(os.path.expanduser("~"), ".claude", "skills", "vr-testing")
    os.makedirs(skill, exist_ok=True)
    shutil.copy(os.path.join(ROOT, "skills", "vr-testing", "SKILL.md"), skill)
    print("skill:", skill)
    add = ["mcp", "add", "--scope", "user", NAME, "--", PYTHON, os.path.join(ROOT, "server.py")]
    tool = shutil.which("claude")
    if not tool:
        words = " ".join(f'"{w}"' if " " in w else w for w in add)
        print("Claude Code's command wasn't found. Add the server yourself:\n  claude " + words)
        return
    there = subprocess.run([tool, "mcp", "get", NAME], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if there.returncode == 0:
        print(f"There is a server called {NAME} already; it was left as it is:\n{there.stdout.strip()}")
        return
    run(tool, *add)
    print("Restart Claude Code to see its vr_* tools.")


def main(words):
    if set(words) - {"--build", "--no-claude"}:
        raise SystemExit(__doc__)
    if sys.platform != "win32" or sys.version_info < (3, 10):
        raise SystemExit("This needs Windows and Python 3.10 or newer.")
    closed()
    packages()
    build() if "--build" in words else download()
    if "--no-claude" not in words:
        claude()
    step("Check")
    raise SystemExit(subprocess.run([PYTHON, os.path.join(ROOT, "vr.py"), "check"], cwd=ROOT).returncode)


if __name__ == "__main__":
    main(sys.argv[1:])
