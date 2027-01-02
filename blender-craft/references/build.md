# Building the shapes

Monsters: [monsters.md](monsters.md). Weapons, hats, loot, props: [items.md](items.md). Maps and towns: [place.md](place.md). This page holds what they share, and people.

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
- **Hair**: one low dome whose rim splits into points, a piece of its own. See "Hair" below.
- **Layers**: every layer has its own radius at every height, thickness counted. Measure against **everything** under it, not only skin.
  A shape that follows a round shoulder needs a row every 10-15 degrees, or it cuts straight through.
- **Straps and buckles**: lay them on the surface below (cast a ray), do not guess the radius.
- **Cloth**: the top row sits on the body, 9 or more rows down, sideways 3 or more. When the piece on top is removed, look again at what it hid.
- **A neck that looks too long is often the clothes**: same body, same neck, and only the suits with nothing broad on the shoulders looked stretched; a cloth tube round a slim neck makes it longer. Cover it up to the chin **and** out over the shoulders (short shawl, kerchief); leave the body alone [seen].
- **Trim needs contrast**: in the cloth's own hue it is invisible. A woven sign breaks on a split or pleated tail: put it on a hard part, or whole on one tail [seen].
- **Fur, bark, scales, feathers**: rows of separate leaves on the body, larger to smaller, the face left calm.
- **Monsters**: one main idea; uneven teeth; dark sockets with one glow colour; cracks where light leaks. Rarer = bigger and one more shape, not
  another colour.
- **Plates and slabs that stand round a body**: egg-shaped ones read as stones. Split them into staves with torn ends of different heights and they read as bark or wood [seen].
- **Buildings and props**: soften every edge that meets light; lean and crack a little; care most for roofs and tops, the camera sees those. Sets on a grid with the
  origin at the middle of the footprint; test that they join in a loop.
- **Weapons**: thicker and shorter than real, show the flat side, the grip as thick as the closed hand, origin **in the grip**.

## Hair
The usual fault is a **lid**: hair built on its own, bigger egg. The head looks tall, the edge hangs in the air, dark gaps open at the temples [seen: 7 of 10 styles of one hero].
- **Grow it from the skull.** Every root lies on the skin (cast a ray to it); thickness is added outward from there. Thin at the edge (hairline, temples, nape: 0-3 % of the head's width), thickest at the crown and the back.
- **Where it sits** [craft], chin = 0, top of the skull = 1: hairline about 0.8, fringe down to the brow, temples closed in front of the ear, nape down to the ear's lower edge. A high bare forehead is what makes a head long. Measure the approved picture first.
- Volume above the skull [craft]: about 10-15 % of the head's height, single tufts more. Want more volume? Go **wider and lower**, not higher.
- **Judge the whole outline before single locks** [seen]: crown low, back sloping down, nape filled to the neck. A nape cut away under a wide back makes an egg that leans. Look from behind at an angle too (about 140, 220, 250 degrees), first without headwear.
  Aslant from behind **at the height of the game's camera** shows a tall tube when front and side still look fine.
- **A piece of its own, fitted over a finished bald head** [seen]. Order of the whole figure: bare bald body, face, hair, outfit, posture, each right alone before joining. Faults of skull and jaw hide under hair.
- **Hair from another skull: seat it, do not scale it** [seen]. "Hair floats" and "the head comes through" are one fault: hair scaled as a whole onto a skull of another shape.
  Measure the gap to the **skin** by direction, from a short upright axis in the middle of the head (not one centre point), and move each part along that direction until its innermost layer lies on the skin.
  A short lock moves as **one piece**, or it bends like rubber. Keep it as a test for every style: behind the temples the middle gap is small in every cell.
- **The scalp painted under the hair** reaches down to the nape and lies just outside the skin. No ink line where a lock lies on the skin, only where it leaves it [seen].
- **What hair covers is not built** (the back of a headband): where two locks part it shows as a loose coloured patch. It was there in 8 of 10 styles and unseen from the front [seen]. A band that can be worn without that hair keeps its back.
- **Judge it on the head, not as a wig**: does it touch all round, is the fit even left and right (the style may be uneven, the fit may not), does bare scalp show from above, where the player looks [seen]?
- Shaved sides on a small cute head read as missing hair [seen once, by eye].
- **Build one low dome whose rim splits into closed points** [seen]. Separate leaves laid over a cap read as a lid.
- **One mass from front to back.** Sideburns and nape continue the same surface: a painted patch below a raised cap shows as a step. A headband hides it only until it is taken off, so check without band and hat.
  Long locks at the back that reach the neck cover the step [seen].
- Locks overlap at least a third at the root and spread only toward the points; no skin or dark hole between them from the side or from the game's camera.
- One parting or one crown from which all locks flow; 7-12 big locks, few small. Dark lines between locks fade out before the crown, or the head is a pumpkin [seen].
- Tied hair starts at the hairline, never half way up the head [seen].
- **Several styles: one building method, each with its own numbers** [seen]. Once one style is accepted, redo all the others the same way.
- **Does the game scale a model by its highest point?** Then a taller hairstyle shrinks the whole figure. Scale by a fixed height (skull, or a bone) and put a test on the scale [seen].
- Long hair may leave the head below the ear, never at the temple. How it moves: skeleton.md, "Loose parts".
- **Hair changed? Everything that sits on it changed too.** Refit hats, helmets and bands to the new crown; try a ring-shaped one (a crown) first, it shows a wrong fit at once [seen]. Poses with a raised arm
  (drawing a bow) may now touch the hair: look first, then move the pose a little; never loosen the check.
- The check says "hair ... like a lid" and how far each edge stands off. Then look at each style alone: front, side, back, game camera.
  It is a reason to look, not a verdict: good styles whose closed points stand out over a filled nape measured 6-10 % and were reported too, and a topknot counts as height [seen]. A lid shows a dark gap or bare skin under the edge; a good overhang shows hair there.

## A second body (a woman beside a man) with one wardrobe [seen]
1. **A second bare body, never the first one squeezed.** The dressed man made narrower was refused at once: "still looks like a man". Model her bald and bare from a table of widths by height, on the same joints, and get **that** accepted alone. Then head, hair, clothes, stance.
2. **Clothes are made once.** With both bare bodies measured, move each garment point by the ratio of the two bodies at that height (radius and centre of the limb or trunk it belongs to); take bone weights from the point before the move. Only details are then left for the hand. Hands' grips and weapons stay as they are.
   **This makes clothes that fit, not clothes that suit.** A man's outfit made smaller still looks like a man's. The outfit that stands for a class gets a second design: same colours and same sign, another cut. What worked: a narrow waist, one shape that swings, one large thing on the back [seen].
3. Careful differences are invisible. What read on one small, big-headed hero, as a share of the man's: waist 0.77, shoulders 0.80, arms 0.75, legs 0.80; eyes 1.2 times as large with lashes, thin level brows. A start to tune at game size, not a rule.
4. Woven signs and patterns of a fixed size spill off the narrower body: scale them by the cloth's own width.
5. The project's own limits (arm from trunk, hand from hip) were written for the thicker body: scale them by limb thickness, or the slim one fails falsely. This is measuring right, not loosening a check.
6. Look at **every outfit with every hairstyle (the longest first), from behind, at rest and running**: that is where things come through.

**Changed proportions change the whole cast** [seen]. A rounder head or longer legs moves everything that hangs on them. List it **before** starting: step length for every weapon (or feet slide), poles and hammers that rest on the ground, grips, hats, face pictures, hair through hats, the other people of the world. Measure each again after.

**Chin** [seen]: a flat underside or a wide jaw reads as "odd" long before anybody can say why. The jaw line rises to the ear, the cheeks run like an egg to a small chin, a soft shade sits under it.

## Blender's traps
- `apply` rotation and scale before joining to a skeleton or exporting. A negative scale turns faces inside out in the game.
- Origin at the feet (or the grip, or the base), facing the same way as the rest of the project (glTF: front is +Z, in Blender -Y).
- glTF export: colours come from the Principled shader's Base Color or from vertex colours; node tricks do not travel. Custom data needs
  `export_extras`. Points without a bone are parked silently on a `neutral_bone`: they stay behind when the figure moves.
- What the check reads best: one plain material a colour. With one palette picture it still sees shape and movement, but cannot tell painted clothes from real ones.
- "Baking animation because there are keyframes with different interpolation" repeated a hundred times is harmless noise of the export; filter it, so real errors stay visible.
- **One figure for each kind of weapon, built side by side, clips merged afterwards**: about a third of the time [seen]. Merge the extras too; find animated nodes by **name**, a changed part shifts the numbers; check that their rest poses agree.
  Sharing equal number rows between clips saves much, but only as the very last step: a later tool that edits one clip would change another.
- glTF export of several clips: each action must be bound to this rig (action **slot**), or it is left out without a word. Count the clips in the exported file.
- Bones that point straight along an axis flip their roll: turn them about world axes.
- `bpy.ops` depends on what is selected and active; in scripts prefer `bpy.data` and `bmesh`.
- The model must be right **in the exported file**: always check the `.glb`, not the `.blend`.
- Blender's script interface changes between versions. Look at `blender --version` and try a call before writing much on it.

## Things from others
Only with a licence that allows the project's use (CC0, CC-BY with credit). Open the licence page yourself, write source and licence down before it enters the project. "Free" is not a
licence. Then recolour and rebuild its outline, so it belongs to the family.

**An invented shape refused twice (hair above all): start from a real finished one** whose licence allows it, refit it to your own head piece by piece, and keep body, face and clothes yours. That ended round after round of refusals [seen].
