# SteamVR emulator + MCP

A VR headset and two controllers that aren't there. SteamVR and the games on it think they are real, so you, or your AI agent, can
test VR without putting a headset on.

It was made for testing [Somnium Space](https://somniumspace.com) worlds with Claude. The driver itself knows nothing about
Somnium: any game that runs on SteamVR gets the same headset.

**What an agent can do with it**

- look through the left eye, take a series of pictures over time, or save both eyes
- turn the head, move the hands, press every button, push the sticks
- point a game's laser at something, *see* that it is on it, then click
- measure how far away things are (from both eyes) and walk without running into walls
- read the game's real frame rate and graphics card time

**What it can't tell you:** how comfortable something feels, or how a real headset performs over its cable or Wi-Fi.

## Let Claude set it up

Open Claude Code and paste this:

> Set up https://github.com/Bentlybro/steamvr-emulator-mcp for me. Clone it to a permanent folder (not a temp folder), read its
> CLAUDE.md, and follow docs/SETUP.md.

Restart Claude Code afterwards.

## Let Claude test your dreamport

Close SteamVR, put in the name of your dreamport and what you want tested, and paste this:

> Test my dreamport **NAME** in VR with the emulator. If the emulator is off, switch it on, start SteamVR, and tell me when to start
> Somnium. When I say I'm in: close the Steam menu, open the Somnium menu, go to Dreamport, then My Ports, pick **NAME** and enter it.
> Then test **WHAT**. Show me pictures of anything wrong, and tell me the fps.

For **WHAT** you can say "the new door by the spawn", "every button in the menu", or just "walk around and look for anything broken".
You start Somnium and sign in yourself. Claude does the rest.

## Set it up yourself

You need Windows 10 or 11, a graphics card that can run your game, [SteamVR](https://store.steampowered.com/app/250820/SteamVR/)
(started once) and [Python](https://www.python.org/downloads/) 3.10 or newer. Claude Code is optional.

```bat
git clone https://github.com/Bentlybro/steamvr-emulator-mcp
cd steamvr-emulator-mcp
python setup.py
```

That puts the Python packages into `.venv`, downloads the driver and programs of this version (built from `src`), and adds
the MCP server and a skill to Claude Code. It doesn't switch the emulator on.

| | |
|---|---|
| `python setup.py --build` | build the programs yourself (Visual Studio 2022 with C++) |
| `python setup.py --no-claude` | don't touch Claude Code |
| `vr check` | is everything there? |

Another MCP client: run `.venv\Scripts\python.exe server.py` over stdio, with full paths.

## Use it

In the folder of this repository (in PowerShell write `.\vr` instead of `vr`):

1. Close SteamVR, then `vr on`.
2. `vr steamvr` starts SteamVR. A window opens that shows what the left eye sees.
3. Start your game in VR.
4. Try it: `vr look 90 0` turns the head, `vr pic hello` saves both eyes to `pictures/hello.png`.

When you are done, **close SteamVR and switch it off**, or SteamVR keeps using the pretend headset instead of your real one:

```bat
vr off
```

## Good to know

- While it is on, programs that start together with SteamVR (overlays, trackers) stay closed. `vr off` lets the same ones start again.
- It changes two things outside its folder, and only on `vr on`: SteamVR's list of drivers, and those programs' autostart. `vr off`
  undoes both.
- An agent with this can click anything you could click in VR, in your account. Tell it what it must not touch.
- Games with anti-cheat: don't.

## More

| | |
|---|---|
| [docs](docs/README.md) | an overview of all of them |
| [docs/SETUP.md](docs/SETUP.md) | setting it up step by step, for people and agents |
| [docs/TOOLS.md](docs/TOOLS.md) | every MCP tool and command |
| [docs/SOMNIUM.md](docs/SOMNIUM.md) | testing a Somnium Space world |
| [docs/HOLDING-ITEMS.md](docs/HOLDING-ITEMS.md) | checking how guns and items sit in the hands |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | when something doesn't work |
| [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md) | the parts, and how to change them |

## Licence

[MIT](LICENSE). `sdk` holds files from Valve's [OpenVR SDK](https://github.com/ValveSoftware/openvr) under
[its own licence](sdk/LICENSE). Not made or endorsed by Valve or Somnium Space.
