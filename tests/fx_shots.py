"""Draws small fights with known faults, for the test of blender-craft/scripts/fx.sh."""
import json, os, sys
from PIL import Image, ImageDraw
out = sys.argv[1]; C, K, R = 120, 8, 4; N = K * R; STEP = 40; HIT = 160
G, KEY, BY, HURT = (58, 64, 50), (0, 255, 0), (150, 90, 60), (70, 60, 70)
SETS = {}


def good(d, t, w):  # a violet hook through the target: bright, main and dark, that thins out
    k = (t - HIT + 40) / 400
    if 0 <= k < 1:
        x, r = 60 + 14 * w, 26
        a = (-70, 70) if w > 0 else (110, 250)
        for wide, c in ((12, (40, 20, 90)), (8, (160, 90, 255)), (3, (240, 225, 255))):
            wide = round(wide * (1 - k))
            if wide > 0: d.arc([x - r, 62 - r, x + r, 62 + r], *a, fill=c, width=wide)


def shoot(name, fx, group="job", kind="hit", turns=(90, 270), react=True, contact=HIT, into=None):
    for turn in turns:
        w = 1 if turn == 90 else -1
        im = Image.new("RGB", (K * C, R * C * 4), G)
        for i in range(N):
            t = i * STEP
            for band in range(4):
                cell = Image.new("RGB", (C, C), G if band < 2 else KEY); d = ImageDraw.Draw(cell)
                x = 60 - 22 * w
                if band != 2: d.rectangle([x - 8, 42, x + 8, 82], fill=BY)
                x = 60 + 22 * w + (3 * w if react and HIT < t < HIT + 200 else 0)
                if band != 3: d.rectangle([x - 9, 48, x + 9, 80], fill=(240, 235, 225) if react and HIT < t < HIT + 90 else HURT)
                if band == 0: fx(d, t, w)
                im.paste(cell, ((i % K) * C, (band * R + i // K) * C))
        sheet = f"{name}@{turn}.png"; im.save(os.path.join(out, sheet))
        SETS.setdefault(into or name, []).append({"id": name, "group": group, "kind": kind, "turn": turn, "ahead": [w, 0], "sheet": sheet, "cell": C, "cols": K, "rows": R, "times": [i * STEP for i in range(N)], "contact": contact, "ranged": False})


def disc(d, x, y, r, c): d.ellipse([x - r, y - r, x + r, y + r], fill=c)
def when(a, b, f): return lambda d, t, w: f(d, t, w) if a <= t < b else None


V = (160, 90, 255)
shoot("good", good)
shoot("nothing", lambda d, t, w: None)
shoot("behind", when(120, 400, lambda d, t, w: disc(d, 14 if w > 0 else 106, 62, 12, V)))
shoot("backwards", lambda d, t, w: good(d, t, 1))  # made for one side only
shoot("misses", when(120, 400, lambda d, t, w: disc(d, 60 + 22 * w, 16, 9, V)))
shoot("late", lambda d, t, w: good(d, t - 480, w))
shoot("hides", when(120, 700, lambda d, t, w: d.rectangle([60 + 22 * w - 18, 40, 60 + 22 * w + 18, 90], fill=V if t < 640 else G)))
shoot("crowded", when(120, 320, lambda d, t, w: [disc(d, 8 + 13 * (i % 9), 12 + 13 * (i // 9), 3, V) for i in range(72)]))
shoot("white", when(120, 320, lambda d, t, w: disc(d, 60 + 22 * w, 62, 20 - t / 40, (255, 255, 255))))
shoot("ground", when(120, 320, lambda d, t, w: disc(d, 60 + 22 * w, 62, 20 - t / 40, (84, 92, 72))))
shoot("lingers", when(120, 9999, lambda d, t, w: disc(d, 60 + 22 * w, 62, 18, V)))
shoot("cutoff", when(120, 320, lambda d, t, w: disc(d, 60 + 22 * w, 62, 18, V)))
shoot("noreaction", good, react=False)
shoot("flicker", lambda d, t, w: (d.rectangle([0, 0, C, C], fill=(250, 240, 200)) if (t // 80) % 2 and t < 1000 else None))
shoot("one", good, into="alike"); shoot("two", good, into="alike")
shoot("oneside", lambda d, t, w: good(d, t, w) if w > 0 else when(120, 200, lambda d, t, w: disc(d, 60 + 22 * w, 62, 3, V))(d, t, w))
for i, c in enumerate(((160, 90, 255), (90, 200, 90), (230, 120, 40))):
    shoot(f"skill{i}", when(120, 320, lambda d, t, w, c=c, i=i: disc(d, 60 + 22 * w, 62, 14 + i - t / 40, c)), into="loud")
shoot("cut", when(120, 320, lambda d, t, w: disc(d, 60 + 22 * w, 62, 34 - t / 40, (250, 220, 150))), group="plain.sword", kind="plain", into="loud")
shoot("buff", when(0, 900, lambda d, t, w: d.ellipse([20, 60, 70, 95], outline=V, width=max(1, 7 - t // 120))), kind="self", turns=(90,), contact=None)
for k, v in SETS.items():
    json.dump({"grounds": ["#3a4032", "#8fa862"], "shots": v}, open(os.path.join(out, k + ".json"), "w"))
