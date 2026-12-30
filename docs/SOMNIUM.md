# Testing a Somnium Space world

Pixels here are only where things were at the time of writing. **Take a picture first, always**: pages open a little higher or lower
depending on where the head was.

## Getting in

1. `vr on` (SteamVR closed), `vr steamvr`.
2. The person starts Somnium in VR and signs in themselves. Agents never type passwords.
3. SteamVR's own menu may be open in front of the game: `press l system 150` closes it.
4. `press r upper 150` opens Somnium's tablet.
5. Aim at **Dreamport** on the tablet, look, click. Then the world's card. The first click on a card may only show its preview: look, and
   click again.
6. **Enter Dreamport**, and confirm the question about scripts if it is your own world or one the user trusts.
7. `vr_watch` for 20 to 30 seconds to see it load.

## Rules

- On the page of a world the user owns there are buttons such as **Delete Port** and **Make public**. Never touch them.
- Never buy, sell, send or publish anything. Test with things that don't matter.
- Other people may be there. Don't write or talk to them unless the user asked for it.
- After uploading a new version, Somnium has to be restarted to load it.

## Buttons (Valve Index)

| | |
|---|---|
| walk | left stick, `stick l 0 1 2000` |
| turn | `look` (the head), or right stick sideways |
| Somnium's tablet | `press r upper` |
| click on a page | right trigger: `vr_aim`, look, `vr_click` |
| hold things | depends on the world: grip or trigger |

Worlds add their own buttons. Ask the user, or look in the world's code.

With Index controllers `vr_aim` hits at once. With Touch controllers it
learns from a few shots.

For a page of a world, tell `vr_aim` its distance if you know it (`metres`). For the tablet leave it out: both eyes measure it.

## A test round that finds a lot

1. **Arrival:** `vr_watch` 25 s. Is anything missing, black, pink, flickering? Does the player stand on the floor?
2. **Around:** look to four sides, up and down.
3. **Walk:** `vr_go`, then with `turn`. Walls, stairs, edges.
4. **Pages and buttons:** open each one. Can it be read? Does the laser reach every button? Does it close again?
5. **Hands:** hold them up in front of the eyes. Hold things ([HOLDING-ITEMS.md](HOLDING-ITEMS.md)).
6. **Both eyes:** `vr_save`. The same light and effects in both? Effects that are only in one eye are a common VR bug.
7. **Speed:** `vr_fps` in several places and directions, with the hands down.
8. **Log:** `%USERPROFILE%\AppData\LocalLow\Somnium Space Ltd\Somnium Space VR\Player.log`. Read only the end of it, it can be huge.

Write down where you stood and which way you looked for everything you find.
