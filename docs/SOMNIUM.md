# Testing a Somnium Space world

Pixels here are only where things were at the time of writing. **Take a picture first, always**: pages open a little higher or lower
depending on where the head was.

## What to tell Claude

Put in the name of the dreamport and what to test:

> Test my dreamport **NAME** in VR with the emulator. If the emulator is off, switch it on, start SteamVR, and tell me when to start
> Somnium. When I say I'm in: close the Steam menu, open the Somnium menu, go to Dreamport, then My Ports, pick **NAME** and enter it.
> Then test **WHAT**. Show me pictures of anything wrong, and tell me the fps.

## Getting in

1. `vr on` (SteamVR closed), `vr steamvr`.
2. The person starts Somnium in VR and signs in themselves. Agents never type passwords.
3. **Close the Steam menu.** It opens in front of the game, with *Resume Game* on it: `press l system 150`. Only if you see it, the same
   button also opens it.
4. **Open the Somnium menu:** `press r upper 150`. A tablet with icons comes up.
5. **Dreamport** is the first icon at the top left: aim, look, click.
6. **My Ports**, the tab at the top, next to *All Ports* and *Favorites*, has the user's own dreamports.
7. **Click the card of the one the user named.** The first click may only show its preview: look, and click again. Not there, or two that
   look alike? Ask, don't guess.
8. **Enter Dreamport**, the green button at the bottom right. Somnium may ask about custom scripts: say yes for the user's own dreamport
   or one they trust.
9. `vr_watch` for 20 to 30 seconds to see it load. Then test what the user asked for, or do the round below.

To go in again after a new upload: the user restarts Somnium, then start at step 3.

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
