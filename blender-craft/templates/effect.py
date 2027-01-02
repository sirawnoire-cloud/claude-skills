# A great skill in three acts, as an example: light gathers on the floor and above it, a pillar falls at frame HIT, embers rise.
# Copy it, give it the skill's OWN picture (its sign, its shape, its two or three colours), then:   efk.sh effect.py
import os
import numpy as np
from PIL import Image
from efk import *

OUT = os.path.join(os.environ.get('OUT', os.path.dirname(os.path.abspath(__file__))), 'effect')
HIT = 78                                   # the frame in which the game deals the damage: cast time + flight, x 60
os.makedirs(OUT + '/T', exist_ok=True)
rng = np.random.default_rng(3)             # a fixed seed: the same picture every time


# --- pictures: few flat tones with clear edges, the colour is in them ---------------------------------
def field(w, h):
    y, x = np.mgrid[0:h, 0:w]
    return (x + .5) / w * 2 - 1, 1 - (y + .5) / h * 2
def soft(a, b, v):
    t = ((v - a) / (b - a)).clip(0, 1)
    return t * t * (3 - 2 * t)
def picture(name, r, g, b, a):
    Image.fromarray((np.dstack([np.broadcast_to(c, a.shape) for c in (r, g, b, a)]).clip(0, 1) * 255).astype('uint8'), 'RGBA').save(f'{OUT}/T/{name}.png')

x, y = field(256, 256); r = np.hypot(x, y); turn = np.arctan2(y, x) / (2 * np.pi)
picture('glow', 1, .88, .62, soft(1, 0, r) ** 1.7)
mark = ((abs(r - .62) < .03) | (abs(r - .52) < .01) | ((r > .66) & (r < .95 - .5 * abs((turn * 12) % 1 - .5)))).astype(float)
picture('sign', 1, .58 + .3 * mark, .18 + .34 * mark, np.maximum(mark, soft(.25, 0, abs(r - .62)) * .4))
picture('glint', 1, .95, .8, np.maximum(abs(x) ** .5 + abs(y) ** .5 < 1, soft(.5, 0, r) * .5))
x, y = field(64, 512); picture('ray', 1, .95, .74, soft(1, .35, abs(x) / np.maximum(.9 * (1 - abs(y) ** 3), .02)))
x, y = field(256, 512)                     # the pillar: hot heart, torn orange sides; its top joins its foot, so it can run
streak = sum(np.sin(x * f + p + np.sin(y * np.pi * k) * .6) for f, p, k in ((9, 1, 1), (17, 4, 2), (31, 2, 1))) / 3
q = (1 - abs(x)) * 1.05 + streak * .22
side, mid, hot = soft(.16, .2, q), soft(.42, .47, q), soft(.78, .84, q)
picture('beam', .93 + .07 * mid, .36 + .34 * mid + .28 * hot, .14 + .2 * mid + .52 * hot, side * (.62 + .22 * mid + .16 * hot))
x, y = field(256, 256); t = (y + .95) / 1.9; bend = -.25 * np.sin(t * np.pi * 1.25) * t     # one lick of fire: bent, pointed, three tones
fire = np.zeros((256, 256, 4))
for wide, top, tone in ((.5, 1, (.86, .3, .2)), (.4, .84, (1, .58, .2)), (.24, .58, (1, .88, .5))):
    k = (t / top).clip(0, 1); fire[(k > 0) & (k < 1) & (abs(x - bend) < wide * np.sin(np.pi * k ** .5) * (1 - .35 * k))] = (*tone, 1)
picture('lick', *np.moveaxis(fire, 2, 0))

# --- act one: it gathers (ends AT the hit) ------------------------------------------------------------
L = []
L.append(node('sign', 'sign', life=HIT + 12, loc=[0, .05, 0], rot=FLAT, scale=dict(s=(4.6, 4.6, 1), e=(3.4, 3.4, 1), o=-30), fin=20, fout=12))
L.append(node('light above', 'glow', at=14, life=HIT - 14, loc=[0, 4.6, 0], scale=dict(s=(.4, .4, 1), e=(3, 3, 1), i=-10), fin=10, fout=3, color=(255, 160, 80, 230)))
L.append(node('drawn in', 'glint', n=34, every=1.5, at=12, life=(18, 26), circle=((1.7, 2.3), 'any'), loc=dict(s=(0, (.1, 1), 0), e=(0, 4.6, 0), i=-20), scale=dict(s=((.15, .28), (.15, .28), 1), e=(.04, .04, 1)), fin=5))
L.append(node('falls', 'ray', at=HIT - 6, life=8, loc=dict(s=(0, 2, 0), e=(0, -.6, 0), i=-20), quad=(-.5, .5, 0, 1), scale=[.9, 7, 1], bill=UPRIGHT, fin=2, fout=2))
# --- act two: the picture of the skill. Dark twin, body as paint, a little light, a thin white heart ---
for name, tex, wide, tint, light, run in (('dark twin', 'beam', 3.2, (110, 24, 40, 190), False, -9), ('body', 'beam', 2.6, (255, 235, 215, 235), False, -22), ('light', 'beam', 1.9, (255, 130, 60, 110), True, -34)):
    L.append(node(name, tex, at=HIT, life=44, loc=[0, -.05, 0], quad=(-.5, .5, 0, 1), scale=dict(s=(wide, 11, 1), e=(wide * .1, 11, 1), i=-30), bill=UPRIGHT, add=light, fin=2, fout=16, color=tint, uv=scroll(256, 512, 0, run), wrap=0))
L.append(node('heart', 'ray', at=HIT, life=30, quad=(-.5, .5, 0, 1), scale=dict(s=(.6, 16, 1), e=(.1, 16, 1), i=-20), bill=UPRIGHT, fin=2, fout=12, color=(255, 235, 190, 215)))
L.append(node('fire round it', 'lick', n=26, every=.6, at=HIT + 1, life=(16, 28), circle=((1.35, 1.8), 'any'), quad=(-.5, .5, 0, 1), scale=dict(s=((.9, 1.3), (.9, 1.4), 1), e=((.25, .45), (2, 3.4), 1), o=-20), bill=UPRIGHT, add=False, fin=2, fout=4))
# --- act three: it leaves well ------------------------------------------------------------------------
L.append(node('sparks', 'ray', n=28, every=.15, at=HIT, life=(14, 28), loc=dict(p=(0, .5, 0), v=((-.17, .17), (.06, .24), (-.17, .17)), a=(0, -.008, 0)), scale=dict(s=((.07, .12), (.5, .9), 1), e=(.02, .15, 1)), bill=ALONG, fout=8))
L.append(node('rising', 'glint', n=44, every=1, at=HIT + 2, life=(34, 60), circle=((.2, 1.7), 'any'), loc=dict(v=(0, (.05, .11), 0)), scale=dict(s=((.15, .32), (.15, .32), 1), e=(.02, .02, 1)), fin=3, fout=14))
save(OUT + '/effect.efkproj', L, 200)
