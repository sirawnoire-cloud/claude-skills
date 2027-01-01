"""Small places with one planted fault each, for tests/scene-test.sh."""
import copy
import json
import random
import struct
import sys

out = sys.argv[1]
random.seed(4)
SHAPES = {"oak:0": {"min": [-0.9, -0.9, 0], "max": [0.9, 0.9, 2.4], "base": [-0.2, -0.2, 0.2, 0.2], "spots": [[0, 0]]},
          "house": {"min": [-3, -2, 0], "max": [3, 2, 3.4], "door": 2.3},
          "tower": {"min": [-1, -1, 0], "max": [1, 1, 7], "landmark": True},
          "crate": {"min": [-0.4, -0.4, 0], "max": [0.4, 0.4, 0.8]},
          "grass": {"min": [-0.3, -0.3, 0], "max": [0.3, 0.3, 0.3]}, "lamp": {"min": [-0.2, -0.2, 2], "max": [0.2, 0.2, 2.4]}}
SHAPES |= {f"oak:{i}": SHAPES["oak:0"] for i in (1, 2)}


def good():
    walk = [["#" if x in (0, 59) or y in (0, 39) else "." for x in range(60)] for y in range(40)]
    d = {"hero": 1.8, "elev": 50, "view": [13, 9], "walk": walk, "start": [5, 20], "goals": {"gate": [54, 20], "well": [30, 34]}, "shapes": copy.deepcopy(SHAPES), "items": []}
    for x, y in ((8, 8), (21, 12), (34, 7), (48, 11), (14, 30), (41, 31), (52, 27)):  # groves
        for _ in range(4):
            put(d, f"oak:{random.randrange(3)}", x + random.randint(-3, 3), y + random.randint(-3, 3), turn=random.uniform(0, 360), scale=random.uniform(0.8, 1.2), solid=True)
    for x in (12, 30, 47):
        put(d, "tower", x, 17, solid=True, wide=1)
    for x, y in ((5, 16), (18, 22), (44, 21), (26, 30), (55, 15), (8, 25), (55, 35), (35, 27), (40, 14)):
        put(d, "crate", x, y, solid=True)
    for _ in range(30):
        put(d, "grass", random.randint(1, 58), random.randint(1, 38))
    put(d, "lamp", 12, 21)
    return d


def put(d, shape, x, y, h=0, turn=0, scale=1, solid=False, wide=0):
    d["items"].append({"shape": shape, "at": [x + 0.5, y + 0.5, h], "turn": turn, "scale": scale})
    if solid:
        for j in range(y - wide, y + wide + 1):
            for i in range(x - wide, x + wide + 1):
                d["walk"][j][i] = "#"


def save(name, d):
    d["walk"] = ["".join(r) for r in d["walk"]]
    json.dump(d, open(f"{out}/{name}.json", "w"))


save("good", good())
d = good(); [d["walk"][y].__setitem__(40, "#") for y in range(40)]; save("unreachable", d)
d = good(); [d["walk"][y].__setitem__(47, "#") for y in range(40) if y != 20]; save("narrow", d)
d = good(); put(d, "crate", 20, 20, h=0.5, solid=True); save("floating", d)
d = good(); put(d, "crate", 20, 20, h=-0.6, solid=True); save("buried", d)
d = good(); d["height"] = [[x * 0.5 for x in range(60)] for _ in range(40)]; [i["at"].__setitem__(2, (i["at"][0] - 0.5) * 0.5) for i in d["items"]]; put(d, "house", 20, 25, h=10, solid=True, wide=3); save("slope", d)
d = good(); put(d, "crate", 20, 20); save("intheway", d)
d = good(); d["shapes"]["house"]["max"][2] = 9; [put(d, "house", x, y, solid=True, wide=3) for x in (20, 38, 55) for y in (12, 23, 29, 35)]; save("hides", d)
d = copy.deepcopy(d); d["walk"] = [list(r) for r in d["walk"]]; d["shapes"]["house"]["clear"] = True; save("fades", d)
d = good(); [i.update(turn=0, scale=1, shape="oak:0") for i in d["items"] if i["shape"].startswith("oak")]; save("twins", d)
d = good(); d["items"] = [i for i in d["items"] if not i["shape"].startswith("oak")]; [put(d, f"oak:{(x * 7 + y) % 3}", x, y, turn=(x * 37 + y * 91) % 360, scale=0.8 + (x * 3 + y) % 5 / 10, solid=True) for x in range(4, 56, 6) for y in range(4, 36, 6)]; save("rows", d)
d = good(); d["items"] = [i for i in d["items"] if i["at"][0] < 20]; save("empty", d)
d = good(); d["shapes"]["house"]["door"] = 1.7; put(d, "house", 20, 25, solid=True, wide=3); save("door", d)
d = good(); [r.__setitem__(slice(None), ["."] * 60) for r in d["walk"][:1] + d["walk"][-1:]]; save("edge", d)
d = good(); put(d, "statue", 20, 20); save("noshape", d)
d = good(); d["items"] += [dict(i) for i in d["items"] if i["shape"].startswith("oak")][:3]; save("double", d)
d = good(); d["walk"][3] = d["walk"][3][:-4]; save("broken", d)


# a scene as Blender exports it: ground, boxes that share one mesh, one of them in the air, empties for the places
def glb(name, boxes):
    def box(x, y, z):
        P = [(i * x, j * y, k * z) for i in (-1, 1) for j in (0, 1) for k in (-1, 1)]
        return P, [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]
    data, views, acc, meshes = b"", [], [], []
    for P, T in (([(-15, 0, -10), (15, 0, -10), (15, 0, 10), (-15, 0, 10)], [0, 2, 1, 0, 3, 2]), box(0.5, 1, 0.5)):
        for fmt, rows, kind, ct in (("f", [v for p in P for v in p], "VEC3", 5126), ("H", T, "SCALAR", 5123)):
            raw = struct.pack(f"<{len(rows)}{fmt}", *rows)
            raw += b"\0" * (-len(raw) % 4)
            views.append({"buffer": 0, "byteOffset": len(data), "byteLength": len(raw)})
            acc.append({"bufferView": len(views) - 1, "componentType": ct, "count": len(rows) // (3 if kind == "VEC3" else 1), "type": kind})
            data += raw
        meshes.append({"primitives": [{"attributes": {"POSITION": len(acc) - 2}, "indices": len(acc) - 1}]})
    nodes = [{"name": "ground", "mesh": 0}, {"name": "start", "translation": [-13, 0, 0]}, {"name": "goal gate", "translation": [13, 0, 0]}]
    nodes += [{"name": f"crate.{i:03}", "mesh": 1, "translation": p} for i, p in enumerate(boxes)]
    j = json.dumps({"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(data)}]}).encode()
    j += b" " * (-len(j) % 4)
    open(f"{out}/{name}.glb", "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(data)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(data), 0x004E4942) + data)


spread = [(x, 0, z) for x in range(-12, 13, 6) for z in (-6, 5)]
glb("glbgood", spread)
glb("glbair", [*spread, (2, 0.7, 1)])
glb("glbwall", [*spread, *((3.5, 0, z / 2) for z in range(-20, 21))])
