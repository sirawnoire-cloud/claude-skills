---
name: blender-craft
description: >
  Make 3D for games in Blender (characters, monsters, NPCs, weapons, items, props, buildings, maps), move it and give it
  effects, step by step from first shape to professional finish. Turns plain words into the right technical fix, and
  measures a model or a whole map before showing it. Use when making, fixing or reviewing any 3D model, map, rig, pose,
  animation or game VFX: "make a monster", "model a character", "build a map", "the arm goes through the body",
  "looks weird / stiff", "the hit feels weak", "the hair floats"; Thai: "ปั้น", "โมเดล 3D",
  "ตัวละคร", "มอนสเตอร์", "แผนที่", "ฉาก", "ไอเทม", "ท่าทาง", "อนิเมชั่น", "เอฟเฟค", "ดูแปลกๆ", "จมเข้าไปในตัว", "ลอยๆ", "แข็งๆ", "ไม่มีแรง", "กระดูก", "ท่าตี", "คอมโบ".
  NOT for web UI (ui-craft), charts (dataviz) or 2D-only pictures.
---

The user has good eyes and no technical words. You have the words and, without help, poor eyes. This skill trades one for
the other: you translate, build and look properly; the user only ever says what they like.

**Project rules win.** If the project has its own 3D or animation skill, style guide or build scripts, read them first. Its look, numbers
and tools apply; this skill adds the order of work, the gates and the check. Never start a second style or a second toolkit.

## How to talk with the user

This is half of the job. Read [references/plain-words.md](references/plain-words.md) whenever a request or complaint comes in.

- **Their sentence is the brief.** Work out the technical how yourself. Never answer with a list of technical options, and never
  ask them to choose a method, a number or a tool.
- **Say back what you understood** in one or two plain sentences, as something they would *see* ("แขนจะไม่จมเข้าไปในอก
  ตอนยิง ทั้งมองจากหน้าและหลัง"), then work. A wrong guess is cheap to correct there.
- **Ask with pictures, about taste only.** At most one question at a time: two or three rough shapes side by side, A / B / C, and
  which one you would take. Not "what topology / how many polygons / what style".
- **A technical word needs its meaning beside it** the first time, or leave it out. One new word a reply at most.
- Answer in the user's language.

## The law of building

It holds for **everything**: a person, a monster, a sword, a hat, a crate, a town.

1. **Bare base first, accepted alone.** No layer goes on a base that is not right; it would only hide the fault until later.
2. **Then its one sign**, then what lies on it, then life. One layer at a time, each judged before the next.
3. **Every piece grows out of, or rests on, what is under it.** Nothing floats, nothing is painted on.
4. **Judge it in its place**: hair on the head, hat on the hair, sword in the running hand, loot on the dark ground, house in its street; through the game's camera, from behind too. Alone on the table proves nothing.
5. **One accepted, then the family**: same method, own numbers, another black shape for each.
6. **Base changed? Everything above it is tried on again.**
7. **Refused twice: start from a real finished one** with a fitting licence, or from a new picture. Do not turn the same screw.

| | Person | Monster | Item, prop | Place |
|---|---|---|---|---|
| bare base | bald bare body | body without horns, fur, plates | main mass | ground and ways, grey boxes for houses |
| its sign | face | the part that hurts, eyes | the end that works | landmarks |
| on top | hair, clothes | horns, fur, armour | fittings, trim | houses, trees, stones |
| life | posture, moves | its own gait and blows | wear, how it is held or lies | light, people, small things |
| **read** | [build.md](references/build.md) | [monsters.md](references/monsters.md) | [items.md](references/items.md) | [place.md](references/place.md) |

## The ladder

Ten rungs, basic to master. Details, and what "good" is on each rung: [references/ladder.md](references/ladder.md).

| | Rung | Go on only when |
|---|---|---|
| 1 | **Know it**: who, how big, seen from where, one idea | the brief fits in five lines |
| 2 | **A picture to follow**, measured | there is a picture the user approved, and its numbers |
| 3 | **Big shapes** only, grey | **user look 1**: the black shape says what it is, from 8 sides |
| 4 | **Medium shapes**: every part made of real pieces | no part is one plain tube; the back is designed too |
| 5 | **Colour and small detail** | it reads at game size; calm areas are left calm |
| 6 | **Skeleton** | nothing tears or sinks in the extreme poses (`--stress`) |
| 7 | **Movement** | each key pose passed beside a real picture; every clip seen from two sides; blows land when the game says |
| 8 | **Effects** | the hit is felt with the sound off, and the skill's name can be guessed from its picture |
| 9 | **In the real game** | seen there at normal size, beside its neighbours |
| 10 | **Master's pass** | every item of the brief and every past fault ticked, one by one |

Rules of the ladder:

- A build script may climb 4 and 5, or 6 and 7, in one go, but each rung's question is still answered on its own at the gate. Rung 3 always stands alone.
- Something in disguise (a chest that bites) is judged at rung 3 by the shape it **reveals**, not by the one it hides in.
- **Never skip up.** A weak big shape cannot be rescued by detail, and moving a badly built part only shows it from more sides. When
  something is wrong, go **down** to the rung where the cause is and fix it there. Do not push it away with an offset.
- **Things without a skeleton** (prop, building, weapon) skip 6 and 7. A place climbs by the order in place.md: its rung 3 is the bare ground, walked in the game. A small fix enters at the rung of its cause and still passes the
  gate after it.
- **User look 1 is the cheapest correction there is.** Show rung 3 as a sheet, with one question, before spending on detail. If they
  told you to decide alone, pick, say what you picked, and go on. No picture and nobody to ask: write the numbers yourself, make two or three
  grey versions, take the best.
- A family (several monsters, a set of weapons): bring **one** to rung 9, get it accepted, then make the rest in that style. Each
  one still gets its own shape and its own moves; never paste one's moves on another.

Fill `templates/brief.md` at rung 1 and keep it beside the model's build script. How to build the shapes, and Blender's traps:
[references/build.md](references/build.md). Skeleton: [references/skeleton.md](references/skeleton.md).
Movement: [references/motion.md](references/motion.md). Attacks, chains, skills, dodges: [references/combat.md](references/combat.md) as well. Effects: [references/vfx.md](references/vfx.md); grand ones, or all of a game's effects anew: [references/effekseer.md](references/effekseer.md).

## The gate: measure, then look

After rungs 3, 4, 5, 6 and 7, and before the user sees anything:

```bash
~/.claude/skills/blender-craft/scripts/check.sh MODEL.glb --out DIR --budget 15000 --elev 50 --px 96
#   --elev  how steeply the game's camera looks down (0 = side view)      --px  its height on the player's screen
#   --ref picture.png     is it the shape of the approved picture?        --prev old.glb   old over new, same angles
#   --ref-pose Shoot@0.4  with --ref: compare this moment of a clip with a picture of the real pose (--ref-yaw 90 = from its left)
#   --against other.glb   can the two be told apart as black shapes?      --clips 'Run|Attack'   only these moves
#   --stress  bends the skeleton to its limits (rung 6)    --moves moves.json  does the damage fall when the weapon lands? do moves join? (combat.md)
#   --floating-ok halo    parts that are meant to float    --hover  it flies    --color-prop NAME  colours kept in a custom property
~/.claude/skills/blender-craft/scripts/check.sh --measure picture.png     # rung 2: widths by height, and colours
```

"unrecognized arguments"? The script is older than this page (pages update themselves, scripts do not): tell the user, run the skill's installer again.

It opens the model in a Blender without a window, never saves it, and leaves an open Blender alone. If Blender is missing it says so:
then report the model as **not checked**, never as fine.

A whole place has one too, `scripts/scene.sh SCENE.json|WORLD.glb`: unreachable spots, things that float or block the way, where the hero is hidden, twins, empty screens. [references/place.md](references/place.md).

Effects have a check of their own, `scripts/fx.sh`: it reads pictures the game takes of itself and finds effects that are too early, on the wrong side, all white,
in the way, alike. How to feed it: [references/vfx.md](references/vfx.md). Run it after rung 8 on **all** effects, not on the one that was named.

1. **FAIL: fix it.** **WARN: fix it, or write down why it is meant** (a dead body may sink into the ground).
2. **Then open every sheet it lists and look, one by one.** The numbers cannot see ugly. `turn.png` (8 sides, twice), `shape.png`
   (black, coloured and grey, at game size), `moves/NAME.png` for each move (front, side, game camera, from behind, black). Ask of each picture: *what would the user point at?* Write down **all** faults first, then
   fix them in one batch. Zoom into anything smaller than a thumb: re-render it large rather than guess.
3. The plain grey-lit sheets are for shape. Colour, outline and light are judged in the game's own renderer.

**When the user sees something the check passed**, the check has a hole. Say so, measure that thing from now on (a project test
if it is special to the project), then fix the model.
**A new test must be seen failing**: switch the repair off and run it. One that still passes tests nothing.

## Showing it

- Go through the brief and the user's list **line by line**, looking at each on the picture they will see. Bar: *would a stranger see it in
  one second?* "The number is right" is not a yes. A line you did not look at is reported as not checked.
- One sheet, old over new (`--prev`), parts numbered so they can say "ข้อ 3". Then: what is done, what is still weak in your own
  eyes, one question if there is one.
- Never say "done" for a part that looks the same as before.
- Hair, clothes or posture changed: add a **turning clip**, standing and running side by side. It showed faults that eight still pictures had not.

## When it comes back

1. Copy every point, in their words, into the fault list (`templates/faults.md`, kept in the project). Add the faults **they did not
   mention** that have the same cause, and the same fault on the model's brothers: the user names one class or one monster as an example, you check **all** of them.
2. For each: translate (plain-words.md) → the cause → the rung. Same symptom twice means the first cause was wrong: look for another, do not
   turn the same screw further.
3. Fix all in one batch, gate, show again. What was accepted is **locked**: it must look the same in the before-after sheet.
4. **Second refusal of the same part:** stop patching. Rebuild that part from rung 2 with a new picture, start from a real finished one with a fitting licence (build.md, "Things from others"), or offer to cut it. Say plainly
   which you advise.
5. A lesson that would help any project belongs in this skill: tell the user **at the end of that piece of work, before the next one starts**, never "when there is time", and offer to add it (they publish it, every machine gets it).

## The wrong turns this work invites

- **Modelling from imagination.** The largest jump in quality came from measuring an approved picture instead.
- **Research that stays text.** Reading ten pages and then inventing the angles gives an odd pose. Start from recorded motion, look at real pictures, write the pose card,
  and lay your pose beside the picture (`--ref-pose`); see [references/motion.md](references/motion.md).
- **Legs from life, arms from fantasy.** A real run with both hands nailed in the air. Holding at rest, on guard and on the run are three different poses: motion.md, "Holding things".
- **A move without its rule.** Numbers of a fight (when it hits, how far, what may cut in) come from the game's own document and data, never from the clip. Damage and balance are not this skill's work.
- **Hair like a lid.** Built on a bigger egg than the skull: build.md, "Hair".
- **Only the front.** Flat backs, armour that is armour from one side only.
- **Thumbnails.** A fault you cannot see at 200 pixels fills the user's screen.
- **Paint instead of parts: forbidden.** The tempting shortcut is to colour the front of the body and call it a shirt. Every garment, plate, belt,
  glove and boot is a piece of its own: thickness, a hem you can see at neck, sleeve and bottom, and it goes **all the way round**. Only
  what is skin in reality (face, tattoo, belly, stripes) may be colour. The check says "painted on"; for clothes the answer is never "it is meant".
- **Two parts at the same depth.** They flicker and eat each other. Either clearly above or clearly joined.
- **"Fixed", said from a passing number.** The most expensive sentence in this whole list.
- **Everything special.** One big idea a figure, the rest quiet; the same goes for effects.
