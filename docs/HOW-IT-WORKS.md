# How it works

```
Claude ── server.py (MCP) ─┐                     ┌─ driver_dreamvr.dll ── SteamVR ── game
you ───── vr.py ───────────┴─ vremu ── memory ───┘                          │
                                └───── bin/eyes.exe  <── pictures, fps ─────┘
```

- **The driver** (`src/driver`) tells SteamVR that there is a headset and two controllers. 200 times a second it hands over what is in a
  small block of shared memory (`src/shared_state.h`): poses, buttons, sticks.
- **`vremu/body`** writes that block. Moving the head is changing seven numbers.
- **`eyes.exe`** (`src/eyes`) asks SteamVR's compositor for the pictures of both eyes and for its frame counts. It stays open, so a
  picture takes a fraction of a second.
- **`view.exe`** (`src/view`) is the window for people. F shows the whole picture.

## The modules

Small files, one job each. A folder only uses the ones above it in this table; `tests/test_layout.py` fails if that changes.

| `vremu/` | | |
|---|---|---|
| `paths.py` | | where everything is |
| `body/` | the pretend person | `memory.py` the shared block, `lens.py` the eye, `turns.py` angles, `player.py` head, hands, buttons |
| `steam/` | SteamVR itself | `steamvr.py` and `autostart.py` on and off, `sizes.py` settings, `checkup.py` health check |
| `sight/` | what the eyes see | `eyes.py` pictures and fps, `sheets.py` many on one page, `depth.py` distance from both eyes |
| `aim/` | the laser onto a pixel | `aiming.py` aim, look, correct; `laser.py` learns each game's; `dot.py` and `disc.py` find its end |
| `moves/` | many moves in one go | `steps.py` lists, `going.py` walking, `holding.py` things in the hand |
| `tools/` | the MCP tools | `app.py` the server, `looking.py`, `pointing.py`, `moving.py`, `setting.py` |

`server.py` and `vr.py` only hand over to these. **A new tool** goes into the file of `tools/` it belongs to; a new kind of tool gets its
own file there and a name in `server.py`.

| `src/` | |
|---|---|
| `shared_state.h` | the shared block, the same as `body/memory.py` |
| `driver/` | headset, controllers, their pose, the screen, the link to the shared block |
| `eyes/` | `pictures` both eyes to a file, `speed` the fps, `main` the words it answers |
| `view/` | `painter` draws the eye, `shaders`, `main` the window |

## Good to know when changing it

- SteamVR swaps the up and down of the eye that a driver gives. Games draw 1.19 up and 1.03 down, the driver says it the other way round.
  With them mixed up every click lands too high or too low.
- SteamVR draws about 1.5 times the size the driver asks for on a fast card. The tools bring every picture to 1512 x 1680.
- `EXACT` in `vremu/aim/laser.py` holds the lasers of single games, so the first click hits. Send yours: the game's program, the controller, and where its
  ray starts and points in the controller's own space.
- The driver pretends to be a Valve Index or Quest controller by using the profiles SteamVR already has (`src/driver/looks.h`).
- `driver/resources/settings/default.vrsettings` holds size, beat, eye distance, controllers, and whether the window opens by itself.
  `vr size` and `vr controllers` write to it.

## A new version

Change `VERSION`, commit, then push a tag of the same name (`v1.0.1`). GitHub builds `binaries.zip` and makes the release that
`setup.py` downloads.
