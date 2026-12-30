# Checking how things sit in the hands

For any world with things to hold. Two tools, one job each:

- **The emulator is the player**: it puts the hands where you want them and takes the pictures.
- **Your engine's editor is the workbench** (Unity in the examples): run the world there in VR, let a small test script hand over the
  next thing, and move or scale it while it runs.

Nothing is uploaded or built while you try things out. Only the numbers you end up with go into the code. More than a hundred
guns and items of one Somnium world were checked like this.

## Before you start

1. You have the project open in its editor, set up for OpenXR with SteamVR as the runtime.
2. SteamVR closed → `vr on` → `vr steamvr` → press Play in the editor.
3. Stand somewhere **lit, with a plain background**, where nothing attacks you. A dark corner makes a black gun look missing.
4. Pick the controllers your players have: `vr controllers index` or `touch`. They sit differently in the hand.

## 1. Get the size right first

Do this before any position, or you do all positions twice.

- **Is the player as tall as the game thinks?** Compare the eye height with the game's own. Our "huge paws" were a player of the wrong height.
  Fix the height, not every gun.
- **Then the hand**: size of thing = (avatar's palm ÷ the game character's palm), kept between about .9 and 1.15. Palm = wrist to the
  middle finger's knuckle. More than 15 % looks like a toy or a cannon.
- **Arms too short?** If the paw stops before the grip, make the arm a little longer. Do not move the gun to the paw.

## 2. Find what holds the thing

Find these three in the hierarchy:

- the **hand** (avatar's wrist bone, or the controller),
- the **mount** under it that your code places every frame,
- the **model** below the mount.

**Move the model, not the mount.** Your own code puts the mount back every frame. Moving the mount can also drag the hand along,
because the paw reaches for the grip that sits on it.

While it plays, change the model's position, rotation and scale in the Inspector (metres and degrees, in the fist). Play mode forgets
them when it stops, so write the numbers down.

## 3. One thing: look, move, look

```
set HOLD_YAW=120
vr hold one pistol
```

Four pictures on one page: from the left, from the right, one-handed and two-handed. Check, in this order:

1. The grip is **inside** the fist, not in front of it or through the wrist.
2. The trigger finger is at the trigger.
3. The barrel points where the player aims: fire at a wall, the hole must be under the sight.
4. The second hand lies on the front grip, and lets go cleanly.
5. No part goes through the arm or the face, also when aiming.

Change the numbers, take the page again. Three or four rounds are normal.

## 4. All things in one go

Give your code a hook for tests ("take this thing in the hand by its name"). Then let both sides run by the same clock:

1. `vr hold all names.txt 4` prints `start <time>`, the moment thing number 0 has to be in the hand.
2. A test script in your project gets the same list and that time, and hands over thing number `(now - start) / 4`:

```csharp
// A template, not run in this exact form: put your own "take it" call in. For tests only, leave it out of the build.
using System;
using UnityEngine;

public class HandOver : MonoBehaviour
{
    public string[] names = { "pistol", "rifle", "bandage" };
    public double start;                         // the number it printed
    public double each = 4;
    int last = -1;

    void Update()
    {
        double now = (DateTime.UtcNow - new DateTime(1970, 1, 1)).TotalSeconds;
        int i = (int)Math.Floor((now - start) / each);
        if (i < 0 || i >= names.Length || i == last) return;
        last = i;
        TakeInHand(names[i]);
    }

    void TakeInHand(string thing) { /* yours */ }
}
```

Four seconds each is enough if the model loads quickly; big ones need more. Go through the pages and write down only the bad ones.

## 5. Write it down as rules, not as 100 numbers

- One **rule for all** (size from the palm, grip into the fist).
- One **rule per kind** where needed: a wide box is held by its near edge, a long tube by its bare part.
- A **table of exceptions** by name (move, turn, scale) for what is left. If it grows past a handful, a rule is missing.
- Use the same hold on desktop, in VR and for how others see the player, or you will fix everything three times.

Then test the real build once more, without the test script: what looked right in the editor can still be missing in the build.

## 6. The same on desktop

No headset needed there: play in the Unity editor, add an extra camera from each side, and hand over the things by the same hook.

- Let the extra camera draw **inside the frame** (switch it on and read its picture a frame or two later). Calling `Render()` from an
  editor script catches the arms before they are posed, and the gun floats beside the body.
- Give the draw animation time: under 2 seconds you photograph half-drawn pistols.
- Show the full avatar to that camera, not the headless first-person copy.
- Look at the **fingers** too. One pose for both hands is wrong for guns raised in one hand and lowered into two.

## What goes wrong

| You see | Usually |
|---|---|
| All pictures look the same | the thing never changed: check its name in the world, not in your list |
| Black or empty hand | too dark, or the model was still loading |
| Right in the picture, wrong in the game | the number was only changed in Play mode, never written into the code |
| Fine with Index, wrong with Touch | the controller's own angle: correct it per controller, once |
| Hand follows the gun away | you moved the mount instead of the model |

## Afterwards

Take the test script out, close SteamVR, `vr off`. Until then SteamVR may use the pretend headset instead of your real one.
