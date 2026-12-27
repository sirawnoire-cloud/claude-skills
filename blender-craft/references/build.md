# Building the shapes

## Work so that a change is cheap
- **Every model is a script** (`blender -b --python build_x.py -- --out x.glb`), numbers at the top, built in seconds. A refused chin is then one
  number, not a new sculpture. Use live tools (Blender MCP) to try things; put what worked into the script.
- One shared kit for one game: the same head, hands, eyes, light steps. New figures start from it, or they do not look related.
- Keep the last accepted file as `prev` for the before-after sheet.
- Look at small parts alone and large: a hand, a boot, one shoulder.

## Parts that work
- **Body and limbs**: rings joined to a tube, oval and slightly squared, with separate front and back depth. At a joint, three rings close together.
- **Head**: rings too. Smooth its shading like an egg, so cheeks and chin throw no blotches.
- **Face at game size**: a picture laid on from the front reads better than modelled eyes. One per state: calm, blink, attack, hurt.
- **Hair**: a cap, then a lower ring of wide locks, an upper ring of shorter ones, tufts on top; each lock a leaf that ends in a point. See "Hair" below.
- **Layers**: every layer has its own radius at every height, thickness counted. Measure against **everything** under it, not only skin.
  A shape that follows a round shoulder needs a row every 10-15 degrees, or it cuts straight through.
- **Straps and buckles**: lay them on the surface below (cast a ray), do not guess the radius.
- **Cloth**: the top row sits on the body, 9 or more rows down, sideways 3 or more. When the piece on top is removed, look again at what it hid.
- **Fur, bark, scales, feathers**: rows of separate leaves on the body, larger to smaller, the face left calm.
- **Monsters**: one main idea; uneven teeth; dark sockets with one glow colour; cracks where light leaks. Rarer = bigger and one more shape, not
  another colour.
- **Buildings and props**: soften every edge that meets light; lean and crack a little; care most for roofs and tops, the camera sees those. Sets on a grid with the
  origin at the middle of the footprint; test that they join in a loop.
- **Weapons**: thicker and shorter than real, show the flat side, the grip as thick as the closed hand, origin **in the grip**.

## Hair
The usual fault is a **lid**: hair built on its own, bigger egg. The head looks tall, the edge hangs in the air, dark gaps open at the temples [seen: 7 of 10 styles of one hero].
- **Grow it from the skull.** Every root lies on the skin (cast a ray to it); thickness is added outward from there. Thin at the edge (hairline, temples, nape: 0-3 % of the head's width), thickest at the crown and the back.
- **Where it sits** [craft], chin = 0, top of the skull = 1: hairline about 0.8, fringe down to the brow, temples closed in front of the ear, nape down to the ear's lower edge. A high bare forehead is what makes a head long. Measure the approved picture first.
- Volume above the skull [craft]: about 10-15 % of the head's height, single tufts more. Want more volume? Go **wider and lower**, not higher.
- **One mass from front to back.** Sideburns and nape continue the same surface: a painted patch below a raised cap shows as a step. A headband hides it only until it is taken off, so check without band and hat.
- Locks overlap at least a third at the root and spread only toward the points; no skin or dark hole between them from the side or from the game's camera.
- One parting or one crown from which all locks flow; 7-12 big locks, few small.
- Long hair may leave the head below the ear, never at the temple.
- The check says "hair ... like a lid" and how far each edge stands off. Then look at each style alone: front, side, back, game camera.

## Blender's traps
- `apply` rotation and scale before joining to a skeleton or exporting. A negative scale turns faces inside out in the game.
- Origin at the feet (or the grip, or the base), facing the same way as the rest of the project (glTF: front is +Z, in Blender -Y).
- glTF export: colours come from the Principled shader's Base Color or from vertex colours; node tricks do not travel. Custom data needs
  `export_extras`. Points without a bone are parked silently on a `neutral_bone`: they stay behind when the figure moves.
- What the check reads best: one plain material a colour. With one palette picture it still sees shape and movement, but cannot tell painted clothes from real ones.
- "Baking animation because there are keyframes with different interpolation" repeated a hundred times is harmless noise of the export; filter it, so real errors stay visible.
- glTF export of several clips: each action must be bound to this rig (action **slot**), or it is left out without a word. Count the clips in the exported file.
- Bones that point straight along an axis flip their roll: turn them about world axes.
- `bpy.ops` depends on what is selected and active; in scripts prefer `bpy.data` and `bmesh`.
- The model must be right **in the exported file**: always check the `.glb`, not the `.blend`.
- Blender's script interface changes between versions. Look at `blender --version` and try a call before writing much on it.

## Things from others
Only with a licence that allows the project's use (CC0, CC-BY with credit). Open the licence page yourself, write source and licence down before it enters the project. "Free" is not a
licence. Then recolour and rebuild its outline, so it belongs to the family.
