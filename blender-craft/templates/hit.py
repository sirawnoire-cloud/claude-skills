# A plain blow, as an example for everything small: over in a third of a second, few layers, one clear shape. Played dozens of times at once, so it stays cheap.
#   efk.sh hit.py     Frame 0 = the moment of the hit. The game turns it to the direction of the blow (handle.setRotation).
# Another colour = another TONE and another file: handle.setAllColor multiplies, and orange times blue is mud.
import os
import numpy as np
from PIL import Image
from efk import *

TONE, DARK = (1, .55, .16), (90, 20, 40, 210)     # the strong colour (the heart is white-hot), its dark twin
OUT = os.path.join(os.environ.get('OUT', os.path.dirname(os.path.abspath(__file__))), 'hit')
os.makedirs(OUT + '/T', exist_ok=True)
y, x = np.mgrid[0:128, 0:128]; x = (x + .5) / 64 - 1; y = 1 - (y + .5) / 64; r = np.hypot(x, y)
def picture(name, tone, a):                # white-hot where tone = 1, strong colour where 0
    c = [1 - (1 - k) * (1 - tone) for k in TONE]
    Image.fromarray((np.dstack([*c, a]).clip(0, 1) * 255).astype('uint8'), 'RGBA').save(f'{OUT}/T/{name}.png')
inner = np.hypot(x * 1.0, y + .42)         # a crescent: one circle minus another
picture('cut', ((r > .78) & (inner > .98)).astype(float), ((r < .96) & (inner > .8)).astype(float))
star = abs(x) ** .55 + abs(y) ** .55; picture('star', (star < .72).astype(float), (star < 1).astype(float))
picture('chip', (abs(x) + abs(y) < .5).astype(float), (abs(x) + abs(y) < .95).astype(float))

L = [
    # the crescent lies on its side, as placed (rot): only so does it turn with the blow. A layer that faces the camera ignores setRotation
    node('dark twin', 'cut', life=15, loc=[0, 0, 0], rot=FLAT, scale=dict(s=(1.5, 1.5, 1), e=(2.9, 2.6, 1), o=-30), add=False, fout=8, color=DARK),
    node('cut', 'cut', life=12, loc=[0, .03, 0], rot=FLAT, scale=dict(s=(1.1, 1.1, 1), e=(2.4, 2.1, 1), o=-30), add=False, fout=5),
    node('star', 'star', life=7, scale=dict(s=(1.9, 1.9, 1), e=(.3, .3, 1), i=-10), add=False, fout=2),
    node('chips', 'chip', n=7, every=0, life=(10, 18), loc=dict(p=(0, 0, 0), v=((-.12, .12), (.02, .16), (-.12, .12)), a=(0, -.012, 0)), scale=dict(s=((.12, .24), (.3, .5), 1), e=(.02, .06, 1)), bill=ALONG, add=False),
]
save(OUT + '/hit.efkproj', L, 20)
