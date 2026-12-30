# Setting it up

Written so that an agent can follow it; it works for people too. It takes a few minutes, most of it downloading.

## 1. Look before you change anything

| Needed | How to check |
|---|---|
| Windows 10 or 11 | |
| Python 3.10 or newer | `python --version` |
| SteamVR, started at least once | `%LOCALAPPDATA%\openvr\openvrpaths.vrpath` exists |
| SteamVR closed | no `vrserver.exe` in the task list |
| The folder is permanent | not in a temp folder: SteamVR and Claude Code both remember where it is |

**Agents:** if Python or SteamVR is missing, tell the user and let them install it. If SteamVR is open, ask them to close it; don't stop
it yourself, a game may be running.

## 2. Install

```bat
python setup.py
```

It says what it does and ends with a check. Every line must say `[ok]` or `[--]` (only information).

- To build from source instead: `python setup.py --build`. It needs Visual Studio 2022 or its Build Tools with *Desktop development
  with C++*.
- If Claude Code already has a server called `vr-emulator`, setup leaves it alone and shows it. Is it an old copy? Ask the user, then
  `claude mcp remove --scope user vr-emulator` and run setup again.

## 3. Restart Claude Code

New MCP servers only show up in a new session. Then ask Claude to run `vr_check`.

## 4. Try it

**Agents:** ask the user before this step. From here on SteamVR uses the pretend headset instead of a real one.

1. `vr on`
2. `vr steamvr`, and wait about 20 seconds
3. `vr state` should say `driver running, screen 72 pictures a second`
4. `vr pic first` saves what both eyes see to `pictures/first.png`
5. Close SteamVR, then `vr off`

Tell the user that step 5 matters, and how to do it themselves.

## Updating

Close SteamVR, `git pull`, `python setup.py`.

## Removing it

Close SteamVR, `vr off`, `claude mcp remove --scope user vr-emulator`, delete `%USERPROFILE%\.claude\skills\vr-testing` and this folder.
