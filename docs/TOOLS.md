# Tools and commands

Every pixel is a pixel of the **full left eye picture, 1512 x 1680**, whatever size a picture was handed over in. `vr_see` hands over
1000 pixels across, so multiply what you read off it by 1.512.

Hands are `l` and `r`. Buttons are `trigger`, `grip`, `lower` (X or A), `upper` (Y or B), `stick`, `system`.

## MCP tools

| Look | |
|---|---|
| `vr_see` | what the left eye sees, or a part of it |
| `vr_watch` | up to 16 pictures over some seconds on one sheet: loading, flicker, movement |
| `vr_depth` | metres at pixels, free ways, and a picture tinted by distance |
| `vr_save` | both eyes at full size to `pictures/` |
| `vr_fps` | pictures a second the game really draws, and graphics card time |

| Act | |
|---|---|
| `vr_aim` | point the right laser at a pixel; hands over the spot so that you can see where it is |
| `vr_click` | pull the trigger; only right after `vr_aim` |
| `vr_press`, `vr_stick` | a button, a stick |
| `vr_look`, `vr_hand`, `vr_walk`, `vr_stand` | head, hands, a step in the room, back to the start |
| `vr_go` | walk with the left stick and stop before walls |
| `vr_do` | many moves in one go, with pictures between them |

| Set up | |
|---|---|
| `vr_check` | is everything there, is it on? |
| `vr_switch` | emulator or real headset (SteamVR closed) |
| `vr_steamvr` | start SteamVR |
| `vr_state` | does the driver run, where are head and hands |
| `vr_view` | the window for whoever watches |
| `vr_controllers` | `index` (Valve Index) or `touch` (Quest), from SteamVR's next start |
| `vr_size` | `light`, `sharp`, `quest2`, `quest2-90`, from SteamVR's next start |
| `vr_forget_aim` | forget the learnt lasers |

## Moves for `vr_do` and `vr run <file>`

```
look 90 0                  yaw, pitch; right and up are positive
hand r .2 -.35 .3          right, up, ahead of the head, metres
aim r 0 50                 yaw from the head, pitch
press l lower 900          for .9 s
hold l grip                until  hold l grip 0
stick l 0 1 2000           forward for 2 s
walk 0 1                   a step in the room, 1 m ahead
stand                      back to the start
wait 2
see menu                   a picture on the sheet, with this name
fps 5
```

There is no click here on purpose: whoever clicks has to look first.

A hand hanging at the side: `hand r .25 -.75 .05` and `aim r 0 -70`; the left one with `-.25`.

## Command line

`vr` without words lists everything. It is the same as the tools, plus `vr point` (aim without looking) and `vr hold`
([HOLDING-ITEMS.md](HOLDING-ITEMS.md)).

## About the fps

SteamVR shows every frame of a game that can't keep up twice, so the headset still gets 72 pictures a second. `vr_fps` counts the
game's own frames and says how many were shown twice. At 72 Hz a frame has 13.9 ms; a game that needs 14 ms drops to 36.
Use `vr_size` close to your players' headsets before you compare numbers. The desktop, a screen recording or a game engine's editor
use the same graphics card.
