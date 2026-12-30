# The docs

New here? Read [SETUP](SETUP.md), try its last step, then keep [TOOLS](TOOLS.md) open while you test.

| I want to ... | Read | What is in it |
|---|---|---|
| set it up, update it or remove it | [SETUP.md](SETUP.md) | what you need, the install, a first try, taking it off again |
| know what I can tell it to do | [TOOLS.md](TOOLS.md) | every MCP tool, the moves for `vr_do`, the command line, what the fps number means |
| test a Somnium Space world | [SOMNIUM.md](SOMNIUM.md) | what to tell Claude, getting into a dreamport, the rules, the buttons, a test round that finds a lot |
| check how guns and items sit in the hands | [HOLDING-ITEMS.md](HOLDING-ITEMS.md) | the emulator and Unity side by side: size, hold points, going through all items in one go |
| fix something that doesn't work | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | what you see, and what to do about it |
| change it or build it myself | [HOW-IT-WORKS.md](HOW-IT-WORKS.md) | the parts, the modules, good to know, making a new version |

## The short version

1. Close SteamVR, `vr on`, `vr steamvr`, start your game in VR.
2. Look, move, look again: `vr pic first`, or let your agent do it with `vr_see` and `vr_do`.
3. Close SteamVR, `vr off`. Until then SteamVR uses the pretend headset and not your real one.

## For agents

[CLAUDE.md](../CLAUDE.md) and [AGENTS.md](../AGENTS.md) say where to start. How to test in VR step by step is in the skill
[vr-testing](../skills/vr-testing/SKILL.md), which `setup.py` also adds to Claude Code.
