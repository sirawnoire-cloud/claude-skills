# Small models with one planted fault each, for tests/blender-craft-test.sh.
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

out = sys.argv[sys.argv.index("--") + 1]


def mat(name, c):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
    return m


def ball(name, at, r, c=(0.5, 0.3, 0.2), bone=None, flip=False):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, location=at)
    o = bpy.context.object
    o.name = o.data.name = name
    o.scale = r if isinstance(r, tuple) else (r, r, r)
    bpy.ops.object.transform_apply(location=True, scale=True)
    if flip:
        o.data.flip_normals()
    o.data.materials.append(mat(name, c))
    if bone:
        o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1, "REPLACE")
    return o


def body(back=True, tall=1.0, arm=True):
    k = tall
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [ball("trunk", (0, 0, 0.6 * k), (0.4 / k, 0.3 / k, 0.6 * k), bone="body")]
    sides = (-1, 1) if back else (-1,)
    for s in sides:
        for x in (-0.18, 0, 0.18):
            for z in (0.4, 0.6, 0.8):
                y = 0.3 * math.sqrt(max(0, 1 - (x / 0.4) ** 2 - ((z - 0.6) / 0.6) ** 2))
                obs.append(ball(f"knob{s}{x}{z}", (x / k, s * y / k, z * k), 0.06, (0.9, 0.8, 0.2), "body"))
    if arm:
        obs.append(ball("arm", (0.75, 0, 0.7 * k), (0.4, 0.09, 0.09), (0.2, 0.4, 0.8), "arm"))
    return obs


def rig(obs, clips):
    a = bpy.data.armatures.new("rig")
    r = bpy.data.objects.new("rig", a)
    bpy.context.scene.collection.objects.link(r)
    bpy.context.view_layer.objects.active = r
    bpy.ops.object.mode_set(mode="EDIT")
    b = a.edit_bones.new("body"); b.head, b.tail = (0, 0, 0), (0, 0, 0.5)
    c = a.edit_bones.new("arm"); c.head, c.tail, c.parent = (0.4, 0, 0.7), (1.0, 0, 0.7), b
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in obs:
        o.parent = r
        o.modifiers.new("rig", "ARMATURE").object = r
    r.animation_data_create()
    pb = r.pose.bones["arm"]
    pb.rotation_mode = "XYZ"
    for name, keys in clips.items():
        r.animation_data.action = None
        act = bpy.data.actions.new(name)
        r.animation_data.action = act
        for f, (loc, z) in keys.items():
            pb.location, pb.rotation_euler = loc, (0, 0, z)
            pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_euler", frame=f)
        t = r.animation_data.nla_tracks.new(); t.name = name
        t.strips.new(name, 1, act)
    r.animation_data.action = None
    pb.location, pb.rotation_euler = (0, 0, 0), (0, 0, 0)


def save(name, **kw):
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + ".glb"), export_format="GLB", **kw)


O = (0, 0, 0)
WALK = {"Walk": {1: (O, 0), 10: (O, 0.4), 20: (O, 0)}}
for n in ("good", "good2"):
    rig(body(), WALK); save(n)
sc = bpy.context.scene  # the front of the good one as a picture, for the reference test
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam)
cam.data.type, cam.data.ortho_scale = "ORTHO", 2.6
cam.location, cam.rotation_euler = (0.3, -5, 0.6), (math.pi / 2, 0, 0)
sc.camera = cam; sc.render.engine = "BLENDER_WORKBENCH"; sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 600; sc.render.filepath = os.path.join(out, "ref_good.png")
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
bpy.ops.render.render(write_still=True)
body(tall=2.0, arm=False); save("tall")
body(); ball("halo", (0, 0, 1.6), 0.15); save("floating")
body(); ball("bad", (0, 0, 1.25), 0.15, flip=True); save("insideout")
body(); ball("heart", (0, 0, 0.6), 0.1); save("buried")
for o in body(): o.data.transform(Matrix.Translation((0, 0, -0.4)))
save("sunk")
body(back=False); save("plainback")
t = body()[0]  # a "shirt" that is only colour on the front of the trunk
t.data.materials.append(mat("shirt", (0.1, 0.5, 0.3)))
for f in t.data.polygons:
    if f.normal.y < -0.2 and f.center.z > 0.3:
        f.material_index = 1
save("painted")
body()  # the same shirt as a piece: a shell round the trunk
ball("shirt", (0, 0, 0.6), (0.43, 0.33, 0.5), (0.1, 0.5, 0.3)); save("worn")
obs = body(); ball("lost", (0, 0, 1.2), 0.12); rig(obs + [bpy.data.objects["lost"]], WALK); save("noweight")
rig(body(), {"Punch": {1: (O, 0), 10: ((0, -0.75, 0), 0), 20: (O, 0)}, "Walk": {1: (O, 0), 20: (O, 0.9)},
             "Cut": {1: (O, 0), 10: (O, 0.8), 20: (O, 0)}, "Cut2": {1: (O, 0), 10: (O, 0.8), 20: (O, 0)}})
save("arm_in_body")
for name, at in (("topple", 0.55), ("steady", 0.0)):  # a foot far from under the weight; one right under it
    obs = body(arm=False)
    for o in obs: o.data.transform(Matrix.Translation((0, 0, 0.3)))
    obs.append(ball("foot", (at, 0, 0.15), (0.35, 0.25, 0.15), bone="body")); rig(obs, {"Idle": {1: (O, 0), 20: (O, 0)}}); save(name)
obs = body()  # trunk's right half follows the arm: it tears when the arm goes away
t = obs[0]; v = [x.index for x in t.data.vertices if x.co.x > 0.1]
t.vertex_groups["body"].remove(v); t.vertex_groups.new(name="arm").add(v, 1, "REPLACE")
rig(obs, {"Reach": {1: (O, 0), 10: ((0, 0.6, 0), 0), 20: (O, 0)}}); save("stretch")


def runner(name, swing):  # two hands, two feet; the feet always run
    bpy.ops.wm.read_factory_settings(use_empty=True)
    at = {"hand_l": (0.5, 0, 0.8), "hand_r": (-0.5, 0, 0.8), "foot_l": (0.15, 0, 0.1), "foot_r": (-0.15, 0, 0.1)}
    obs = [ball("trunk", (0, 0, 0.7), (0.4, 0.3, 0.5), bone="body")] + [ball(n, p, 0.1, bone=n) for n, p in at.items()]
    r = bpy.data.objects.new("rig", bpy.data.armatures.new("rig")); bpy.context.scene.collection.objects.link(r)
    bpy.context.view_layer.objects.active = r
    bpy.ops.object.mode_set(mode="EDIT")
    b = r.data.edit_bones.new("body"); b.head, b.tail = (0, 0, 0.5), (0, 0, 1)
    for n, p in at.items():
        e = r.data.edit_bones.new(n); e.head, e.tail, e.parent = p, (p[0], p[1], p[2] + 0.1), b
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in obs:
        o.parent = r; o.modifiers.new("rig", "ARMATURE").object = r
    r.animation_data_create(); r.animation_data.action = bpy.data.actions.new("Run")
    for f, k in ((1, 1), (10, -1), (20, 1)):
        for n, s in (("foot_l", 0.3), ("foot_r", -0.3), ("hand_l", -swing), ("hand_r", swing)):
            pb = r.pose.bones[n]; pb.location = r.data.bones[n].matrix_local.to_3x3().inverted() @ Vector((0, s * k, 0)); pb.keyframe_insert("location", frame=f)
    save(name)


runner("wings", 0.01); runner("runner", 0.25)


def fighter(name, clips, sword_on="hand_r", extra=None):  # a stick person with a whole skeleton; a clip moves the arm bones, or lets the sword go
    bpy.ops.wm.read_factory_settings(use_empty=True)
    J = {"root": ((0, 0, 0), None), "spine": ((0, 0, 0.9), "root"), "chest": ((0, 0, 1.15), "spine")}
    for s, k in (("l", 1), ("r", -1)):
        J |= {f"upperarm_{s}": ((k * 0.25, 0, 1.4), "chest"), f"lowerarm_{s}": ((k * 0.5, 0, 1.4), f"upperarm_{s}"), f"hand_{s}": ((k * 0.75, 0, 1.4), f"lowerarm_{s}"),
              f"thigh_{s}": ((k * 0.12, 0, 0.85), "root"), f"calf_{s}": ((k * 0.12, 0, 0.45), f"thigh_{s}"), f"foot_{s}": ((k * 0.12, 0, 0.08), f"calf_{s}")}
    J["sword"] = ((-0.8, 0, 1.4), sword_on)
    if extra: J |= extra
    obs = [ball("trunk", (0, 0, 1.15), (0.22, 0.15, 0.35), bone="chest")]
    for s, k in (("l", 1), ("r", -1)):
        for b, x in (("upperarm", 0.37), ("lowerarm", 0.62), ("hand", 0.8)):
            obs.append(ball(f"{b}{s}", (k * x, 0, 1.4), (0.21 if b != "hand" else 0.1, 0.07, 0.07), bone=f"{b}_{s}"))
        for b, z in (("thigh", 0.65), ("calf", 0.27), ("foot", 0.06)):
            obs.append(ball(f"{b}{s}", (k * 0.12, 0, z), (0.08, 0.08, 0.22 if b != "foot" else 0.06), bone=f"{b}_{s}"))
    obs.append(ball("sword", (-0.8, 0, 1.72), (0.03, 0.06, 0.42), (0.7, 0.7, 0.8), "sword"))
    r = bpy.data.objects.new("rig", bpy.data.armatures.new("rig")); bpy.context.scene.collection.objects.link(r)
    bpy.context.view_layer.objects.active = r
    bpy.ops.object.mode_set(mode="EDIT")
    for n, (p, up) in J.items():
        e = r.data.edit_bones.new(n); e.head, e.tail = p, (p[0], p[1], p[2] + 0.08)
        if up: e.parent = r.data.edit_bones[up]
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in obs:
        o.parent = r; o.modifiers.new("rig", "ARMATURE").object = r
    r.animation_data_create()
    for clip, keys in clips.items():  # bone: {frame: (turn about the bone's x, slide along its y)}; 24 frames a second
        act = r.animation_data.action = bpy.data.actions.new(clip)
        for pb in r.pose.bones: pb.matrix_basis = Matrix()
        for bone, k in keys.items():
            pb = r.pose.bones[bone]; pb.rotation_mode = "XYZ"
            for f, (turn, slide) in k.items():
                pb.rotation_euler, pb.location = (turn, 0, 0), (0, slide, 0)
                pb.keyframe_insert("rotation_euler", frame=f); pb.keyframe_insert("location", frame=f)
        t = r.animation_data.nla_tracks.new(); t.name = clip; t.strips.new(clip, 1, act)
    r.animation_data.action = None
    for pb in r.pose.bones: pb.matrix_basis = Matrix()
    save(name)


# the blow falls between frames 8 and 11 = 292-417 ms
CUT = {"hand_r": {1: (0, 0), 8: (-0.4, 0), 11: (1.6, 0), 24: (1.6, 0)}}
BACK = {"hand_r": {1: (1.6, 0), 8: (2.0, 0), 11: (0, 0), 24: (0, 0)}}
fighter("chain", {"Slash1": CUT, "Slash2": BACK})
fighter("broken", {"Slash1": CUT, "Slash2": {"upperarm_r": {1: (0, 0.5), 8: (0, 0.5), 11: (1.6, 0), 24: (0, 0)}}})
fighter("drop", {"Slash1": {**CUT, "sword": {1: (0, 0), 8: (0, 0), 14: (0, 0.7), 24: (0, 0)}}})
fighter("flip", {"Slash1": {**CUT, "sword": {1: (0, 0), 12: (3.1, 0), 24: (0, 0)}}})
fighter("oneside", {}, extra={"ear_l": ((0.1, 0, 1.6), "chest"), "lost": ((1, 0, 0), None)})
import json
for n, m in {"right": {"Slash1": {"contact": 380, "next": ["Slash2"]}, "Slash2": {"contact": [380]}}, "early": {"Slash1": {"contact": 100}}, "late": {"Slash1": {"contact": 800}},
             "far": {"Slash1": {"contact": 400, "reach": 3.0}}, "near": {"Slash1": {"contact": 416, "reach": 0.8}}, "ghost": {"Stab": {"contact": 100}}}.items():
    json.dump(m, open(os.path.join(out, n + ".json"), "w"))
# hard armour shared between two bones
obs = body(); p = ball("plate", (0.4, 0, 0.7), (0.2, 0.2, 0.2), (0.6, 0.6, 0.7), "body")
p.vertex_groups.new(name="arm").add(range(len(p.data.vertices)), 1, "REPLACE"); rig(obs + [p], WALK); save("rubber")

for n, r_, z in (("lid", 0.42, 1.28), ("wig", 0.31, 1.22)):  # hair on a bigger egg than the head; hair that hugs it
    obs = body(); h = ball("face", (0, 0, 1.2), 0.3, (0.8, 0.6, 0.5), "head"); w = ball("hair", (0, 0.02, z), r_, (0.3, 0.1, 0.05), "head")
    bpy.context.view_layer.objects.active = w
    import bmesh
    bm = bmesh.new(); bm.from_mesh(w.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 1.25), plane_no=(0, 0, 1), clear_inner=True); bm.to_mesh(w.data); bm.free()
    rig(obs + [h, w], WALK)
    r = bpy.data.objects["rig"]; bpy.context.view_layer.objects.active = r
    bpy.ops.object.mode_set(mode="EDIT")
    e = r.data.edit_bones.new("head"); e.head, e.tail, e.parent = (0, 0, 1), (0, 0, 1.4), r.data.edit_bones["body"]
    bpy.ops.object.mode_set(mode="OBJECT"); save(n)
