"""Pictures of things in the hand, for checking how they are held (see docs/HOLDING-ITEMS.md).

  vr.py hold one <name>                          the thing in the hand now: left side, right side, one hand, two hands
  vr.py hold all <names.txt> <seconds> [start]   many things, eight a page, two views each; <names.txt>: a,b,c
                                                 The world has to change to the next thing every <seconds>, from <start>
                                                 (unix time; left out: 10 s from now, and it is printed).
Pictures go to pictures/hold_*.png. Look with your own eyes: nothing here says whether a hold is right.
"""
import os
import time

from PIL import Image, ImageDraw

from .. import paths
from ..body.player import Player
from ..sight import eyes

DOWN = -22                # how far the player looks down at the hands, degrees
LIFT = 42                 # how far the hand is tipped up, so that a gun lies level
AWAY = (-.45, -.7, .1)    # the other hand, out of the picture: right, up, ahead of the eyes, m


def hand(p, which, at, turn):
    p.hand(which, *at)
    p.aim(which, *turn)


def look(p):
    if YAW is not None:
        p.look(YAW, DOWN, .1)


def shot(box, size, words):
    im = eyes.left().crop(box).resize(size)
    ImageDraw.Draw(im).text((8, 6), words, fill=(255, 255, 0), font_size=22)
    return im


def one(name):
    p = Player()
    grip = p.s.hands[0]
    views = (('left side', (.1, -.24, .34), (-88, LIFT), None),
             ('right side', (0, -.24, .34), (88, LIFT), None),
             ('one hand', (.12, -.24, .36), (-8, LIFT), None),
             ('two hands', (.12, -.24, .24), (-8, LIFT), (.05, -.2, .57)))
    page = Image.new('RGB', (1600, 1200))
    look(p)
    for i, (words, at, turn, other) in enumerate(views):
        grip.grip = 0
        hand(p, 'r', at, turn)
        hand(p, 'l', other or AWAY, (0, LIFT) if other else (0, 0))
        time.sleep(.25)
        grip.grip = 1 if other else 0      # the left hand's grip: hold with both
        time.sleep(.6)
        page.paste(shot((156, 560, 1356, 1460), (800, 600), name + ': ' + words), (i % 2 * 800, i // 2 * 600))
    grip.grip = 0
    save(page, 'hold_' + name)


def many(names, each, start):
    p = Player()
    p.s.hands[0].grip = 0
    look(p)
    hand(p, 'l', AWAY, (0, 0))
    page = None
    for i, name in enumerate(names):
        time.sleep(max(0, start + i * each + each - 1.6 - time.time()))   # as late as possible: it has to load and be drawn
        if i % 8 == 0:
            page = Image.new('RGB', (1600, 1500))
        for j, turn in enumerate(((-80, LIFT), (0, LIFT))):
            hand(p, 'r', (.06, -.2, .34), turn)
            time.sleep(.6)
            page.paste(shot((506, 740, 1306, 1490), (400, 375), name), ((i % 2 * 2 + j) * 400, i % 8 // 2 * 375))
        if i % 8 == 7 or i == len(names) - 1:
            save(page, 'hold_all_%d' % (i // 8))


def save(page, name):
    path = paths.picture(name)
    page.save(path)
    print(path)


YAW = float(os.environ['HOLD_YAW']) if os.environ.get('HOLD_YAW') else None   # which way to look; choose a lit, plain background


def main(words):
    if len(words) < 2 or words[0] not in ('one', 'all'):
        raise SystemExit(__doc__)
    if words[0] == 'one':
        return one(words[1])
    with open(words[1], encoding='utf-8') as f:
        things = [x.strip() for x in f.read().replace('\n', ',').split(',') if x.strip()]
    begin = float(words[3]) if len(words) > 3 else time.time() + 10
    print('start', begin, flush=True)
    many(things, float(words[2]), begin)
