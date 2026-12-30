# For agents

A pretend SteamVR headset with an MCP server. `README.md` says what it is.

- **Asked to set it up?** Follow `docs/SETUP.md`.
- **Asked to test something in VR?** Read `skills/vr-testing/SKILL.md`, and for a Somnium Space world `docs/SOMNIUM.md`.
- **Something doesn't work?** `vr check`, then `docs/TROUBLESHOOTING.md`.
- **Asked to change it?** `docs/HOW-IT-WORKS.md`.

Rules when changing the code:

- `src/shared_state.h` and the classes in `vremu/body/memory.py` describe the same memory. Change both, and raise `kLayout` and `LAYOUT`.
- Nothing may print to stdout while `server.py` runs: that is the MCP connection. Functions return their words.
- Small modules, one job each, no file that does everything: at most 200 lines a file, 140 characters a line. A folder of `vremu` only
  uses the folders before it (`docs/HOW-IT-WORKS.md`). `tests/test_layout.py` checks all of that.
- Run `python -m unittest discover tests` and `python tests/list_tools.py`. Neither needs SteamVR.
- Don't commit what is in `.gitignore`: `pictures` and `data` show what people had on their screens.
