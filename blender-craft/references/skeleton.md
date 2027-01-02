# Skeleton

The bones that make a figure move. [seen] = learned on a real project, [craft] = common practice, check it on yours.

## Basic: where a joint goes
1. **People: do not invent one.** Take a ready skeleton with a free licence and real clips, keep its bone **names** and directions, and move only the joints to your body.
   Clips then fit without repair. A new naming scheme costs you every library.
2. **Joints sit inside the flesh, at the real pivot**, not on the skin and not at the middle of a part:

| Joint | Where |
|---|---|
| hips (first bone) | between the hip joints, a hand below the belt |
| spine | two or three bones from hips to neck, nearer the back than the belly |
| shoulder blade, collarbone | from the breastbone out to the shoulder. Without it a raised arm tears the shoulder flat |
| shoulder | in the middle of the ball of the shoulder, not at the sleeve's edge |
| elbow, knee | middle of the limb, **a little bent already**: elbow points back, knee forward. Dead straight, a computed bend may go the wrong way |
| wrist | where hand meets forearm, not in the palm |
| ankle, ball of the foot | ankle bone; and where the toes bend, or a run looks like ski boots |
| neck, head | base of the skull, so a nod does not slide the head forward |

3. **One root on the ground under the hips.** Everything hangs on it. The game moves the root, the clip moves the hips. Left and right mirror each other in place and name (`hand_l` / `hand_r`).
4. Rest pose: arms 30-45 degrees down from level bend better than arms straight out [craft]. Fitting clips made for another rest pose: carry over the directions, not the raw turns.
5. No bone nobody sees at game size: fingers can be one or two hand shapes to swap, a face can be pictures.

## Basic: which skin follows which bone
- Near a joint the skin is shared, softly, over about one limb thickness: half and half **at** the joint, all on one side a little further. Three rings of points or more there.
- At most **four** bones a point, together 1. Most engines drop the rest silently.
- Metal, horn, buckles, buttons, weapons: **one** bone, whole. A shoulder plate goes on the upper arm or on the collarbone, never between.
- A layer above takes its sharing from the layer below at the same place, or the shirt comes through the coat in a bow. Not from the *nearest skin*: that ties a collar to an arm [seen].
- What hangs near a limb (skirt, long coat) shares left and right thigh softly toward the middle, or has bones of its own.

## Hands and things
- **A named place in each hand** (`grip_r`, `grip_l`: a small bone or empty under the hand): origin in the closed fist, one axis along the handle, one toward the edge of the blade. Every weapon file has its origin
  in its grip with the same axes. Then any weapon fits any figure without a table of corrections.
- Further places: back, left hip, shoulder (for carrying), the tip of the weapon (trail, spark), mouth or chest (what is cast), ground.
- **Two hands on one weapon**: the leading hand holds it, the other **follows** the handle by a computed arm (IK), and lets go in moves where a real one would. Attached to both, it stretches.
- Turning the weapon over in the fist = turn the weapon's place, not the wrist.
- Weapon in hand and weapon on the back are two places; swap at the moment the hand covers it.

## Loose parts: hair, tail, cloth, pouches
- A chain of 3-5 bones, the first one stiff. Each bone does what its parent did a little later and smaller, overshoots once, comes to rest.
- Decide **one** owner of that movement: baked into the clip, or computed by the game. Both at once doubles it.
- Computed chains need simple bodies to bump against (thigh, back) and must be calmed when the figure is moved in one jump.
- Small loose parts need no chain: one bone, late by two pictures.
- **Tips blow while the middle and top stand still** = the movement starts too low. The whole loose mass leans with the wind, a little near the root and most at the tips, parted into strands; clear of the back on a run, one overshoot on stopping, pressed down by a pack or quiver. Judge it on a **clip of a run**: a still can never show it [seen].
- **Long hair is two layers** [seen]. Root the loose one high and deep under the upper one. Rooted at the rim it crumples in a deep bow; high but too far out it swallows the tips above it.
- **Two cloths that cross** [seen]: the pinned rows cannot move, so near the pin the other cloth gives way by the whole distance, not by a share.
- **What cloth bumps against is the body with its clothes on** [seen]. A cape tested against bare skin sinks into the coat. Long hair lies on a cape but under a backpack: what it bumps against may depend on what is worn.
- **Cloth under long hair flies less** than free cloth, it is in the lee; otherwise it comes out through the hair on a run. Drawing the near side of the hair a little nearer to the camera helps too, but move its ink line less than the hair, or dark holes show [seen].
- **Short skirt**: loose petals, each layer at its own distance from the body. A pleated layer below comes through them: build it only where it is seen [seen].
- **A long weapon in both hands goes through skirts and coat tails however they are cut** [seen]. Let the cloth give way: points close beside the shaft and farther out than it move in toward the body.
  Find the shaft from the mesh itself (the thin end farthest from the centre of mass, then the way the near half runs), not from its box: weapons often lie askew in the hand's space.
- **A cape "floats" when its top edge is free** [seen]. Start it under something solid (collar, shoulder piece); its first rows lie on the back before it may fly. Test the distance of rows 1 and 5 to the nearest solid point, standing and running.
- **A shawl over the shoulders** bound wholly to the chest looks like a box, and a lifted arm comes through. Let its sides ride about half with the upper arms, blending in from the neck outwards [seen].
- At rest a cloak falls straight from the hips and scarf ends hang along the back, not at 45 degrees. A short mantle is better as skin that follows the back than as computed cloth [seen].
- Long coat tails need something to bump against at the **feet**, or the heel comes through on a run. Rows of a tail evenly spaced, or it folds where they crowd [seen].
- **Pack or quiver over long hair**: a part of its own, moved off the back. Always, if the hair covers the whole back; otherwise only as far as the body leans, or it hangs in the air. Letting the hair fly free over it was worse [seen, 20 styles].
- **Mask and scarf are one cloth** from body to head, weights blended between, or a gap opens when the head turns [seen].
- **Cloth with random wind: judge over many runs** (about 80), never one. Test on a model that really contains the run clip: without it everything passes [seen].

## Creatures: few bones, each with a job
Ask: what must it **do**? One bone for each thing that moves on its own.

| Body | Bones | Mind |
|---|---|---|
| blob | root, low, middle, top | sideways size grows when height shrinks (same volume) |
| chest, plant, thing that bites | root, body, lid or jaw, tongue | the hinge sits at the real edge, not in the middle |
| four legs | root, hips, two spine, neck, head, tail; leg = thigh, shin, foot | the "backward knee" behind is the **ankle**; front legs hang on a shoulder blade that slides |
| flier | body, wing = arm, forearm, hand | the skin of the wing is shared between the fingers |
| snake, worm | 6-10 in a row | the wave runs from head to tail; the head bone stays quiet |
| spider, crab | body, legs of 2-3 bones | feet stay planted by IK; alternate legs in two groups |
| ghost, robed | hips, two spine, arms, 3-4 round the hem | the hem replaces the legs |

## Professional
- **Helpers for ugly bends**: a second bone in the forearm takes half the wrist's turn (else the arm wrings like a towel); one in the shoulder half the arm's lift; a corrected shape at a deep knee. Only for what is seen.
- **IK for what must stay put, plain turning for what swings**: feet on ground and second hand by IK; swinging arms, spine, tail by turning. Work with controls, **export plain baked bones**: glTF carries no IK and no constraints.
- **Two halves**: spine and up may play another clip than the legs (strike while running). Prepare it: a bone at the waist, the legs' clip without spine tricks, the blow without foot tricks. See combat.md.
- **Several figures, one skeleton**: same names, same hierarchy; scale hip travel by leg length; check hands (short arms cannot reach a two-hand grip) and the second hand's grip again.
- Budget [craft]: hero 25-60 bones, ordinary monster 5-25, boss up to 80. A crowd is paid per bone.

## Prove it before the first clip
`check.sh MODEL.glb --clips none --stress` puts the body into arms up, arms crossed, deep bow, sitting, twist; reports torn skin, roots and partners, more than four bones, hard parts that bend, points with no bone; and draws
`stress.png`. Open it and look for: elbows and knees like a bent straw (more rings, softer sharing), shoulders flat when raised (collarbone must move too), a belly folding into itself, armour through the chest, coat through the thigh.
Bones it does not recognise by name are "not tried": bend those by hand. **A fault here goes back to the skeleton. Never fix it inside a clip**: it returns in the next.
