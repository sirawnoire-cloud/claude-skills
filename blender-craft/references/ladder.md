# The ladder, rung by rung

Marks: **[seen]** learned by failing or succeeding in a real game project, **[read]** from a published source, **[craft]** common practice: try it
before leaning on it.

## Basic

### 1. Know it
Five lines: what it is and its **one idea** ("a bear made of roots"); how tall beside the hero; where the camera stands and how big it is
on screen; what it does (stands, fights, is carried); where it belongs (lore, zone, colours that are taken). The camera decides
most of the design: from above, head, shoulders and back do the work and faces matter less [read].

### 2. A picture to follow, measured
- Use what the user has shown. If there is nothing, offer 2-3 rough shapes (grey balls and boxes are enough) or write a prompt they can
  run in an image tool: *full body, plain background, front view, arms slightly away from the body; the same figure from the side and the back*.
- Match the reference's look straight away, without speeches about originality. The one limit: no files, names or characters of others go
  into the project.
- `check.sh --measure picture.png` gives the width at each height and the colours. Write down with the whole height = 1: chin,
  eye line, shoulder, belt, crotch, knee; head width; hand size. Build to those numbers. **[seen]** The same character went from "funny head", four times
  refused, to loved in one pass when it was measured and not imagined.
- Look up the real thing for what you have not built before: how a bow is held, how a strap is fastened, how a wing folds.

### 3. Big shapes
- Balls, tubes and boxes only; one grey. 5-15 pieces.
- Fill it black (`shape.png`): can you still tell what it is and where it looks? If not, exaggerate: bigger head, broader shoulders, a longer
  horn. Real proportions look thin and weak in a small picture.
- Shape speaks: round = harmless, square = heavy, points = dangerous [read].
- Avoid perfect balls for heads (reads childish [seen]) and perfect symmetry (reads like a toy). Cheeks widest under the eyes, front flatter than a ball.
- **User look 1 happens here.**

## Good

### 4. Medium shapes
- Each part is **at least three pieces** that a real maker would have made: arm = sleeve with a turned hem + guard + hand with fingers;
  leg = cloth over the knee + strap + boot with sole and heel; belt = band + buckle + pouch [seen].
- **List the clothes before building, and build each as a piece**: undershirt, tunic, armour, belt, gloves, boots. No garment is colour on the body, and none
  stops at the side seam because the camera was in front [seen]. Test: hide the body; the clothes must still stand there as clothes, front and back.
- Say for every piece **what holds it on**. Strap, nail, sewn seam, root. If you cannot say it, it will look afloat.
- Design the back as its own picture: one big shape there (pack, quiver, spine, mantle).
- A little uneven on purpose: one shoulder plate, one torn hem.

### 5. Colour and small detail
- One main colour, one second, **one small bright accent on the part to watch**. Two or three flat steps of light, the shadow a cooler or redder
  hue, not just darker.
- Lighter and stronger toward head and chest, quieter toward the feet.
- Detail in few places, big areas calm. At game size stitching and thin straps turn to dirt; edges, buckles and cuffs read.
- Turn the picture grey: does it still stand out from the ground?
- Thin things vanish at game size: draw them thicker than real (about a third more for staff heads and blades [seen]).

### 6. Skeleton
[skeleton.md](skeleton.md): where each joint goes, creatures, hands and weapons, helpers.
- People: use a ready skeleton with a free licence and its moves, and shift its **joints** to your body. Creatures: a handful of own bones.
- How strongly each point follows each bone: by rule (a soft change round each joint), **not copied from the nearest skin**, which ties a
  collar to the arm [seen].
- Hard things (armour, buckles, horns) follow **one** bone only, or they bend like rubber.
- Test before any real move: arms straight up, arms crossed, deep bow, sitting, twist: `check.sh ... --stress` does it and draws them.

## Professional

### 7. Movement
[motion.md](motion.md). Its own way of standing, walking, hitting, being hit and falling. Two sides, five moments, every clip. Anything that strikes, casts or dodges: [combat.md](combat.md) too.

### 8. Effects
[vfx.md](vfx.md). Body first, timing second, light and sparks last. Its own picture, then the look test from four directions.

### 9. In the real game
From the first model on, not at the end. Normal size, normal camera, moving, next to the hero and in a crowd, on the ground it will stand on. Things look
**pasted on** when one of four is missing: the same light, the same kind of shadow, a dark patch at the feet, the shade of the place [seen]. Check
the frame rate before and after.

## Master

### 10. The master's pass
Come back with fresh eyes, and only then:
1. Squint, or look from two metres: where does the eye go first? It should be the one idea.
2. Turn the model upside down or mirror the picture: errors you got used to jump out.
3. **Take away.** Remove the weakest detail. If nobody would miss it, it stays gone.
4. Put it beside the best thing in the project, then beside the reference, at the same size. Name the one biggest difference. Fix that one.
5. Life: weight that shifts, something loose that arrives late, a look toward what matters.
6. Everything that was ever complained about on this or a similar model (`faults.md`): look for each, again.
7. Speed: triangles, materials and bones within the budget; far copies simpler.

Stop when the biggest remaining difference would not be seen in play. Then **lock it** and write that down.

## Budgets when the project has none [craft]
Seen small and many at once: prop 200-2k triangles, monster 4-15k, person 8-25k, boss 25-40k. One or few materials each.
