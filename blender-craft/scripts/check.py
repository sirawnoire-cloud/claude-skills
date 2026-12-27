# SPDX-License-Identifier: GPL-2.0-or-later
# blender-craft model check. Runs inside Blender (use check.sh): draws the sheets a reviewer needs and measures the
# faults people complain about. It opens the model, never saves it.
#
#   check.sh MODEL [--out DIR] [--elev 50] [--px 96] [--budget 12000] [--floating-ok REGEX] [--hover]
#            [--ref PICTURE [--ref-yaw 0]] [--prev OLD_MODEL] [--against OTHER_MODEL ...] [--clips REGEX|none] [--front -y]
#            [--stress]  (bend the skeleton to its limits)   [--moves moves.json]  (when each blow lands, how far, what follows)
#            [--weapon REGEX|none] [--color-prop NAME] [--ref-pose CLIP@0.4]   (compare the picture with a moment of a clip, not with the rest pose)
#   check.sh --measure PICTURE            only measure a reference picture (before building)
#
# Exit code: 0 clean or warnings only, 1 at least one FAIL, 2 could not run.
import argparse
import json
import math
import os
import re
import sys
import traceback

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

YAWS = [0, 45, 90, 135, 180, 225, 270, 315]
SIDE = {0: "front", 45: "front-left", 90: "left", 135: "back-left", 180: "back", 225: "back-right", 270: "right", 315: "front-right"}
FRONT = {"-y": 0, "+y": 180, "y": 180, "+x": 90, "x": 90, "-x": 270}
STANDS = re.compile(r"idle|rest|stand|ready|guard|stance", re.I)
RUNS = re.compile(r"run|sprint|jog", re.I)
ARMS_ = re.compile(r"weapon|sword|blade|knife|dagger|axe|mace|hammer|spear|staff|wand|(?<![a-z])bow(?![a-z])|shield|gun", re.I)
HARD = re.compile(r"armou?r|plate|buckle|horn|metal|helm|pauldron|sword|blade|dagger|(?<![a-z])axe|shield", re.I)
LOOPS = re.compile(r"idle|walk|run|rest|loop|fly|swim|hover|ready|stand", re.I)
report = {"checks": [], "sheets": {}}


def say(level, name, text):
    report["checks"].append({"level": level, "check": name, "text": text})


# ---------- pictures ----------
def load_px(path):
    im = bpy.data.images.load(os.path.abspath(path), check_existing=False)
    w, h = im.size
    if not w or not h:
        raise RuntimeError(f"cannot read picture {path}")
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()  # row 0 = top


def save_px(path, a):
    h, w = a.shape[:2]
    im = bpy.data.images.new("sheet", w, h, alpha=True)
    im.pixels.foreach_set(a[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
    bpy.data.images.remove(im)


def grid(rows, gap=6, bg=0.16):
    w = max(sum(c.shape[1] + gap for c in r) + gap for r in rows)
    h = sum(max(c.shape[0] for c in r) + gap for r in rows) + gap
    out = np.ones((h, w, 4), np.float32) * bg
    out[..., 3] = 1
    y = gap
    for r in rows:
        x = gap
        for c in r:
            out[y:y + c.shape[0], x:x + c.shape[1]] = c
            x += c.shape[1] + gap
        y += max(c.shape[0] for c in r) + gap
    return out


def enlarge(a, k):
    return a.repeat(k, 0).repeat(k, 1)


def shrink(mask, h):
    """Mask to height h by area average, so thin things vanish as they do in the game."""
    H, W = mask.shape
    w = max(1, round(W * h / H))
    c = np.pad(mask.astype(np.float64).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    ys, xs = np.linspace(0, H, h + 1).astype(int), np.linspace(0, W, w + 1).astype(int)
    s = c[ys[1:]][:, xs[1:]] - c[ys[:-1]][:, xs[1:]] - c[ys[1:]][:, xs[:-1]] + c[ys[:-1]][:, xs[:-1]]
    area = np.maximum(1, (ys[1:] - ys[:-1])[:, None] * (xs[1:] - xs[:-1])[None])
    return s / area > 0.5


def figure_mask(a):
    """What is figure and what is background in a reference picture: alpha, or the colour round the border."""
    if (a[..., 3] < 0.5).mean() > 0.02:
        return a[..., 3] > 0.5
    rim = np.concatenate([a[0, :, :3], a[-1, :, :3], a[:, 0, :3], a[:, -1, :3]])
    bg = np.median(rim, 0)
    if np.abs(rim - bg).max(1).mean() > 0.12:
        say("WARN", "reference", "the picture has no plain or transparent background: the measured outline is not reliable. Cut the figure out first.")
    return np.abs(a[..., :3] - bg).max(2) > 0.12


def crop(m):
    ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
    if not len(ys):
        return None
    return m[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]


def widths(m, n=20):
    """Width of the outline at n heights (top to bottom), as a share of the whole height."""
    H = m.shape[0]
    out = []
    for i in range(n):
        band = m[int(i * H / n):max(int(i * H / n) + 1, int((i + 1) * H / n))]
        xs = np.where(band.any(0))[0]
        out.append(round(float((xs[-1] - xs[0] + 1) / H), 3) if len(xs) else 0.0)
    return out


def palette(a, m, k=6):
    px = a[m][:, :3]
    if len(px) > 40000:
        px = px[:: len(px) // 40000]
    q = (px * 7.99).astype(int)
    key = q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2]
    got = []
    for v, n in sorted(zip(*np.unique(key, return_counts=True)), key=lambda t: -t[1])[:k]:
        c = np.clip(np.median(px[key == v], 0) * 255, 0, 255).astype(int)
        got.append({"hex": "#%02x%02x%02x" % tuple(int(x) for x in c), "share": round(float(n / len(px)), 3)})
    return got


def overlap(a, b, h=128):
    """How alike two outlines are, 0..1, feet and middle lined up, same height."""
    a, b = crop(a), crop(b)
    if a is None or b is None:
        return 0.0
    a, b = shrink(a, h), shrink(b, h)
    w = max(a.shape[1], b.shape[1]) + 2
    def mid(m):
        o = np.zeros((h, w), bool)
        x = (w - m.shape[1]) // 2
        o[:, x:x + m.shape[1]] = m
        return o
    a, b = mid(a), mid(b)
    return float((a & b).sum() / max(1, (a | b).sum()))


# ---------- the model ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def open_model(path):
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise RuntimeError(f"no such model: {path}")
    ext = os.path.splitext(path)[1].lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False)
    elif ext in (".glb", ".gltf"):
        reset()
        bpy.ops.import_scene.gltf(filepath=path, bone_heuristic="TEMPERANCE")
    elif ext == ".fbx":
        reset()
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        reset()
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise RuntimeError(f"cannot open {ext} (use .blend, .glb, .gltf, .fbx or .obj)")
    shapes = {pb.custom_shape for o in bpy.data.objects if o.type == "ARMATURE" for pb in o.pose.bones if pb.custom_shape}
    here = set(bpy.context.view_layer.objects)
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and o in here and o not in shapes and not o.hide_render and len(o.data.polygons)]


class Geo:
    """All meshes as one list of points and triangles, in the world, plus which loose piece each point is part of."""

    def __init__(self, obs):
        self.obs = obs
        dg = bpy.context.evaluated_depsgraph_get()
        P, T, M, E, start, self.part_name, wrong = [], [], [], [], 0, [], []
        for o in obs:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            n = len(me.vertices)
            co = np.empty(n * 3, np.float32)
            me.vertices.foreach_get("co", co)
            mw = np.array(o.matrix_world)
            P.append(co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3])
            me.calc_loop_triangles()
            t = np.empty(len(me.loop_triangles) * 3, np.int32)
            me.loop_triangles.foreach_get("vertices", t)
            t = t.reshape(-1, 3)
            if np.linalg.det(mw[:3, :3]) < 0:
                wrong.append(o.name)
            T.append(t + start)
            mi = np.empty(len(me.loop_triangles), np.int32)
            me.loop_triangles.foreach_get("material_index", mi)
            names = [s.material.name if s.material else "?" for s in ev.material_slots] or ["none"]
            M += [names[min(i, len(names) - 1)] for i in mi]
            self.part_name.append((start, start + n, o.name))
            start += n
            ev.to_mesh_clear()
        self.P, self.T, self.M, self.mirrored = np.concatenate(P), np.concatenate(T), np.array(M), wrong

    def moved(self):
        """Only the points again, after the pose changed."""
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for o in self.obs:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            co = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", co)
            mw = np.array(o.matrix_world)
            out.append(co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3])
            ev.to_mesh_clear()
        return np.concatenate(out)


def weld(P, T, size):
    """glTF splits points at hard edges and colour borders; join them again or every face is a loose piece."""
    key = np.round(P / (size * 2e-5)).astype(np.int64)
    _, back = np.unique(key, axis=0, return_inverse=True)
    return back.reshape(-1)[T]


def pieces(T, n):
    """Loose pieces: a label per triangle."""
    lab = np.arange(n)
    while True:
        low = lab[T].min(1)
        new = lab.copy()
        for c in range(3):
            np.minimum.at(new, T[:, c], low)
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    _, out = np.unique(lab[T[:, 0]], return_inverse=True)
    return out.reshape(-1)


def tree(P, T):
    return BVHTree.FromPolygons(P.tolist(), T.tolist(), all_triangles=True)


RAYS = [Vector(v).normalized() for v in ((0.31, 0.17, 0.93), (-0.83, 0.42, 0.36), (0.22, -0.91, -0.35))]


def inside(tr, p, step):
    """Is a point inside a closed piece? Counted by crossings, two of three rays: the nearest face alone lies on thin leaves."""
    p, votes = Vector(p), 0
    for d in RAYS:
        o, n = p, 0
        while n < 64:
            hit = tr.ray_cast(o, d)
            if hit[0] is None:
                break
            n += 1
            o = hit[0] + d * step
        votes += n % 2
    return votes >= 2


def near(where, name):
    return f"{name} near ({where[0]:.2f}, {where[1]:.2f}, {where[2]:.2f})"


def check_mesh(g, a):
    P, T = g.P, g.T
    lo, hi = P.min(0), P.max(0)
    size = float((hi - lo).max())
    height = float(hi[2] - lo[2])
    report["size"] = {"width": round(float(hi[0] - lo[0]), 3), "depth": round(float(hi[1] - lo[1]), 3), "height": round(height, 3),
                      "triangles": int(len(T)), "materials": len(set(g.M)), "objects": len(g.obs)}
    if a.budget:
        say("FAIL" if len(T) > a.budget * 1.25 else "WARN" if len(T) > a.budget else "ok", "triangles", f"{len(T)} of {a.budget}")
    if not a.hover:
        off = float(lo[2]) / size
        say("ok" if abs(off) < 0.02 else "WARN", "ground", f"lowest point at z = {lo[2]:.3f} ({off:+.1%} of the size)" + ("" if abs(off) < 0.02 else ": it floats or is sunk; put the origin at the feet or base (or pass --hover)"))
    mid = np.abs((lo + hi) / 2)[:2] / size
    if mid.max() > 0.25:
        say("WARN", "origin", f"the model stands {mid.max():.0%} of its size away from the origin: it will turn round a point outside itself")
    bad = [o.name for o in g.obs if any(abs(s - 1) > 1e-3 for s in o.matrix_world.to_scale())]
    if g.mirrored:
        say("FAIL", "scale", f"negative scale on {', '.join(g.mirrored[:5])}: faces turn inside out in the game. Apply the transforms.")
    elif bad:
        say("WARN", "scale", f"scale is not applied on {', '.join(bad[:5])}")

    W = weld(P, T, size)
    live = (W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 0] != W[:, 2])
    if (~live).sum() > len(T) * 0.01:
        say("WARN", "empty faces", f"{int((~live).sum())} triangles have no area")
    T, W, mats = T[live], W[live], g.M[live]
    lab = pieces(W, int(W.max()) + 1)
    n = int(lab.max()) + 1
    tri = P[T]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    parea = np.bincount(lab, area, n)
    order = np.argsort(-parea)
    report["pieces"] = n

    def name_of(k):
        i = int(np.argmax(lab == k))
        v = T[i, 0]
        ob = next(nm for s, e, nm in g.part_name if s <= v < e)
        return near(tri[lab == k].reshape(-1, 3).mean(0), f"{ob}/{mats[i]}")

    # closed pieces turned inside out
    edges = np.sort(np.concatenate([W[:, [0, 1]], W[:, [1, 2]], W[:, [2, 0]]]), axis=1).astype(np.int64)
    ek = edges[:, 0] * (int(W.max()) + 1) + edges[:, 1]
    _, inv, cnt = np.unique(ek, return_inverse=True, return_counts=True)
    open_edge = cnt[inv.reshape(-1)] == 1
    opened = np.bincount(np.tile(lab, 3)[open_edge], minlength=n)
    c = np.stack([np.bincount(lab, tri.mean(1)[:, i] * area, n) / np.maximum(parea, 1e-12) for i in range(3)], 1)
    q = tri - c[lab][:, None]
    vol = np.bincount(lab, np.einsum("ij,ij->i", q[:, 0], np.cross(q[:, 1], q[:, 2])) / 6, n)
    out = [k for k in order if opened[k] == 0 and vol[k] < 0 and parea[k] > parea.sum() * 2e-4]
    if out:
        say("FAIL", "inside out", f"{len(out)} closed pieces have their faces turned inward: " + "; ".join(name_of(k) for k in out[:4]))
    else:
        say("ok", "inside out", "no closed piece is turned inward")
    report["open_pieces"] = int((opened > 0).sum())

    # painted on: one skin that changes colour with no step, hem or thickness between
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-20)[:, None]
    m = len(T)
    eo = np.argsort(ek, kind="stable")
    k0 = np.where(ek[eo][1:] == ek[eo][:-1])[0]
    e0, e1 = eo[k0], eo[k0 + 1]
    f0, f1 = e0 % m, e1 % m
    _, mid_ = np.unique(mats, return_inverse=True)
    names = np.unique(mats)
    flat = (mid_[f0] != mid_[f1]) & (np.einsum("ij,ij->i", nrm[f0], nrm[f1]) > math.cos(math.radians(28)))
    corner = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    ln = np.linalg.norm(P[corner[:, 0]] - P[corner[:, 1]], axis=1)
    seam = {}
    for a0, b0, x in zip(f0[flat], f1[flat], ln[e0[flat]]):
        key = (int(lab[a0]), *sorted((int(mid_[a0]), int(mid_[b0]))))
        seam[key] = seam.get(key, 0) + float(x)
    ahead = {"-y": (0, -1), "+y": (0, 1), "y": (0, 1), "+x": (1, 0), "x": (1, 0), "-x": (-1, 0)}[a.front]
    face = nrm[:, 0] * ahead[0] + nrm[:, 1] * ahead[1]
    painted = []
    for (k, x, y), length in seam.items():
        ax, ay = (area[(lab == k) & (mid_ == c)] for c in (x, y))
        small = x if ax.sum() < ay.sum() else y
        share = min(ax.sum(), ay.sum()) / area.sum()
        if length < size * 0.15 or share < 0.012:
            continue
        if min(ax.sum(), ay.sum()) / length < size * 0.03:
            continue  # a narrow band: a hem or a trim
        if all(re.search(r"skin|face|hair|scalp|ear|eye|mouth|belly|fur|hide", str(names[c]), re.I) for c in (x, y)):
            continue  # colours of a body
        sel = (lab == k) & (mid_ == small)
        front = area[sel & (face > 0)].sum() / area[sel].sum()
        painted.append((share, f"{names[small]} is only colour on the same skin as {names[y if small == x else x]}" + (", and on the FRONT ONLY" if front > 0.9 else "") + f" ({near(tri[sel].reshape(-1, 3).mean(0), 'seen')})"))
    if painted:
        painted.sort(key=lambda t: -t[0])
        say("WARN", "painted on", f"{len(painted)} places: " + "; ".join(t[1] for t in painted[:5]) + ". Clothes and armour must be pieces of their own, with thickness and a hem, all the way round; markings of a skin or a face may stay.")
    elif any(m_.node_tree and any(nd.type in ("TEX_IMAGE", "VERTEX_COLOR") for nd in m_.node_tree.nodes) for m_ in bpy.data.materials):
        say("skip", "painted on", "colours come from a picture or from the points, which this check cannot read: look yourself for clothes that are only colour")
    else:
        say("ok", "painted on", "every colour has a piece of its own")

    # floating: a piece that touches nothing
    if 1 < n <= 1500:
        pts = {k: np.unique(T[lab == k]) for k in range(n)}
        box = np.array([[P[pts[k]].min(0), P[pts[k]].max(0)] for k in range(n)])
        trees, link, tol = {}, list(range(n)), size * 0.004

        def root(i):
            while link[i] != i:
                link[i] = link[link[i]]
                i = link[i]
            return i

        def tr(k):
            if k not in trees:
                trees[k] = tree(P, T[lab == k])
            return trees[k]

        def touch(i, j):
            if tr(i).overlap(tr(j)):
                return True
            s, b = (i, j) if len(pts[i]) < len(pts[j]) else (j, i)
            v = P[pts[s]]
            v = v[:: max(1, len(v) // 200)]
            if any(tr(b).find_nearest(Vector(p), tol)[0] is not None for p in v):
                return True
            return opened[b] == 0 and inside(tr(b), v[0], size * 1e-5)  # wholly inside the other one

        for i in order:
            for j in np.where(((box[:, 0] <= box[i, 1] + tol) & (box[:, 1] >= box[i, 0] - tol)).all(1))[0]:
                if j != i and root(i) != root(int(j)) and touch(int(i), int(j)):
                    link[root(int(j))] = root(int(i))
        groups = {}
        for k in range(n):
            groups.setdefault(root(k), []).append(k)
        body = max(groups.values(), key=lambda ks: parea[ks].sum())
        ok = re.compile(a.floating_ok, re.I) if a.floating_ok else None
        loose = [ks for ks in groups.values() if ks is not body and not (ok and ok.search(name_of(ks[0])))]
        if loose:
            loose.sort(key=lambda ks: -parea[ks].sum())
            say("FAIL", "floating", f"{len(loose)} groups of pieces touch nothing: " + "; ".join(name_of(ks[0]) for ks in loose[:6]) + ". Seat them, or name them in --floating-ok if they are meant to hover.")
        else:
            say("ok", "floating", f"all {n} pieces hold on to the body")

        # buried: paid for, never seen
        big = [k for k in order[:60] if opened[k] == 0]
        hid = []
        for k in range(n):
            if parea[k] < parea.sum() * 5e-4:
                continue
            v = P[pts[k]]
            v = v[:: max(1, len(v) // 40)]
            for b in big:
                if b == k or not ((box[b, 0] <= box[k, 0]) & (box[b, 1] >= box[k, 1])).all():
                    continue
                if all(inside(tr(b), p, size * 1e-5) for p in v):
                    hid.append(k)
                    break
        if hid:
            say("WARN", "buried", f"{len(hid)} pieces lie completely inside another one and are never seen: " + "; ".join(name_of(k) for k in hid[:5]))
    elif n > 1500:
        say("skip", "floating", f"{n} loose pieces, too many to compare; look at the sheets")
    return size


# ---------- looking ----------
def colours(prop):
    """The plain view shows a material's viewport colour, which files leave grey. Take the real one: the shader's base
    colour, or a custom property the game reads (--color-prop; of a list of steps the middle one)."""
    def rgb(v):
        if isinstance(v, str):
            v = int(v.lstrip("#"), 16)
        if isinstance(v, (int, float)):
            v = int(v)
            return [(v >> 16 & 255) / 255, (v >> 8 & 255) / 255, (v & 255) / 255]
        return [float(x) for x in v][:3]
    lin = lambda c: [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    for m in bpy.data.materials:
        try:
            if prop and prop in m:
                v = m[prop]
                if not isinstance(v, (str, int, float)):
                    v = list(v)
                    v = v if len(v) == 3 and max(v) <= 1 else v[len(v) // 2]
                m.diffuse_color = (*lin(rgb(v)), 1)
                continue
            node = next((n for n in (m.node_tree.nodes if m.node_tree else []) if n.type == "BSDF_PRINCIPLED"), None)
            if node and not node.inputs["Base Color"].is_linked:
                m.diffuse_color = node.inputs["Base Color"].default_value
        except Exception as e:
            say("WARN", "colours", f"could not read the colour of {m.name}: {e}")


class Camera:
    def __init__(self, prop=""):
        colours(prop)
        sc = bpy.context.scene
        for o in list(sc.objects):  # nothing of the file's own lights or helpers in the picture
            if o.type in ("CAMERA", "LIGHT", "EMPTY", "CURVE", "FONT"):
                o.hide_render = True
        cam = bpy.data.cameras.new("bc_cam")
        cam.type = "ORTHO"
        self.ob = bpy.data.objects.new("bc_cam", cam)
        sc.collection.objects.link(self.ob)
        sc.camera = self.ob
        sc.render.engine = "BLENDER_WORKBENCH"
        sc.render.film_transparent = True
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA"
        sc.render.resolution_percentage = 100
        sc.render.use_compositing = sc.render.use_sequencer = False
        sc.view_settings.view_transform = "Standard"
        sc.render.stamp_font_size = 15
        sc.render.stamp_background = (0, 0, 0, 0.75)
        for k in ("date", "time", "render_time", "frame", "scene", "camera", "filename", "memory", "hostname", "frame_range", "lens", "marker", "sequencer_strip"):
            if hasattr(sc.render, f"use_stamp_{k}"):
                setattr(sc.render, f"use_stamp_{k}", False)
        sc.render.use_stamp_note = True
        sh = sc.display.shading
        has = lambda kind: any(m.node_tree and any(n.type == kind for n in m.node_tree.nodes) for m in bpy.data.materials)
        sh.light, sh.color_type = "STUDIO", "TEXTURE" if has("TEX_IMAGE") else "VERTEX" if has("VERTEX_COLOR") else "MATERIAL"
        sh.show_cavity, sh.cavity_type = True, "BOTH"
        self.shading = sh
        self.tmp = os.path.join(bpy.app.tempdir, "bc_shot.png")

    def frame(self, P):
        lo, hi = P.min(0), P.max(0)
        self.mid = Vector((lo + hi) / 2)
        self.r = float(np.linalg.norm(P - (lo + hi) / 2, axis=1).max())

    def shot(self, yaw, elev, res, note=None, scale=None):
        sc = bpy.context.scene
        y, e = math.radians(yaw), math.radians(elev)
        d = Vector((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e)))
        self.ob.location = self.mid + d * self.r * 4
        self.ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        self.ob.data.ortho_scale = (scale or self.r * 2) * 1.04
        self.ob.data.clip_start, self.ob.data.clip_end = self.r * 0.05, self.r * 10
        sc.render.resolution_x = sc.render.resolution_y = res
        sc.render.use_stamp = bool(note)
        sc.render.stamp_note_text = note or ""
        sc.render.filepath = self.tmp
        bpy.ops.render.render(write_still=True)
        return load_px(self.tmp)


def on(a, bg=0.36):
    out = a.copy()
    al = a[..., 3:4]
    out[..., :3] = a[..., :3] * al + bg * (1 - al)
    out[..., 3] = 1
    return out


def busy(a):
    """How much there is to see inside the outline: the share of points where the picture changes."""
    m = a[..., 3] > 0.5
    g = a[..., :3].mean(2)
    e = np.zeros_like(m)
    e[1:-1, 1:-1] = (np.abs(g[1:-1, 2:] - g[1:-1, :-2]) + np.abs(g[2:, 1:-1] - g[:-2, 1:-1]) > 0.10)
    core = m.copy()
    for _ in range(3):
        core[1:-1, 1:-1] &= core[2:, 1:-1] & core[:-2, 1:-1] & core[1:-1, 2:] & core[1:-1, :-2]
    return float((e & core).sum() / max(1, core.sum()))


def outlines(cam, front, elev, res=256):
    return {y: cam.shot(y + front, elev, res)[..., 3] > 0.5 for y in YAWS}


def sheets(g, a, cam, out):
    fr = FRONT[a.front]
    res = 480
    rows = []
    looks = {}
    for e, tag in ((a.elev, "game camera"), (8, "eye level")):
        cells = []
        for y in YAWS:
            img = cam.shot(y + fr, e, res, f"{SIDE[y]} | {tag} {e:g} deg")
            cells.append(on(img))
            if e == a.elev:
                looks[y] = cam.shot(y + fr, e, res)
        rows += [cells[:4], cells[4:]]
    save_px(os.path.join(out, "turn.png"), grid(rows))
    report["sheets"]["turn"] = "turn.png"

    f, b = busy(looks[0]), busy(looks[180])
    report["detail"] = {SIDE[y]: round(busy(looks[y]), 3) for y in YAWS}
    if f > 0.01 and b < f * 0.45:
        say("WARN", "plain back", f"the back shows {b / f:.0%} of the detail of the front; in most games the player sees the back half of the time")
    else:
        say("ok", "plain back", f"back has {b / max(f, 1e-6):.0%} of the front's detail")

    # black shapes at the size of the game
    big, small = [], []
    masks = {y: looks[y][..., 3] > 0.5 for y in YAWS}
    for y in YAWS:
        m = crop(masks[y])
        s = shrink(m, a.px)
        cell = np.zeros((a.px + 8, int(a.px * 1.9) + 8), bool)
        s = s[:, :cell.shape[1] - 8]
        x = (cell.shape[1] - s.shape[1]) // 2
        cell[4:4 + s.shape[0], x:x + s.shape[1]] = s
        pic = np.ones((*cell.shape, 4), np.float32)
        pic[cell, :3] = 0
        small.append(pic)
        big.append(enlarge(pic, 3))
    tiny = [on(cam.shot(y + fr, a.elev, max(24, round(a.px * 1.25)))) for y in YAWS]
    grey = [t.copy() for t in tiny]
    for t in grey:
        t[..., :3] = t[..., :3].mean(2, keepdims=True)
    save_px(os.path.join(out, "shape.png"), grid([small, big[:4], big[4:], [enlarge(t, 2) for t in tiny], [enlarge(t, 2) for t in grey]], bg=0.75))
    report["sheets"]["shape"] = "shape.png (black, then coloured and grey, all at the size of the game)"
    return masks


def play(arm, act, t):
    """Put the skeleton into a clip at a moment 0..1."""
    if not arm.animation_data:
        arm.animation_data_create()
    ad = arm.animation_data
    ad.use_nla = False
    for tr in ad.nla_tracks:
        tr.mute = True
    ad.action = act
    if getattr(act, "slots", None) and len(act.slots):
        try:
            ad.action_slot = act.slots[0]
        except Exception:
            pass
    arm.data.pose_position = "POSE"
    f0, f1 = act.frame_range
    f = f0 + (f1 - f0) * t
    bpy.context.scene.frame_set(int(f), subframe=f - int(f))


def pose_ref(g, a, cam, out):
    name, _, t = a.ref_pose.partition("@")
    arms = [m.object for o in g.obs for m in o.modifiers if m.type == "ARMATURE" and m.object]
    act = next((x for x in actions_of(arms[0]) if x.name.lower() == name.lower()), None) if arms else None
    if not act:
        raise RuntimeError(f"no clip called {name}; there are: {', '.join(x.name for x in actions_of(arms[0])) if arms else 'none'}")
    play(arms[0], act, float(t or 0.5))
    keep = cam.mid.copy(), cam.r
    cam.frame(g.moved())
    compare_ref(a, cam, out)
    cam.mid, cam.r = keep
    arms[0].animation_data.action = None
    rest_pose()


def hull(p):
    p = sorted(set(map(tuple, np.round(p, 5))))
    if len(p) < 3:
        return p
    def half(q):
        h = []
        for c in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (c[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (c[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(c)
        return h[:-1]
    return half(p) + half(p[::-1])


def off_feet(P, T, size):
    """How far the middle of the weight lies outside the ground the figure stands on, as a share of its size (0 = it stands)."""
    tri = P[T]
    ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    c = (tri.mean(1) * ar[:, None]).sum(0)[:2] / ar.sum()
    h = hull(P[P[:, 2] < P[:, 2].min() + size * 0.03][:, :2])
    if len(h) < 3:
        return float(min(np.linalg.norm(c - np.array(q)) for q in h) / size)
    out_, near_ = False, 9e9
    for u, v in zip(h, h[1:] + h[:1]):
        u, v = np.array(u), np.array(v)
        e = v - u
        out_ |= e[0] * (c[1] - u[1]) - e[1] * (c[0] - u[0]) < 0
        near_ = min(near_, float(np.linalg.norm(u + e * np.clip(np.dot(c - u, e) / max(1e-12, np.dot(e, e)), 0, 1) - c)))
    return near_ / size if out_ else 0.0


def compare_ref(a, cam, out):
    pic = load_px(a.ref)
    rm = crop(figure_mask(pic))
    if rm is None:
        raise RuntimeError("found no figure in the reference picture")
    img = cam.shot(a.ref_yaw + FRONT[a.front], 0, 768)
    mm = crop(img[..., 3] > 0.5)
    w0, w1 = widths(rm), widths(mm)
    iou = overlap(rm, mm)
    rows = [{"height": f"{100 - i * 5}-{95 - i * 5}%", "reference": x, "model": y, "off": round(y - x, 3)} for i, (x, y) in enumerate(zip(w0, w1))]
    worst = sorted(rows, key=lambda r: -abs(r["off"]))[:4]
    report["reference"] = {"outline_match": round(iou, 3), "aspect_reference": round(rm.shape[1] / rm.shape[0], 3), "aspect_model": round(mm.shape[1] / mm.shape[0], 3), "widths": rows, "palette": palette(pic, figure_mask(pic))}
    say("ok" if iou >= 0.85 else "WARN" if iou >= 0.7 else "FAIL", "reference", f"outline matches {iou:.0%}; furthest off (width as a share of the height): " + ", ".join(f"{r['height']} of the height {r['off']:+.2f}" for r in worst))
    H = 512
    def fit(x, bg):
        ys, xs = np.linspace(0, x.shape[0] - 1, H).astype(int), np.linspace(0, x.shape[1] - 1, max(1, round(x.shape[1] * H / x.shape[0]))).astype(int)
        return x[ys][:, xs]
    def box(x, m):
        ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
        return x[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    A, B = fit(rm, 0), fit(mm, 0)
    w = max(A.shape[1], B.shape[1])
    def mid(m):
        o = np.zeros((H, w), bool)
        x = (w - m.shape[1]) // 2
        o[:, x:x + m.shape[1]] = m
        return o
    A, B = mid(A), mid(B)
    o = np.ones((H, w, 4), np.float32) * 0.95
    o[A & B, :3] = 0.35
    o[A & ~B, :3] = (0.2, 0.45, 1.0)
    o[B & ~A, :3] = (1.0, 0.3, 0.2)
    save_px(os.path.join(out, "reference.png"), grid([[fit(box(on(pic), figure_mask(pic)), 0), fit(box(on(img), img[..., 3] > 0.5), 0), o]]))
    report["sheets"]["reference"] = "reference.png (reference | model | outline: grey = both, blue = missing in the model, red = too much)"


# ---------- movement ----------
def actions_of(arm):
    have = {b.name for b in arm.data.bones}
    got = []
    for act in bpy.data.actions:
        paths = set()
        for layer in getattr(act, "layers", []):
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    paths |= {fc.data_path for fc in bag.fcurves}
        if not paths and hasattr(act, "fcurves"):
            paths = {fc.data_path for fc in act.fcurves}
        if any(m and m.group(1) in have for m in (re.match(r'pose\.bones\["(.+?)"\]', p) for p in paths)):
            got.append(act)
    return got


def seek(act, t):
    f0, f1 = act.frame_range
    f = f0 + (f1 - f0) * t
    bpy.context.scene.frame_set(int(f), subframe=f - int(f))


def moments(frames, looped):
    """Five moments worth looking at. A blow is over between two evenly spaced pictures, so take the fastest one and the furthest pose."""
    n = len(frames) - 1
    if looped:
        return [round(n * x) for x in (0, 0.2, 0.4, 0.6, 0.8)]
    go = [float(np.linalg.norm(y - x, axis=1).mean()) for x, y in zip(frames, frames[1:])]
    far = [float(np.linalg.norm(x - frames[0], axis=1).mean()) for x in frames]
    got = {0, n, int(np.argmax(go)) + 1, int(np.argmax(far))}
    while len(got) < 5:
        p = sorted(got)
        i = max(range(len(p) - 1), key=lambda i: p[i + 1] - p[i])
        got.add((p[i] + p[i + 1]) // 2)
    return sorted(got)


def limbs(arm):
    """The two hands and the two feet, by the names skeletons usually have."""
    def pair(words):
        got = {}
        for b in arm.data.bones:
            m = re.search(r"(?:^|[^a-z])(l|r|left|right)(?:$|[^a-z])|(left|right)", b.name, re.I)
            if m and re.search(words, b.name, re.I) and not re.search(r"ik|pole|target|ctrl|twist|finger|thumb|index|middle|ring|pinky|toe|slot", b.name, re.I):
                got.setdefault((m.group(1) or m.group(2))[0].lower(), b.name)
        return (got["l"], got["r"]) if len(got) == 2 else None
    return pair("hand|wrist"), pair("foot|ankle")


def limb_places(arm, hands, feet):
    if not (hands and feet):
        return None
    at = lambda n: np.array(arm.matrix_world @ arm.pose.bones[n].head)
    return [at(n) for n in (*hands, *feet)]


def frozen_arms(limb, size):
    """On a run the arms answer the legs. Held still, or spread like wings, they look like a doll on moving legs."""
    if not limb or limb[0] is None:
        return None
    x = np.array(limb)
    x = x - x.mean(1, keepdims=True)
    reach = lambda q: float(np.linalg.norm(q.max(0) - q.min(0)))
    hand, foot = max(reach(x[:, 0]), reach(x[:, 1])), max(reach(x[:, 2]), reach(x[:, 3]))
    if foot < size * 0.1 or hand > foot * 0.35:
        return None
    return f"the feet travel {foot / size:.0%} of the size, the hands only {hand / size:.0%}: frozen arms (right only if both hands hold one thing)"


# ---------- skeleton ----------
def bone_like(arm, words, side=None):
    """The first bone (nearest the root) whose name fits, left or right by name."""
    for b in arm.data.bones:
        if not re.search(words, b.name, re.I) or re.search(r"ik|pole|target|ctrl|twist|roll", b.name, re.I):
            continue
        m = re.search(r"(?:^|[^a-z])(l|r|left|right)(?:$|[^a-z])|(left|right)", b.name, re.I)
        if side is None or (m and (m.group(1) or m.group(2))[0].lower() == side):
            return b.name
    return None


def check_bones(g, arm):
    """Faults of the skeleton itself, before anything moves."""
    bones = [b for b in arm.data.bones if b.name != "neutral_bone"]
    names = {b.name for b in bones}
    swap = {"l": "r", "r": "l", "left": "right", "right": "left"}
    def other(n):
        def turn(m):
            w = swap[m.group(0).lower()]
            return w.upper() if m.group(0).isupper() else w.capitalize() if m.group(0)[0].isupper() else w
        return re.sub(r"(?<![A-Za-z])(left|right|l|r)(?![A-Za-z])|left|right", turn, n, count=1, flags=re.I)
    alone = [n for n in sorted(names) if other(n) != n and other(n) not in names]
    roots = [b.name for b in bones if not b.parent]
    many, bend = 0, {}
    for o in g.obs:
        if not any(m.type == "ARMATURE" for m in o.modifiers):
            continue
        vg = [v.name for v in o.vertex_groups]
        me = o.data
        hard = np.zeros(len(me.vertices), bool)
        if HARD.search(o.name) and len({x.group for v in me.vertices for x in v.groups if x.weight > 0.5}) <= 3:
            hard[:] = True
        else:
            idx = {i for i, m in enumerate(me.materials) if m and HARD.search(m.name)}
            for p in me.polygons:
                if p.material_index in idx:
                    hard[list(p.vertices)] = True
        for v in me.vertices:
            w = [x.weight for x in v.groups if x.weight > 0.01 and x.group < len(vg) and vg[x.group] in names]
            many += len(w) > 4
            if hard[v.index] and len(w) > 1 and max(w) < 0.9 * sum(w):
                bend[o.name] = bend.get(o.name, 0) + 1
    report["skeleton"] = {"bones": len(bones), "roots": roots, "without_partner": alone}
    bad = []
    if len(roots) > 1:
        bad.append(f"{len(roots)} bones have no parent ({', '.join(roots[:4])}): moving the figure leaves some behind; hang all on one root")
    if alone:
        bad.append(f"left and right do not match: {', '.join(alone[:5])} has no partner")
    if many:
        bad.append(f"{many} points follow more than 4 bones: most games keep 4 and drop the rest, the skin will differ from Blender")
    say("WARN" if bad else "ok", "skeleton", "; ".join(bad) if bad else f"{len(bones)} bones, one root")
    if bend:
        say("WARN", "hard parts", "metal and horn must follow one bone, these bend like rubber: " + ", ".join(f"{k} ({n} points)" for k, n in sorted(bend.items(), key=lambda x: -x[1])[:5]))


def turn_bone(arm, name, q):
    """Turn a bone round its own head by a turn given in the world."""
    pb = arm.pose.bones[name]
    inv = arm.matrix_world.to_quaternion().inverted()
    m = pb.matrix.copy()
    at = m.translation.copy()
    r = (inv @ q @ inv.inverted()).to_matrix().to_4x4()
    pb.matrix = Matrix.Translation(at) @ r @ Matrix.Translation(-at) @ m
    bpy.context.view_layer.update()


def aim_bone(arm, name, tip, to):
    """Turn a bone so that the joint below it lies in direction `to`."""
    p = arm.pose.bones
    d = arm.matrix_world.to_3x3() @ ((p[tip].head if tip else p[name].tail) - p[name].head)
    turn_bone(arm, name, d.rotation_difference(Vector(to)))


def stress(g, a, arm, cam, out, size):
    """Five poses that no clip should need, but every good skeleton survives."""
    find = lambda *w: {s: next((b for b in (bone_like(arm, x, s) for x in w) if b), None) for s in "lr"}
    up, low, hand = find(r"upper.?arm", r"^(?!.*(fore|lower)).*arm"), find(r"fore|lower.?arm|elbow"), find(r"hand|wrist")
    shin, foot = find(r"shin|calf|lower.?leg|knee", r"^(?!.*up).*leg"), find(r"foot|ankle")
    thigh = find(r"thigh|up.?leg|upper.?leg", r"leg", r"hip")
    if any(thigh[s] == shin[s] for s in "lr"):
        thigh = dict.fromkeys("lr")
    spine = [b.name for b in arm.data.bones if re.search(r"spine|chest|torso|abdomen|^body$", b.name, re.I) and not re.search(r"ik|ctrl", b.name, re.I)]
    fr = {"-y": (0, -1, 0), "+y": (0, 1, 0), "y": (0, 1, 0), "+x": (1, 0, 0), "x": (1, 0, 0), "-x": (-1, 0, 0)}[a.front]
    F, Z = Vector(fr), Vector((0, 0, 1))
    Lft = Z.cross(F)  # the figure's own left
    side = {"l": Lft, "r": -Lft}
    from mathutils import Quaternion
    def arms(to):
        for s in "lr":
            aim_bone(arm, up[s], low[s], to(s))
            aim_bone(arm, low[s], hand[s], to(s))
    def curl(axis, deg):
        for n in spine:
            turn_bone(arm, n, Quaternion(axis, math.radians(deg / len(spine))))
    def sit():
        for s in "lr":
            aim_bone(arm, thigh[s], shin[s], F + side[s] * 0.15)
            aim_bone(arm, shin[s], foot[s], -Z)
    def crossed():
        for s in "lr":
            aim_bone(arm, up[s], low[s], F - Z * 0.35 + side[s] * 0.25)
            aim_bone(arm, low[s], hand[s], F * 0.5 - side[s])
    have_arms = all(up.values()) and all(low.values())
    have_legs = all(thigh.values()) and all(shin.values())
    todo = [("arms up", have_arms, lambda: arms(lambda s: Z + side[s] * 0.1)), ("arms crossed", have_arms, crossed),
            ("deep bow", bool(spine), lambda: curl(Z.cross(F), 75)), ("sitting", have_legs, sit), ("twist", bool(spine), lambda: curl(Z, 60))]
    if not any(t[1] for t in todo):
        say("skip", "extreme poses", "bone names say nothing about arms, legs or spine: bend it by hand and look")
        return
    arm.data.pose_position = "POSE"
    if arm.animation_data:
        arm.animation_data.action = None
        arm.animation_data.use_nla = False
    E = np.unique(np.sort(np.concatenate([g.T[:, [0, 1]], g.T[:, [1, 2]], g.T[:, [2, 0]]]), axis=1), axis=0)
    def clear():
        for pb in arm.pose.bones:
            pb.matrix_basis = Matrix()
        bpy.context.view_layer.update()
    clear()
    rest = g.moved()
    L0 = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1)
    rows, bad, left = [], [], [t[0] for t in todo if not t[1]]
    for name, can, do in todo:
        if not can:
            continue
        clear()
        do()
        P = g.moved()
        L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
        k = (L > L0 * 2.5) & (L - L0 > size * 0.04)
        if k.sum() > 3:
            i = int(np.argmax(np.where(k, L - L0, 0)))
            bad.append(f"{name}: {int(k.sum())} edges pulled long ({near(rest[E[i, 0]], g.M[np.argmax((g.T == E[i, 0]).any(1))])})")
        rows.append([on(cam_at(cam, P, y + FRONT[a.front], 12, f"{name} | {w}")) for y, w in ((0, "front"), (45, "front-left"), (90, "left"), (180, "back"))])
    clear()
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    save_px(os.path.join(out, "stress.png"), grid(rows))
    report["sheets"]["stress"] = "stress.png (the skeleton at its limits: look at shoulders, elbows, hips, belly)"
    more = f" (not tried, bones not found: {', '.join(left)})" if left else ""
    say("WARN" if bad else "ok", "extreme poses", ("skin tears: " + "; ".join(bad) if bad else f"nothing tears in {len(rows)} poses; look at the sheet for thin elbows and flat shoulders") + more)


def check_hair(g, bone, names):
    """Hair must grow out of the head. Modelled on a bigger egg, its lower edge stands off all round: it looks like a lid, and the head too tall."""
    of_head = [i for n, i in names.items() if re.search(r"head|skull", n, re.I)]
    hairy = lambda n: re.search(r"hair", str(n), re.I) and not re.search(r"hat|helm", str(n), re.I)
    tuft = np.array([bool(re.search(r"hair", str(m), re.I)) for m in g.M])
    owner = np.zeros(len(g.P), int)
    for i, (s, e, _) in enumerate(g.part_name):
        owner[s:e] = i
    first = owner[g.T[:, 0]]
    named = np.array([bool(re.search(r"hair", n, re.I)) for *_, n in g.part_name])
    skin = np.array([bool(re.search(r"skin|face|scalp|head", str(m), re.I)) for m in g.M])
    skull = np.isin(bone[g.T], of_head).all(1) & ~tuft & ~named[first] & skin
    if not of_head or skull.sum() < 20:
        return
    sp = g.P[np.unique(g.T[skull])]
    lo, hi = sp.min(0), sp.max(0)
    wide, tall = float(hi[0] - lo[0]), float(hi[2] - lo[2])
    mid = (lo + hi) / 2
    sk = tree(g.P, g.T[skull])
    got, bad = {}, []
    for i, (_, _, n) in enumerate(g.part_name):
        sel = (first == i) & (tuft | named[first])
        if sel.sum() < 20 or (named[i] and not hairy(n)):
            continue
        tr = tree(g.P, g.T[sel])
        rim = []
        for k in range(36):  # round the head: the lowest place that hair still covers, and how far off the skin it hangs there
            d = Vector((math.sin(k * math.pi / 18), -math.cos(k * math.pi / 18), 0))
            for z in np.linspace(lo[2] + tall * 0.3, hi[2] - tall * 0.1, 24):
                o = Vector((mid[0], mid[1], z))
                a_, b_ = sk.ray_cast(o + d * wide * 3, -d), tr.ray_cast(o + d * wide * 3, -d)
                if a_[0] is None or b_[0] is None or b_[3] > a_[3]:
                    continue
                inner = tr.ray_cast(a_[0] + d * wide * 1e-3, d)  # the side of the hair that faces the skin
                rim.append(inner[3] / wide if inner[0] is not None else 0.0)
                break
        if len(rim) < 9:
            continue
        top = float(g.P[np.unique(g.T[sel])][:, 2].max() - hi[2]) / tall
        got[n] = {"edge_off_skin": round(float(np.median(rim)), 3), "above_skull": round(top, 3)}
        if np.median(rim) > 0.05:
            bad.append(f"{n}: its lower edge stands {np.median(rim):.0%} of the head's width off the skin")
        elif top > 0.3:
            bad.append(f"{n}: rises {top:.0%} of the head's height above the skull")
    if got:
        report["hair"] = got
        say("WARN" if bad else "ok", "hair", f"{len(bad)} of {len(got)} sit like a lid: " + "; ".join(bad[:10]) if bad else f"{len(got)} sit on the head")


# ---------- fighting ----------
def held_things(g, bone, bname, a):
    """Points of each weapon, one group for each thing."""
    if a.weapon == "none":
        return {}
    word = re.compile(a.weapon, re.I) if a.weapon else ARMS_
    fits = np.zeros(len(g.P), bool)
    of = np.zeros(len(g.P), int)
    for i, (s, e, n) in enumerate(g.part_name):
        of[s:e] = i
        # a whole figure may be called after its weapon ("hero-sword"): then its name says nothing about its parts
        fits[s:e] = bool(word.search(n)) and len(set(bone[s:e])) <= 3
    mats = {m for m in set(g.M) if word.search(str(m))}
    if mats:
        fits[np.unique(g.T[np.isin(g.M, list(mats))])] = True
    for i, n in bname.items():
        if word.search(n):
            fits[bone == i] = True
    got = {}
    for key in {(int(x), int(y)) for x, y in zip(of[fits], bone[fits])}:
        v = np.where(fits & (of == key[0]) & (bone == key[1]))[0]
        if len(v) >= 4:
            got[f"{g.part_name[key[0]][2]}" + (f" on {bname[key[1]]}" if key[1] in bname else "")] = v[:: max(1, len(v) // 200)]
    return got


def drift(P0, P, h0, h):
    """How far the hand has slid along the thing, seen from the thing (turning it in the fist is no drift)."""
    c0, c = P0.mean(0), P.mean(0)
    u, _, vt = np.linalg.svd((P0 - c0).T @ (P - c))
    d = np.sign(np.linalg.det(vt.T @ u.T))
    R = vt.T @ np.diag([1, 1, d]) @ u.T
    return float(np.linalg.norm(R.T @ (h - c) + c0 - h0))


def leaves_hand(things, frames, hand, size):
    """`hand`: for each moment the places of both hands."""
    got = []
    for name, v in things.items():
        near0 = [float(np.linalg.norm(frames[0][v] - h, axis=1).min()) for h in hand[0]]
        if min(near0) > size * 0.12:
            continue  # sheathed, or lying about
        # one hand may let go of a long handle, or pass it to the other: the thing is lost when both have moved along it
        slid = [min(drift(frames[0][v], P[v], hand[0][i], h[i]) for i in range(len(h)) if near0[i] <= size * 0.12) for P, h in zip(frames, hand)]
        free = [min(float(np.linalg.norm(P[v] - q, axis=1).min()) for q in h) for P, h in zip(frames, hand)]
        t = int(np.argmax(slid))
        if slid[t] > size * 0.05 and free[t] > min(near0) + size * 0.03 or slid[t] > size * 0.15:
            got.append((slid[t], t, name))
    return got


def fps():
    r = bpy.context.scene.render
    return r.fps / r.fps_base


def joints(arm):
    return {b.name: np.array(arm.matrix_world @ b.head) for b in arm.pose.bones if b.name != "neutral_bone"}


def check_fight(g, a, arm, acts, things, bone, names, size):
    """Does the picture agree with the numbers of the game, and does one move flow into the next?"""
    plan = {}
    if a.moves:
        plan = json.load(open(a.moves))
        if not isinstance(plan, dict) or not all(isinstance(v, dict) for v in plan.values()):
            raise RuntimeError(f"{a.moves}: expected {{\"Clip\": {{\"contact\": 160, \"reach\": 1.3, \"next\": [\"Clip2\"]}}}}")
    by = {x.name: x for x in acts}
    every = {x.name for x in actions_of(arm)}
    lost = sorted({n for k, v in plan.items() for n in (k, *v.get("next", []))} - every)
    if lost:
        say("FAIL", "moves", f"the list names clips that do not exist: {', '.join(lost[:6])}; there are: {', '.join(sorted(every))[:300]}")

    # joins
    pairs = [(k, n) for k, v in plan.items() for n in v.get("next", []) if k in by and n in by]
    told = {p[0] for p in pairs}
    for n in by:
        m = re.match(r"^(.*?)(\d+)$", n)
        follow = m and f"{m.group(1)}{int(m.group(2)) + 1}"
        if follow in by and n not in told:
            pairs.append((n, follow))
    gaps = []
    for x, y in pairs:
        play(arm, by[x], 1)
        p = joints(arm)
        play(arm, by[y], 0)
        q = joints(arm)
        worst = max(p, key=lambda n: np.linalg.norm(p[n] - q[n]))
        d = float(np.linalg.norm(p[worst] - q[worst])) / size
        gaps.append((d, f"{x} > {y}: {worst} is {d:.0%} of the size away"))
    if gaps:
        gaps.sort(key=lambda t: -t[0])
        bad = [t[1] for t in gaps if t[0] > 0.1]
        report.setdefault("faults", {})["joins"] = bad
        say("WARN" if bad else "ok", "joins", f"{len(bad)} of {len(gaps)} joins jump, a short blend will smear them: " + "; ".join(bad[:5]) if bad else f"{len(gaps)} joins, the worst is {gaps[0][0]:.0%} of the size")

    # when it lands, how far it reaches
    hits = {k: v for k, v in plan.items() if k in by and v.get("contact") is not None}
    if not hits:
        if not a.moves:
            say("skip", "hit moment", "no list of blows given (--moves): whether the damage falls when the weapon lands is NOT checked")
        return
    hands, feet = limbs(arm)
    v = np.concatenate(list(things.values())) if things else None
    if v is None:
        ids = [names[n] for n in (*(hands or ()), *(feet or ())) if n in names]
        v = np.where(np.isin(bone, ids))[0] if ids else np.array([], int)
        if len(v) < 4:
            v = np.arange(len(g.P))
        v = v[:: max(1, len(v) // 600)]
    ahead = np.array({"-y": (0, -1, 0), "+y": (0, 1, 0), "y": (0, 1, 0), "+x": (1, 0, 0), "x": (1, 0, 0), "-x": (-1, 0, 0)}[a.front])
    bad, table = [], {}
    for k, m in hits.items():
        act = by[k]
        f0, f1 = act.frame_range
        ms = (f1 - f0) / fps() * 1000
        n = int(min(150, max(12, round(ms / 1000 * 60))))
        pts = []
        for i in range(n + 1):
            play(arm, act, i / n)
            pts.append(g.moved()[v])
        step = ms / n
        # a whole weapon: its fast end, not one stray point
        sp = np.array([float(np.percentile(np.linalg.norm(q - p, axis=1), 95)) for p, q in zip(pts, pts[1:])])
        if sp.max() < size * 0.002:
            bad.append(f"{k}: nothing strikes in this clip")
            continue
        lands = m["contact"] if isinstance(m["contact"], list) else [m["contact"]]
        # a blow: from half of the top speed until it has nearly stopped
        blows, i = [], 0
        while i < n:
            if sp[i] < sp.max() * 0.5:
                i += 1
                continue
            j = i
            while j < n and sp[j] > sp.max() * 0.2:
                j += 1
            blows.append((i * step, j * step))
            i = j
        table[k] = {"length_ms": round(ms), "blows_ms": [[round(x), round(y)] for x, y in blows], "contact_ms": lands}
        for c in lands:
            if c > ms + 1:
                bad.append(f"{k}: the hit at {c} ms comes after the end of the clip ({ms:.0f} ms)")
                continue
            off = min(((x - c) if c < x else (c - y) if c > y else 0, x > c) for x, y in blows)
            if off[0] > 25:
                near_ = min(blows, key=lambda b: abs(sum(b) / 2 - c))
                bad.append(f"{k}: damage at {c} ms, but the blow is seen at {near_[0]:.0f}-{near_[1]:.0f} ms ({off[0]:.0f} ms too {'early' if off[1] else 'late'})")
            if m.get("reach"):
                p = pts[min(n, round(c / step))]
                far = float((p @ ahead).max())
                table[k]["reach_seen"] = round(far, 3)
                if abs(far - m["reach"]) > 0.25 * m["reach"]:
                    bad.append(f"{k}: the picture reaches {far:.2f}, the game hits at {m['reach']:.2f}")
    report["blows"] = table
    report.setdefault("faults", {})["hit"] = bad
    say("WARN" if bad else "ok", "hit moment", f"{len(bad)} places where picture and game disagree: " + "; ".join(bad[:6]) if bad else f"{len(hits)} blows land when they are seen to land")


def check_clips(g, a, cam, out, size, picked):
    arms = {m.object for o in g.obs for m in o.modifiers if m.type == "ARMATURE" and m.object}
    if not arms:
        say("skip", "movement", "no skeleton")
        return
    arm = max(arms, key=lambda x: len(x.data.bones))
    # weights
    none, start = 0, 0
    bone = np.full(len(g.P), -1)
    names = {b.name: i for i, b in enumerate(arm.data.bones) if b.name != "neutral_bone"}  # where the glTF export parks points without a bone
    counted = 0
    for o in g.obs:
        nv = len(o.data.vertices)
        rigged = any(m.type == "ARMATURE" for m in o.modifiers)
        s, e, _ = next(x for x in g.part_name if x[2] == o.name)
        if not rigged and o.parent_type != "BONE" and not o.constraints:
            none += nv  # an object of its own that hangs on nothing
        if rigged and e - s == nv:
            idx = [names.get(v.name, -1) for v in o.vertex_groups]
            for v in o.data.vertices:
                best = max(((x.weight, idx[x.group]) for x in v.groups if x.group < len(idx) and idx[x.group] >= 0), default=(0, -1))
                if best[0] <= 1e-4:
                    none += 1
                bone[s + v.index] = best[1]
            counted += nv
    if none:
        say("FAIL", "weights", f"{none} points follow no bone: they stay behind when the figure moves")
    elif counted:
        say("ok", "weights", "every point follows a bone")

    check_bones(g, arm)
    check_hair(g, bone, names)
    if a.stress:
        stress(g, a, arm, cam, out, size)
    if a.clips == "none":
        return
    acts = [x for x in actions_of(arm) if re.search(a.clips or ".", x.name, re.I)]
    if not acts:
        say("skip", "movement", "no clips")
        return
    acts.sort(key=lambda x: x.name)
    if len(acts) > a.max_clips:
        say("WARN", "movement", f"looked at {a.max_clips} of {len(acts)} clips; name the others with --clips")
        acts = acts[:a.max_clips]

    if not arm.animation_data:
        arm.animation_data_create()
    ad = arm.animation_data
    ad.use_nla = False
    for t in ad.nla_tracks:
        t.mute = True
    W = weld(g.P, g.T, size)
    lab = pieces(W, int(W.max()) + 1)
    E = np.unique(np.sort(np.concatenate([g.T[:, [0, 1]], g.T[:, [1, 2]], g.T[:, [2, 0]]]), axis=1), axis=0)
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    rest = g.moved()
    arm.data.pose_position = "POSE"
    L0 = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1)

    # the big closed-ish pieces, for "a part went into another part"
    tri = rest[g.T]
    area = np.bincount(lab, np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2)
    big = [k for k in np.argsort(-area)[:26] if area[k] > area.sum() * 0.004]
    pt = {k: np.unique(g.T[lab == k]) for k in big}
    lead = {k: (int(np.bincount(bone[v][bone[v] >= 0]).argmax()) if (bone[v] >= 0).any() else -1) for k, v in pt.items()}

    ec = np.sort(np.concatenate([W[:, [0, 1]], W[:, [1, 2]], W[:, [2, 0]]]), axis=1).astype(np.int64)
    _, inv, cnt = np.unique(ec[:, 0] * (int(W.max()) + 1) + ec[:, 1], return_inverse=True, return_counts=True)
    holes = np.bincount(np.tile(lab, 3)[cnt[inv.reshape(-1)] == 1], minlength=int(lab.max()) + 1)
    closed = [k for k in big if holes[k] == 0]

    up = {names[b.name]: names.get(b.parent.name, -1) for b in arm.data.bones if b.name in names and b.parent}
    joint = lambda i, j: up.get(lead[i], -2) == lead[j] or up.get(lead[j], -2) == lead[i]  # neighbours on the skeleton overlap a little by nature
    bname = {i: n for n, i in names.items()}

    def sunk(P):
        got = {}
        tr = {k: tree(P, g.T[lab == k]) for k in closed}
        bx = {k: (P[v].min(0), P[v].max(0)) for k, v in pt.items()}
        for i in big:
            v = pt[i][:: max(1, len(pt[i]) // 60)]
            for j in closed:
                if i == j or lead[i] == lead[j] or not ((bx[i][0] < bx[j][1]) & (bx[i][1] > bx[j][0])).all():
                    continue
                n = 0
                for p in P[v]:
                    h = tr[j].find_nearest(Vector(p))
                    n += h[0] is not None and h[3] > size * 0.012 and inside(tr[j], p, size * 1e-5)
                if n:
                    got[i, j] = n / len(v)
        return got

    base = sunk(rest)
    obname = lambda k: near(rest[pt[k]].mean(0), f"{g.M[np.argmax(lab == k)]} on {bname.get(lead[k], 'no bone')}")
    strips, shapes, faults = [], {}, {"stretch": [], "sinks": [], "balance": [], "feet": [], "floor": [], "loop": [], "arms": [], "grip": []}
    hands, feet_ = limbs(arm)
    things = held_things(g, bone, bname, a)
    movedir = os.path.join(out, "moves")
    os.makedirs(movedir, exist_ok=True)
    for x in os.listdir(movedir):
        if x.endswith(".png"):
            os.remove(os.path.join(movedir, x))
    sc = bpy.context.scene
    fr = FRONT[a.front]
    for act in acts:
        play(arm, act, 0)
        f0, f1 = act.frame_range
        looped = bool(LOOPS.search(act.name))
        ts = [i / 20 for i in range(21)]
        frames, limb, fists = [], [], []
        worst = [0, None, 0]
        deep = {}
        low = 9e9
        for t in ts:
            seek(act, t)
            P = g.moved()
            frames.append(P)
            limb.append(limb_places(arm, hands, feet_))
            fists.append([np.array(arm.matrix_world @ arm.pose.bones[n].head) for n in hands or ()])
            low = min(low, float(P[:, 2].min()))
            L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
            k = (L > L0 * 2.2) & (L - L0 > size * 0.03)
            if k.sum() > worst[0]:
                i = int(np.argmax(np.where(k, L - L0, 0)))
                worst = [int(k.sum()), g.M[np.argmax((g.T == E[i, 0]).any(1))], t]
        show = moments(frames, looped)
        for n_ in show:
            for ij, s in sunk(frames[n_]).items():
                more = s - base.get(ij, 0)
                if more > deep.get(ij, (0, 0))[0]:
                    deep[ij] = (more, ts[n_])
        rows = [[] for _ in range(5)]
        for n_ in show:
            seek(act, ts[n_])
            tag = f"{act.name[:20]} {ts[n_]:.0%}"
            for q, (y, e, w) in enumerate(((30, 12, "front"), (90, 12, "side"), (30, a.elev, "game cam"), (210, a.elev, "game cam, back"))):
                pic = cam_at(cam, frames[n_], y + fr, e, f"{tag} {w}")
                rows[q].append(on(pic))
            black = np.ones_like(pic)
            black[cam_at(cam, frames[n_], 30 + fr, a.elev, None)[..., 3] > 0.5, :3] = 0
            rows[4].append(black)
        file = re.sub(r"[^\w.-]+", "_", act.name) + ".png"
        save_px(os.path.join(movedir, file), grid(rows))
        strips.append(file)
        f = frozen_arms(limb, size) if RUNS.search(act.name) else None
        if f:
            faults["arms"].append((1, f"{act.name}: {f}"))
        for d, n_, what in leaves_hand(things, frames, fists, size) if hands else ():
            faults["grip"].append((d, f"{act.name} at {ts[n_]:.0%}: {what} slides {d / size:.0%} of the size out of the hand"))
        shapes[act.name] = np.stack(frames)
        if worst[0] > 3:
            faults["stretch"].append((worst[0], f"{act.name} at {worst[2]:.0%}: {worst[0]} edges pulled long ({worst[1]})"))
        for (i, j), (s, t) in deep.items():
            if s > (0.4 if joint(i, j) else 0.12):
                faults["sinks"].append((s, f"{act.name} at {t:.0%}: {s:.0%} of {obname(i)} goes into {obname(j)}"))
        if not a.hover and low < -size * 0.03:
            faults["floor"].append((-low, f"{act.name}: {-low / size:.0%} of the size under the floor"))
        if STANDS.search(act.name) and not a.hover:
            o, t = max((off_feet(P, g.T, size), t) for P, t in zip(frames, ts))
            if o > 0.03:
                faults["balance"].append((o, f"{act.name} at {t:.0%}: the weight is {o:.0%} of the size outside the feet, it would fall over"))
            foot = frames[0][:, 2] < frames[0][:, 2].min() + size * 0.02
            d = max(float(np.linalg.norm((P - frames[0])[foot][:, :2], axis=1).max()) for P in frames) / size
            if d > 0.025:
                faults["feet"].append((d, f"{act.name}: the feet move {d:.0%} of the size while standing"))
        if looped:
            d = float(np.linalg.norm(frames[0] - frames[-1] - (frames[0] - frames[-1]).mean(0), axis=1).max() / size)
            if d > 0.04:
                faults["loop"].append((d, f"{act.name}: last picture is {d:.0%} of the size away from the first, it will jump"))
    words = {"stretch": "skin is torn or stretched", "sinks": "a part goes into another part", "balance": "cannot stand like that", "feet": "feet slide", "floor": "goes through the floor", "loop": "loop does not close", "arms": "arms do not run", "grip": "the weapon leaves the hand (meant only for a throw)"}
    if not things or not hands:
        faults.pop("grip")
        say("skip", "grip", "no weapon known by its name (say which with --weapon NAME)" if hands else "no bones named as hands" if things else "no weapon and no hands known by name")
    for k, v in faults.items():
        v.sort(key=lambda x: -x[0])
        report.setdefault("faults", {})[k] = [x[1] for x in v]
        say("WARN" if v else "ok", k, (f"{words[k]}, {len(v)} places: " + "; ".join(x[1] for x in v[:5])) if v else f"nothing found in {len(acts)} clips")
    names_ = list(shapes)
    same = []
    for i, x in enumerate(names_):
        for y in names_[i + 1:]:
            d = float(np.sqrt(((shapes[x] - shapes[y]) ** 2).sum(2).mean()) / size)
            if d < 0.012:
                same.append(f"{x} = {y}")
    if same:
        say("WARN", "same moves", f"{len(same)} pairs of clips are nearly the same movement: " + ", ".join(same[:6]))
    check_fight(g, a, arm, acts, things, bone, names, size)
    for file in strips:
        report["sheets"][f"moves/{file}"] = f"moves/{file}"
    ad.action = None
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()


def cam_at(cam, P, yaw, elev, note):
    keep = cam.mid.copy()
    m = (P.min(0) + P.max(0)) / 2
    cam.mid = Vector(m)
    img = cam.shot(yaw, elev, 256, note, cam.r * 2.1)
    cam.mid = keep
    return img


# ---------- several models ----------
def look_at(path, a, res=480, wide=1.0):
    obs = open_model(path)
    if not obs:
        raise RuntimeError(f"no meshes in {path}")
    rest_pose()
    g = Geo(obs)
    cam = Camera(a.color_prop)
    cam.frame(g.P)
    look_at.frame = cam.mid.copy(), cam.r * wide
    cam.r *= wide
    fr = FRONT[a.front]
    return {y: cam.shot(y + fr, a.elev, res, f"{os.path.basename(path)[:24]} | {SIDE[y]}") for y in YAWS}, {y: cam.shot(y + fr, a.elev, res)[..., 3] > 0.5 for y in YAWS}


def rest_pose():
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            o.data.pose_position = "REST"
    bpy.context.view_layer.update()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="check.sh")
    p.add_argument("model", nargs="?")
    p.add_argument("--measure")
    p.add_argument("--out", default="")
    p.add_argument("--elev", type=float, default=50, help="how steeply the game camera looks down, degrees")
    p.add_argument("--px", type=int, default=96, help="how tall it is on the player's screen")
    p.add_argument("--budget", type=int, default=0)
    p.add_argument("--floating-ok", default="")
    p.add_argument("--hover", action="store_true")
    p.add_argument("--front", default="-y", choices=list(FRONT))
    p.add_argument("--ref")
    p.add_argument("--ref-yaw", type=float, default=0)
    p.add_argument("--ref-pose", default="", help="CLIP@0.4: compare the picture with this moment")
    p.add_argument("--prev")
    p.add_argument("--against", nargs="*", default=[])
    p.add_argument("--clips", default="")
    p.add_argument("--color-prop", default="", help="custom property of the materials that holds the game's colour")
    p.add_argument("--stress", action="store_true", help="bend the skeleton to its limits and draw it")
    p.add_argument("--moves", default="", help="json: CLIP: {contact: ms or [ms, ...], reach: length in the model's units, next: [CLIP, ...]}")
    p.add_argument("--weapon", default="", help="names of things held in the hand; 'none' = do not look")
    p.add_argument("--max-clips", type=int, default=20)
    a = p.parse_args(argv)

    if a.measure:
        pic = load_px(a.measure)
        fm = figure_mask(pic)
        m = crop(fm)
        if m is None:
            raise RuntimeError("found no figure in the picture")
        print(f"MEASURED {a.measure}: figure {m.shape[1]} x {m.shape[0]} px, width = {m.shape[1] / m.shape[0]:.2f} of the height")
        for i, w in enumerate(widths(m)):
            print(f"  {100 - i * 5:3d}-{95 - i * 5:2d}% of the height: {w:.2f} wide {'#' * round(w * 50)}")
        print("  colours: " + ", ".join(f"{c['hex']} {c['share']:.0%}" for c in palette(pic, fm)))
        for c in report["checks"]:
            print(f"  {c['level']}: {c['text']}")
        return 0
    if not a.model:
        p.error("a model is needed (or --measure PICTURE)")
    out = os.path.abspath(a.out or os.path.join(os.getcwd(), "craft-check", os.path.splitext(os.path.basename(a.model))[0]))
    os.makedirs(out, exist_ok=True)

    old = look_at(a.prev, a, wide=1.12) if a.prev else None
    old_frame = look_at.frame if a.prev else None
    others = {x: look_at(x, a)[1] for x in a.against}

    obs = open_model(a.model)
    if not obs:
        raise RuntimeError("no meshes to look at")
    rest_pose()
    g = Geo(obs)
    size = check_mesh(g, a)
    cam = Camera(a.color_prop)
    cam.frame(g.P)
    masks = sheets(g, a, cam, out)
    if a.ref:
        pose_ref(g, a, cam, out) if a.ref_pose else compare_ref(a, cam, out)
    for x, om in others.items():
        s = float(np.mean([overlap(masks[y], om[y]) for y in YAWS]))
        say("WARN" if s > 0.88 else "ok", "told apart", f"as a black shape it is {s:.0%} the same as {os.path.basename(x)}" + (": players will mix them up" if s > 0.88 else ""))
    if old:
        fr = FRONT[a.front]
        keep = cam.mid, cam.r
        cam.mid, cam.r = old_frame  # the same frame for both, or everything seems to have moved
        new = {y: cam.shot(y + fr, a.elev, 480, f"NEW | {SIDE[y]}") for y in YAWS}
        save_px(os.path.join(out, "before-after.png"), grid([[on(old[0][y]) for y in YAWS[:4]], [on(new[y]) for y in YAWS[:4]], [on(old[0][y]) for y in YAWS[4:]], [on(new[y]) for y in YAWS[4:]]]))
        plain = {y: cam.shot(y + fr, a.elev, 480) for y in YAWS}
        report["sheets"]["before-after"] = "before-after.png (old over new, same angles)"
        report["outline_change"] = {SIDE[y]: round(1 - overlap(old[1][y], plain[y][..., 3] > 0.5), 3) for y in YAWS}
        cam.mid, cam.r = keep
    check_clips(g, a, cam, out, size, None)

    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1)
    s = report["size"]
    print(f"\nCHECKED {a.model}: {s['height']} high, {s['width']} wide, {s['depth']} deep, {s['triangles']} triangles, {s['materials']} materials, {report['pieces']} pieces")
    for lv in ("FAIL", "WARN", "skip", "ok"):
        for c in report["checks"]:
            if c["level"] == lv:
                print(f"{lv:4}  {c['check']}: {c['text']}")
    print("LOOK AT (open each one, large):")
    for v in report["sheets"].values():
        print("  " + os.path.join(out, v))
    return 1 if any(c["level"] == "FAIL" for c in report["checks"]) else 0


try:
    code = main()
except SystemExit as e:
    code = e.code if isinstance(e.code, int) else 2
except Exception as e:
    traceback.print_exc()
    print(f"CHECK COULD NOT RUN: {e}")
    code = 2
sys.stdout.flush()
os._exit(code or 0)
