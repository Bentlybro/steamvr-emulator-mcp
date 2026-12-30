# When something doesn't work

Start with `vr check` (or the tool `vr_check`).

| You see | Do |
|---|---|
| `The emulator isn't running` | close SteamVR, `vr on`, `vr steamvr`, wait 20 seconds |
| It is on, but SteamVR says *headset not detected* | SteamVR may have blocked the driver after a crash: SteamVR > Settings > Startup/Shutdown > Manage Add-Ons, allow `dreamvr`, restart SteamVR |
| `Close SteamVR first` | close it; it needs some seconds until `vrserver.exe` is gone |
| `Another copy of the emulator is on` | run `vr off` in the other folder |
| My real headset isn't found any more | the emulator is still on: close SteamVR, `vr off` |
| Pictures are black | SteamVR's menu or a loading game: wait and look again. The right eye may need a few seconds after the start |
| `SteamVR: ...` instead of a picture | SteamVR closed or is restarting: `vr state` |
| The laser is beside the button | `vr_aim` again: it learns. Still wrong: `vr_forget_aim`, and give it `metres` |
| `vr_click` refuses | something moved since the last `vr_aim`: aim again, look, click |
| Clicks do nothing | does the page belong to SteamVR's menu, which is in front of the game? `press l system 150` |
| `Access is denied` while building | SteamVR holds on to the driver: close it |
| Claude has no `vr_*` tools | restart Claude Code; `claude mcp get vr-emulator` shows whether it starts |
| The folder was moved | run `vr off` before moving. Moved already: remove the old path with SteamVR's `bin\win64\vrpathreg.exe removedriver <old folder>\driver`, then `python setup.py` |
| fps is half of what you expect | see *About the fps* in [TOOLS.md](TOOLS.md) |
| Overlays or trackers don't start any more | they sleep while it is on: `vr off` |

SteamVR's own log is `<Steam>\logs\vrserver.txt`; the driver writes there as `dreamvr`.
