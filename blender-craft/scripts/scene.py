# SPDX-License-Identifier: MIT
"""blender-craft scene check: where things stand in a place, measured. It reads, never changes anything.

SCENE.json (written by the game's own map code, so the check sees what the player gets):
{ "hero": 1.8, "elev": 50, "view": [13, 9],          hero's height; camera steepness; cells on one screen (across, deep)
  "walk": ["..##", ...],                             one letter a cell, "." = can be walked on; row 0 is the FAR edge of the screen
  "height": [[0, 0.5, ...], ...],                    optional: ground height in the middle of each cell
  "start": [x, y], "goals": {"gate": [x, y]},        cells
  "shapes": {"oak": {"min": [x, y, h], "max": [x, y, h],      box round the shape, h = up, before turning
                     "base": [x0, y0, x1, y1],       optional: what touches the ground (the trunk, not the crown)
                     "spots": [[x, y], ...],         optional: where it is between ankle and head, a point every 0.25
                     "file": "oak.glb",              instead of all four: measured from the model
                     "soft": true,                   one walks through it (grass)
                     "hang": true,                   meant to float or to swim (sign, lamp, boat)
                     "clear": true,                  the game fades it when it hides the hero
                     "nature": true, "landmark": true, "door": 2.2}},
  "items": [{"shape": "oak", "at": [x, y, h], "turn": 90, "scale": 1}] }
SCENE.glb: every object is a thing, objects sharing a mesh are the same shape, names with ground|floor|terrain|road|path are the
ground, "start" and "goal..." are places. One unit = one cell.
"""
import argparse
import json
import math
import os
import re
import struct
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageDraw

NATURE = re.compile(r"tree|oak|pine|palm|cypress|olive|bush|shrub|rock|stone(?!wall)|boulder|log|stump|mushroom|cactus|plant|fern", re.I)
GROUND = re.compile(r"ground|floor|terrain|road|path", re.I)
SOFT = re.compile(r"grass|tuft|flower|pebble|leaves|reed", re.I)
HANG = re.compile(r"hang|lamp|lantern|banner|sign|float|cloud|boat|bird", re.I)
checks, marks, go_look = [], [], []


def say(level, name, text):
    checks.append({"level": level, "check": name, "text": text})


def at(x, y):
    return f"{x:.0f},{y:.0f}"


# ---------- reading ----------
KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class Glb:
    def __init__(self, path):
        raw = open(path, "rb").read()
        if raw[:4] != b"glTF":
            raise RuntimeError(f"{path} is not a .glb")
        n = struct.unpack_from("<I", raw, 12)[0]
        self.j = json.loads(raw[20:20 + n])
        self.bin = raw[28 + n:]

    def read(self, i):
        a = self.j["accessors"][i]
        t, w = np.dtype(KIND[a["componentType"]]), WIDE[a["type"]]
        if "bufferView" not in a:
            return np.zeros((a["count"], w))
        v = self.j["bufferViews"][a["bufferView"]]
        o, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride") or t.itemsize * w
        b = np.frombuffer(self.bin, np.uint8, count=(a["count"] - 1) * step + t.itemsize * w, offset=o)
        rows = np.lib.stride_tricks.as_strided(b, (a["count"], t.itemsize * w), (step, 1))
        out = np.frombuffer(rows.tobytes(), t).reshape(a["count"], w).astype(float)
        if a.get("normalized") and t.kind in "iu":
            out = np.maximum(out / np.iinfo(t).max, -1)
        return out

    def mesh(self, i):
        P, T, n = [], [], 0
        for p in self.j["meshes"][i]["primitives"]:
            if p.get("mode", 4) != 4:
                continue
            if "KHR_draco_mesh_compression" in p.get("extensions", {}) or "POSITION" not in p["attributes"]:
                raise RuntimeError("packed meshes (Draco) cannot be read: export without compression")
            q = self.read(p["attributes"]["POSITION"])
            k = self.read(p["indices"]).astype(int).ravel() if "indices" in p else np.arange(len(q))
            P.append(q)
            T.append(k[: len(k) // 3 * 3].reshape(-1, 3) + n)
            n += len(q)
        return (np.concatenate(P), np.concatenate(T)) if P else (np.zeros((0, 3)), np.zeros((0, 3), int))

    def nodes(self):
        """(top object's name, node, world matrix) for everything in the scene."""
        N = self.j.get("nodes", [])

        def local(n):
            if "matrix" in n:
                return np.array(n["matrix"], float).reshape(4, 4).T
            x, y, z, w = n.get("rotation", (0, 0, 0, 1))
            M = np.eye(4)
            M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", (1, 1, 1)))
            M[:3, 3] = n.get("translation", (0, 0, 0))
            return M
        todo = [(i, np.eye(4)) for i in self.j["scenes"][self.j.get("scene", 0)]["nodes"]]
        while todo:
            i, M = todo.pop()
            M = M @ local(N[i])
            yield N[i], M
            todo += [(c, M) for c in N[i].get("children", [])]


flat = lambda P: P[:, [0, 2, 1]]  # glTF (right, up, toward us) -> (right, toward us, up)


def body(P, T, hero):
    """Points all over the faces, so that a long wall counts between its corners too."""
    if not len(T):
        return P
    A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    long = np.maximum(np.linalg.norm(A - B, axis=1), np.maximum(np.linalg.norm(A - C, axis=1), np.linalg.norm(B - C, axis=1)))
    out = [P]
    for n in (4, 16):
        k = long > hero * (0.25 if n == 4 else 2)
        for u in range(n + 1):
            for v in range(n + 1 - u):
                out.append(A[k] + (B[k] - A[k]) * u / n + (C[k] - A[k]) * v / n)
    return np.concatenate(out)


def measure(P, hero):
    """Box, the part that touches the ground, and where it stands in a person's way."""
    lo, hi = P.min(0), P.max(0)
    b = P[P[:, 2] < lo[2] + max(0.05 * hero, 0.08 * (hi[2] - lo[2]))]
    m = P[(P[:, 2] > lo[2] + 0.08 * hero) & (P[:, 2] < lo[2] + hero)]
    return {"min": lo.tolist(), "max": hi.tolist(), "base": [*b[:, :2].min(0), *b[:, :2].max(0)], "spots": np.unique(np.round(m[:, :2] * 4), axis=0) / 4}


class Thing:
    __slots__ = ("key", "x", "y", "turn", "scale", "box", "base", "pts", "slab", "c", "s", "o", "h0", "h1", "soft", "hang", "clear", "nature", "landmark", "door")

    def __init__(self, key, shape, pos, turn, scale):
        self.key, self.turn, self.scale = key, turn % 360, scale
        self.x, self.y = pos[0], pos[1]
        r = math.radians(turn)
        self.c, self.s, self.o = math.cos(r), math.sin(r), pos
        lo, hi = shape["min"], shape["max"]
        xy = [self.put(x * scale, y * scale) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]
        self.box = min(p[0] for p in xy), min(p[1] for p in xy), max(p[0] for p in xy), max(p[1] for p in xy)
        self.base = [v * scale for v in shape.get("base") or (lo[0], lo[1], hi[0], hi[1])]
        self.pts = np.asarray(shape["spots"], float).reshape(-1, 2) * scale if "spots" in shape else None
        b = self.base
        self.slab = turn % 90 > 3 and turn % 90 < 87 and (b[2] - b[0]) * (b[3] - b[1]) > 0.7 * scale ** 2 * (hi[0] - lo[0]) * (hi[1] - lo[1])  # a house or wall, turned
        self.h0, self.h1 = pos[2] + lo[2] * scale, pos[2] + hi[2] * scale
        name = key.split(":")[0]
        self.soft = shape.get("soft", bool(SOFT.search(name)))
        self.hang = shape.get("hang", bool(HANG.search(name)))
        self.nature = shape.get("nature", bool(NATURE.search(name)))
        self.clear, self.landmark, self.door = shape.get("clear", False), shape.get("landmark", False), shape.get("door")

    def put(self, x, y):
        return self.o[0] + x * self.c + y * self.s, self.o[1] - x * self.s + y * self.c

    def spread(self, rect, step):
        x0, y0, x1, y1 = rect
        X, Y = np.meshgrid(np.linspace(x0, x1, max(2, int((x1 - x0) / step) + 1)), np.linspace(y0, y1, max(2, int((y1 - y0) / step) + 1)))
        return np.stack([X.ravel(), Y.ravel()], 1)

    def spots(self, under=False):
        """Where it stands on the map: under = what touches the ground, else what a walker would bump into."""
        q = self.spread(self.base, 0.5) if under else self.pts if self.pts is not None else self.spread(self.base, 0.25)
        return self.o[0] + q[:, 0] * self.c + q[:, 1] * self.s, self.o[1] - q[:, 0] * self.s + q[:, 1] * self.c


def from_json(path, a):
    d = json.load(open(path))
    hero = a.hero or d.get("hero")
    if not hero:
        raise RuntimeError('say how tall the hero is: "hero" in the file, or --hero')
    here = os.path.dirname(os.path.abspath(path))
    shapes = {}
    for k, s in d["shapes"].items():
        s = dict(s)
        if "file" in s:
            g = Glb(os.path.join(here, s["file"]))
            P = [body(flat((g.mesh(n["mesh"])[0] @ M[:3, :3].T) + M[:3, 3]), g.mesh(n["mesh"])[1], hero) for n, M in g.nodes() if "mesh" in n]
            s = {**measure(np.concatenate(P), hero), **s}
        shapes[k] = s
    lost = sorted({i["shape"] for i in d["items"]} - set(shapes))
    if lost:
        say("FAIL", "no shape", f"{len(lost)} names on the map have no shape, nothing will stand there: " + ", ".join(lost[:8]))
    things = [Thing(i["shape"], shapes[i["shape"]], i["at"], i.get("turn", 0), i.get("scale", 1)) for i in d["items"] if i["shape"] in shapes]
    walk = d.get("walk")
    if walk and len({len(r) for r in walk}) != 1:
        raise RuntimeError('the rows of "walk" are not equally long')
    W = np.array([[c == "." for c in r] for r in walk]) if walk else None
    H = np.array(d["height"], float) if "height" in d else None
    if H is not None and W is not None and H.shape != W.shape:
        raise RuntimeError(f'"height" is {H.shape[1]} x {H.shape[0]}, "walk" is {W.shape[1]} x {W.shape[0]}')
    if H is None and W is not None:
        H = np.zeros(W.shape)
    return hero, d.get("elev"), d.get("view"), things, W, H, d.get("start"), d.get("goals", {})


def from_glb(path, a):
    if not a.hero:
        raise RuntimeError("say how tall the hero is, in the scene's units: --hero 1.8")
    g, hero = Glb(path), a.hero
    meshes, ground, raw, spots = {}, [], [], {}
    for n, M in g.nodes():
        name = re.sub(r"\.\d+$", "", n.get("name", "thing"))
        where = flat(M[None, :3, 3])[0]
        if re.match(r"start|goal", name, re.I):
            spots[n.get("name")] = where
        if "mesh" not in n or re.match(r"start|goal", name, re.I):
            continue
        P, T = meshes.setdefault(n["mesh"], g.mesh(n["mesh"]))
        if not len(P):
            continue
        if GROUND.search(name):
            ground.append((flat(P @ M[:3, :3].T + M[:3, 3]), T))
        else:
            raw.append((name, n["mesh"], P, T, M, where))
    if not ground:
        raise RuntimeError("no ground in the scene: name it ground, floor, terrain, road or path")
    lo, hi = np.min([P.min(0) for P, _ in ground], axis=0), np.max([P.max(0) for P, _ in ground], axis=0)
    off = np.array([math.floor(lo[0]), math.floor(lo[1]), 0.0])
    w, h = int(math.ceil(hi[0] - off[0])), int(math.ceil(hi[1] - off[1]))
    if w * h > 4_000_000:
        raise RuntimeError(f"the ground is {w} x {h} units: one unit should be about one step, scale it")
    H = np.full((h, w), -np.inf)
    for P, T in ground:  # the height in the middle of each cell
        for A, B, C in (P - off)[T]:
            d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
            if abs(d) < 1e-9:
                continue
            x0, x1 = max(0, math.floor(min(A[0], B[0], C[0]) - 0.5)), min(w, math.ceil(max(A[0], B[0], C[0]) + 0.5))
            y0, y1 = max(0, math.floor(min(A[1], B[1], C[1]) - 0.5)), min(h, math.ceil(max(A[1], B[1], C[1]) + 0.5))
            X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            u = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
            v = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
            k = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
            part = H[y0:y1, x0:x1]
            part[k] = np.maximum(part[k], (u * A[2] + v * B[2] + (1 - u - v) * C[2])[k])
    there = np.isfinite(H)
    things = []
    for name, m, P, T, M, where in raw:
        R = M[:3, :3]
        scale = float(np.cbrt(abs(np.linalg.det(R)))) or 1.0
        turn = math.degrees(math.atan2(R[0, 2], R[2, 2]))  # about the upright axis
        r = math.radians(turn)
        back = np.array([[math.cos(r), 0, -math.sin(r)], [0, 1, 0], [math.sin(r), 0, math.cos(r)]])
        Q = body(flat((P @ R.T) @ back.T), T, hero)
        t = Thing(name, measure(Q, hero), (where - off).tolist(), turn, 1)
        t.key, t.scale = f"{name}#{m}", scale
        things.append(t)
    W = there.copy()
    H = np.where(there, H, lo[2])
    for t in things:  # no list of cells to walk on: what nothing stands on, and is not steep
        if not t.soft and t.h1 - t.h0 > 0.15 * hero:
            X, Y = t.spots()
            i, j = np.floor(X).astype(int), np.floor(Y).astype(int)
            k = (i >= 0) & (j >= 0) & (i < w) & (j < h)
            W[j[k], i[k]] = False
    gy, gx = np.gradient(H) if min(H.shape) > 1 else (np.zeros(H.shape), np.zeros(H.shape))
    W &= np.hypot(gx, gy) < 1.2
    cell = lambda p: [int(p[0] - off[0]), int(p[1] - off[1])]
    start = next((cell(p) for n, p in spots.items() if n.lower().startswith("start")), None)
    return hero, None, None, things, W, H, start, {n: cell(p) for n, p in spots.items() if n.lower().startswith("goal")}


# ---------- measuring ----------
def flood(W, seeds):
    seen = np.zeros(W.shape, bool)
    q = deque()
    for x, y in seeds:
        if 0 <= y < W.shape[0] and 0 <= x < W.shape[1] and W[y, x] and not seen[y, x]:
            seen[y, x] = True
            q.append((x, y))
    L, h, w = W.tolist(), *W.shape
    S = seen.tolist()
    while q:
        x, y = q.popleft()
        for i, j in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= i < w and 0 <= j < h and L[j][i] and not S[j][i]:
                S[j][i] = True
                q.append((i, j))
    return np.array(S)


def close_to(seen, p, r=1):
    x, y = int(p[0]), int(p[1])
    return bool(seen[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].any())


def check_ways(W, start, goals):
    if start is None:
        return say("skip", "ways", "no start given: whether every place can be reached is NOT checked")
    near = [(int(start[0]) + i, int(start[1]) + j) for i in (0, -1, 1) for j in (0, -1, 1)]
    seen = flood(W, near)
    if not seen.any():
        return say("FAIL", "ways", f"the start {at(*start)} is not on ground one can walk on")
    lost = [n for n, p in goals.items() if not close_to(seen, p)]
    for n in lost:
        marks.append(("goal", goals[n]))
    if lost:
        say("FAIL", "ways", f"{len(lost)} of {len(goals)} places cannot be reached from the start: " + ", ".join(f"{n} ({at(*goals[n])})" for n in lost[:8]))
    else:
        say("ok", "ways", f"{len(goals)} places, all reached from the start")
    shut = W & ~seen
    if shut.sum() > max(20, 0.02 * W.sum()):
        ys, xs = np.nonzero(shut)
        say("WARN", "shut off", f"{shut.sum() / W.sum():.0%} of the ground one could walk on cannot be reached, for example at {at(xs[len(xs) // 2], ys[len(ys) // 2])}")
    fat = W.copy()  # room for three side by side
    for ax in (0, 1):
        f = fat.copy()
        f[1:-1, :] &= (fat[2:, :] & fat[:-2, :]) if ax == 0 else True
        if ax == 1:
            f[:, 1:-1] &= fat[:, 2:] & fat[:, :-2]
        fat = f
    ys, xs = np.nonzero(fat)
    if len(xs) and goals:
        d = np.hypot(xs - start[0], ys - start[1])
        wide = flood(fat, [(xs[np.argmin(d)], ys[np.argmin(d)])])
        thin = [n for n, p in goals.items() if n not in lost and not close_to(wide, p, 3)]
        if thin:
            say("WARN", "narrow", f"{len(thin)} places are reached only through a gap less than three cells wide (two people cannot pass, big things get stuck): " + ", ".join(f"{n} ({at(*goals[n])})" for n in thin[:8]))


def ground_at(H, X, Y):
    """Height between the middles of the cells, and how much it changes there."""
    h, w = H.shape
    x, y = np.clip(X - 0.5, 0, w - 1), np.clip(Y - 0.5, 0, h - 1)
    i, j = np.minimum(x.astype(int), max(0, w - 2)), np.minimum(y.astype(int), max(0, h - 2))
    i1, j1 = np.minimum(i + 1, w - 1), np.minimum(j + 1, h - 1)
    u, v = x - i, y - j
    four = np.stack([H[j, i], H[j, i1], H[j1, i], H[j1, i1]])
    return four[0] * (1 - u) * (1 - v) + four[1] * u * (1 - v) + four[2] * (1 - u) * v + four[3] * u * v, np.ptp(four, axis=0)


def check_seat(things, H, hero):
    """Does each thing touch the ground it stands on?"""
    up, down = [], []
    h, w = H.shape
    for t in things:
        if t.hang or t.soft or not (0 <= t.x < w and 0 <= t.y < h):
            continue
        g, rough = ground_at(H, *t.spots(under=True))
        tall = t.h1 - t.h0  # on a cliff the heights of four cells say little: "rough" gives way there
        if t.h0 - float((g + rough).min()) > 0.03 * hero:
            up.append((t.h0 - float(g.min()), t))
        elif float(np.median(g - rough)) - t.h0 > 0.5 * tall and tall > 0.15 * hero:
            down.append(((float(np.median(g)) - t.h0) / tall, t))
    for name, bad, text in (("floating", up, "hang above the ground"), ("buried", down, "are sunk by more than half")):
        bad.sort(key=lambda b: -b[0])
        marks.extend((name, (t.x, t.y)) for _, t in bad)
        if bad:
            kinds = {}
            for v, t in bad:
                kinds.setdefault(t.key, []).append((v, t))
            say("WARN", name, f"{len(bad)} of {len(things)} things {text}: " + "; ".join(f"{k} at {at(v[0][1].x, v[0][1].y)} ({v[0][0] / hero:.0%} of the hero's height)" if name == "floating" else f"{k} at {at(v[0][1].x, v[0][1].y)} ({v[0][0]:.0%})" for k, v in list(kinds.items())[:6]))
            go_look.append((bad[0][1].x, bad[0][1].y, name))
        else:
            say("ok", name, "nothing")


def check_in_the_way(things, W, hero):
    bad = {}
    h, w = W.shape
    for t in things:
        if t.soft or t.hang or t.h1 - t.h0 < 0.15 * hero:
            continue
        X, Y = t.spots()
        i, j = np.floor(X).astype(int), np.floor(Y).astype(int)
        k = (i >= 0) & (j >= 0) & (i < w) & (j < h)
        k[k] &= (abs(X[k] - i[k] - 0.5) < 0.3) & (abs(Y[k] - j[k] - 0.5) < 0.3)  # well inside the cell, not leaning over its edge
        if W[j[k], i[k]].any():
            bad.setdefault(t.key, []).append(t)
    n = sum(map(len, bad.values()))
    marks.extend(("in the way", (t.x, t.y)) for v in bad.values() for t in v)
    if n:
        t = max(bad.values(), key=len)[0]
        go_look.append((t.x, t.y, "walk through it"))
        say("WARN", "in the way", f"{n} things stand where one can walk, people will go through them: " + "; ".join(f"{k} x{len(v)}, at {at(v[0].x, v[0].y)}" for k, v in sorted(bad.items(), key=lambda b: -len(b[1]))[:6]))
    else:
        say("ok", "in the way", "nothing solid on ground one can walk on")


def check_hides(things, W, H, hero, elev):
    """From how much of the ground is the hero's chest hidden behind something nearer to the camera?"""
    hid, by = np.zeros(W.shape, bool), {}
    h, w = W.shape
    slope = math.tan(math.radians(max(5, elev)))
    for t in things:
        if t.soft or t.clear or t.hang or t.h1 - t.h0 < 0.6 * hero:
            continue
        boxes = [t.box]
        if t.slab:  # a wall across the map hides along its own line, not everywhere in the box round it
            X, Y = t.spots(under=True)
            c = np.floor(X).astype(int)
            boxes = [(i, Y[c == i].min() - 0.25, i + 1, Y[c == i].max() + 0.25) for i in np.unique(c)]
        for x0, y0, x1, y1 in boxes:
            in_x, in_y = (0, 0) if t.slab else ((x1 - x0) * 0.1, (y1 - y0) * 0.1)  # a crown is round, its box is not
            i0, i1 = max(0, math.ceil(x0 + in_x - 0.5)), min(w, math.floor(x1 - in_x - 0.5) + 1)
            j0, j1 = max(0, math.floor(y0 - (t.h1 - t.h0) / slope)), min(h, math.ceil(y1))
            if i1 <= i0 or j1 <= j0:
                continue
            ys = np.arange(j0, j1)[:, None] + 0.5
            eye = H[j0:j1, i0:i1] + 0.6 * hero
            enter = eye + np.maximum(0, y0 + in_y - ys) * slope  # height of the line of sight where it meets the thing, and where it leaves it
            leave = eye + (y1 - in_y - ys) * slope
            k = (ys < y1 - in_y) & (enter < t.h1) & (leave > t.h0) & W[j0:j1, i0:i1]
            if k.any():
                hid[j0:j1, i0:i1] |= k
                by.setdefault(t.key, [0, t])[0] += int(k.sum())
    part = hid.sum() / max(1, W.sum())
    if part > 0.08:
        worst = sorted(by.items(), key=lambda b: -b[1][0])[:5]
        t = worst[0][1][1]
        go_look.append((t.x, t.y - (t.h1 - t.h0) / slope / 2, "hidden hero"))
        say("WARN", "hides the hero", f"on {part:.0%} of the ground something nearer to the camera covers him: " + "; ".join(f"{k} ({n} cells)" for k, (n, _) in worst) + ". Move tall things to the far side, or let the game fade them (then say \"clear\")")
    else:
        say("ok", "hides the hero", f"on {part:.1%} of the ground")
    return hid


def check_repeats(things):
    """Nature has no two alike side by side, and no even rows."""
    first, double = {}, []
    for t in things:
        if not t.soft and first.setdefault((t.key, round(t.x, 1), round(t.y, 1), round(t.h0, 1)), t) is not t:
            double.append(t)
    if double:
        say("WARN", "double", f"{len(double)} things stand twice on the same spot (they flicker and cost double), for example {double[0].key} at {at(double[0].x, double[0].y)}")
    wild = [t for t in things if t.nature and not t.soft]
    if len(wild) < 12:
        return say("skip", "repeats", "fewer than 12 trees or stones")
    P = np.array([(t.x, t.y) for t in wild])
    cell = {}
    for i, t in enumerate(wild):
        cell.setdefault((int(t.x // 6), int(t.y // 6)), []).append(i)
    twin, near_ = [], {}
    for i, t in enumerate(wild):
        cx, cy = int(t.x // 6), int(t.y // 6)
        js = np.array([j for a_ in (-1, 0, 1) for b in (-1, 0, 1) for j in cell.get((cx + a_, cy + b), ()) if j != i], int)
        if not len(js):
            continue
        d = np.hypot(*(P[js] - P[i]).T)
        order = np.argsort(d)
        for j in js[order[:3]]:
            o = wild[j]
            if o.key == t.key and abs((o.turn - t.turn + 180) % 360 - 180) < 5 and abs(o.scale / t.scale - 1) < 0.03:
                twin.append(t)
                break
        kind = t.key.split(":")[0].split("#")[0]
        same = [v for j, v in zip(js, d) if wild[j].key.split(":")[0].split("#")[0] == kind]
        if same:
            near_.setdefault(kind, []).append((min(same), t))
    share = len(twin) / len(wild)
    if share > 0.25:
        marks.extend(("twins", (t.x, t.y)) for t in twin)
        go_look.append((twin[0].x, twin[0].y, "twins"))
        say("WARN", "repeats", f"{share:.0%} of {len(wild)} trees and stones have a twin beside them, same shape, same turn, same size: turn and scale each one (size 0.8-1.25), and make 3 or more shapes of a kind. First: {twin[0].key} at {at(twin[0].x, twin[0].y)}")
    else:
        say("ok", "repeats", f"{share:.0%} of {len(wild)} have a twin beside them")
    rows = [(k, float(np.std([x[0] for x in v]) / np.mean([x[0] for x in v])), v[0][1]) for k, v in near_.items() if len(v) >= 12 and np.mean([x[0] for x in v]) > 0]
    rows = [r for r in rows if r[1] < 0.1]
    if rows:
        say("WARN", "even rows", "evenly spaced like a chessboard, which nature never is: " + ", ".join(f"{k} (near {at(t.x, t.y)})" for k, _, t in rows[:5]) + ". Groups of 3-7 with gaps between. A planted orchard may be meant")


def check_screens(things, W, view):
    """Every screenful the player stands in: is there anything, and something to remember?"""
    vw, vh = max(3, int(view[0])), max(3, int(view[1]))
    h, w = W.shape
    solid = [t for t in things if not t.soft]
    some, marked = np.zeros((h, w), int), np.zeros((h, w), int)  # a landmark counts as known up to one screen away in every direction
    for t in solid:
        x0, y0, x1, y1 = t.box
        a_, b = (slice(max(0, int(y0)), max(0, int(y1) + 1)), slice(max(0, int(x0)), max(0, int(x1) + 1))), t.landmark
        some[a_] = 1
        if b:
            marked[a_] = 1
    total = lambda A: np.pad(A.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    S, L = total(some), total(marked)
    empty, plain, n = [], 0, 0
    for y in range(0, h, max(1, vh // 2)):
        for x in range(0, w, max(1, vw // 2)):
            if not W[y, x]:
                continue
            y0, y1, x0, x1 = max(0, y - vh // 2), min(h, y + vh // 2 + 1), max(0, x - vw // 2), min(w, x + vw // 2 + 1)
            box = lambda A, a, b, c, d: A[b, d] - A[a, d] - A[b, c] + A[a, c]
            n += 1
            if not box(S, y0, y1, x0, x1):
                empty.append((x, y))
            plain += not box(L, max(0, y0 - vh), min(h, y1 + vh), max(0, x0 - vw), min(w, x1 + vw))
    if not n:
        return say("skip", "empty", "nothing to walk on")
    if len(empty) > 0.08 * n:
        marks.extend(("empty", p) for p in empty)
        go_look.append((*empty[len(empty) // 2], "nothing there"))
        say("WARN", "empty", f"{len(empty) / n:.0%} of the screens show bare ground and nothing else, for example round {at(*empty[len(empty) // 2])}")
    else:
        say("ok", "empty", f"{len(empty)} of {n} screens without a thing")
    if any(t.landmark for t in solid):
        say("WARN" if plain > 0.35 * n else "ok", "landmarks", f"from {plain / n:.0%} of the ground there is no landmark within a screen's distance" + (": the player cannot tell where he is" if plain > 0.35 * n else ""))
    else:
        say("skip", "landmarks", 'no shape is marked "landmark": whether the player can tell where he is, is NOT checked')


def check_doors(things, hero):
    low = {t.key: t.door * t.scale for t in things if t.door and t.door * t.scale < 1.15 * hero}
    if low:
        say("WARN", "doors", "too low for the hero (he is %.2f): " % hero + ", ".join(f"{k} {v:.2f}" for k, v in list(low.items())[:6]))


def check_edge(W):
    e = np.zeros(W.shape, bool)
    e[0], e[-1], e[:, 0], e[:, -1] = W[0], W[-1], W[:, 0], W[:, -1]
    n = int(e.sum())
    if n > 0.05 * 2 * sum(W.shape):
        ys, xs = np.nonzero(e)
        say("WARN", "edge", f"on {n / (2 * sum(W.shape)):.0%} of its edge the world simply stops under the feet, for example at {at(xs[0], ys[0])}: raise a bank, wood, wall or water there")


# ---------- the picture ----------
INK = {"floating": (255, 60, 60), "buried": (170, 90, 255), "in the way": (255, 150, 0), "twins": (255, 90, 200), "empty": (70, 200, 255), "goal": (255, 0, 0)}


def draw(path, things, W, H, hid, start, goals):
    h, w = W.shape
    k = max(2, min(16, 1800 // max(w, h)))
    up = (H - H.min()) / max(1e-6, float(np.ptp(H)))
    base = np.where(W[..., None], np.array([188, 182, 160]), np.array([66, 62, 70])) * (0.82 + 0.18 * up[..., None])
    base[hid] = np.array([232, 196, 70])
    im = Image.fromarray(base.astype(np.uint8)).resize((w * k, h * k), Image.NEAREST).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    for t in things:
        if t.soft:
            continue
        x0, y0, x1, y1 = t.base
        d.polygon([tuple(v * k for v in t.put(*p)) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], fill=(70, 120, 70, 190) if t.nature else (120, 74, 52, 220))
    for name, (x, y) in marks:
        r = max(3, k)
        d.ellipse([x * k - r, y * k - r, x * k + r, y * k + r], outline=(*INK[name], 255), width=2)
    for n, p, c in [*((n, p, (40, 90, 255)) for n, p in goals.items()), *([("start", start, (0, 160, 60))] if start else [])]:
        x, y = (p[0] + 0.5) * k, (p[1] + 0.5) * k
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(*c, 255))
        d.text((x + 7, y - 6), str(n), fill=(*c, 255))
    key = Image.new("RGB", (im.width, 22), (24, 24, 28))
    q, x = ImageDraw.Draw(key), 6
    for n, c in (("hero hidden", (232, 196, 70)), *((n, INK[n]) for n in dict.fromkeys(m[0] for m in marks))):
        q.rectangle([x, 6, x + 10, 16], fill=c)
        q.text((x + 14, 5), n, fill=(230, 230, 230))
        x += 30 + 7 * len(n)
    out = Image.new("RGB", (im.width, im.height + 22))
    out.paste(im, (0, 0))
    out.paste(key, (0, im.height))
    out.save(path)


def main():
    p = argparse.ArgumentParser(prog="scene.sh")
    p.add_argument("scene")
    p.add_argument("--out")
    p.add_argument("--hero", type=float)
    p.add_argument("--elev", type=float)
    a = p.parse_args()
    out = a.out or os.path.splitext(a.scene)[0] + "-check"
    hero, elev, view, things, W, H, start, goals = (from_glb if a.scene.lower().endswith(".glb") else from_json)(a.scene, a)
    elev = a.elev or elev or 50
    os.makedirs(out, exist_ok=True)
    if not things:
        say("FAIL", "nothing", "nothing stands in this place")
    hid = None
    if W is None:
        say("skip", "ground", 'no "walk" given: ways, hidden hero and empty places are NOT checked')
    elif not W.any():
        say("FAIL", "ground", "there is no ground to walk on")
    else:
        check_ways(W, start, goals)
        check_edge(W)
        check_seat(things, H, hero)
        check_in_the_way(things, W, hero)
        hid = check_hides(things, W, H, hero, elev)
        check_screens(things, W, view or (round(7 * hero), round(5 * hero)))
    check_repeats(things)
    check_doors(things, hero)
    if W is not None:
        draw(os.path.join(out, "map.png"), things, W, H, hid if hid is not None else np.zeros(W.shape, bool), start, goals)
    json.dump({"checks": checks, "look": [{"at": [round(x, 1), round(y, 1)], "for": n} for x, y, n in go_look]}, open(os.path.join(out, "report.json"), "w"), indent=1)
    for c in checks:
        print(f"{c['level']:<5} {c['check']}: {c['text']}")
    if W is not None:
        print(f"LOOK AT: {out}/map.png")
    if go_look:
        print("TAKE A PICTURE IN THE GAME at " + "; ".join(f"{at(x, y)} ({n})" for x, y, n in go_look))
    return 1 if any(c["level"] == "FAIL" for c in checks) else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, OSError, KeyError, ValueError, IndexError, TypeError, struct.error) as e:
        print(f"CHECK COULD NOT RUN: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(2)
