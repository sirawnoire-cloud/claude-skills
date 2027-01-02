# Effects

An effect makes a moment readable. Body, weapon, light, sound and camera agree on **one instant**: the contact.

## Order of work
1. One sentence: what is it, who does it, how strong beside the others? One main shape, one main colour, one small accent.
2. The **body** has its own move. Effects on a borrowed move look glued on.
3. Time the contact. Hang everything on it.
4. Only then shapes and light, biggest first. Look at it in slow motion: six moments, large.
5. In the game, in a crowd, on the real ground. Turn the sound off: is the hit still felt?

## Making it beautiful
Correct timing makes a skill *felt*; this makes it *remembered*. Learned by redrawing a real skill until it held up [seen].

1. **Draw its name.** Every skill has one picture that no other skill has: "twin fang" bites with two teeth, "last lamp" puts the light out. Say it in one sentence before drawing.
   White needles, a star and a ring on the ground fit every skill, so they belong to none. Cover the name: can a stranger guess it?
2. **Three acts**: a stroke that leads the eye in, the signature picture on the target, the remains. One instant with everything in it is a pile.
3. **A shape with a big belly and a thin end.** Hooks, teeth, petals, waves: thick to thin, curved. Straight bars and even rings look like signs.
4. **Colour carries it, white only accents.** Most of the area is the strong main colour, a thin near-white core, a dark edge. An all-white effect has no colour and no volume.
5. **A dark twin behind.** The same shape, a little bigger and nearly black in the main colour, under the bright one: depth, and it reads on dark **and** light ground.
6. **One family a class**: its own two or three colours and one form language (thief: thin hooks and smoke; smith: heavy blocks and sparks). Shared flashes take the skill's colour too.
7. **It leaves well**: bright to main to dark, eaten from the tail, slivers that fly on the way of the cut, last a wisp. Never everything gone in one picture.
8. **Half as many shapes.** Take one away; if nobody misses it, it was noise.

Then the look test, large, about seven moments (start, stroke, contact, signature, peak, breaking up, last):
- struck to the **right, left, toward and away from** the camera: shapes made for one side turn up behind the hero's back on the other
- on dark and on light ground; on a small and on a large target; can the target still be seen at the peak?
- all skills of the class in one sheet: any two alike? is the plain attack the quietest?
- old over new, numbered, for the user. Something looks like another thing (teeth like rabbit ears)? Change the shape, not the glow.

### Measured: `fx.sh`
```bash
~/.claude/skills/blender-craft/scripts/fx.sh SHOTS.json [--only 'regex'] [--out DIR]
```
The game photographs itself; the check reads the pictures. It finds: nothing to see, behind the striker, misses the target, strongest at the wrong moment, vanishes in one direction,
hides the target, crowded, all white, hard to see on a ground colour, lingers, gone at once, no reaction, dangerous flicker, two skills alike, plain attack too loud. FAIL: fix. WARN: fix, or write down why it is
meant (ice stays because it holds him). **It cannot see ugly**: open every `fx-*.png` it lists and ask of each row whether the name can be guessed.

- **The project has a script that takes the pictures?** Run it after every change to an effect, a move or a class colour; without `--only` before a release.
- **It has none? Write one first**, once; it pays back with the second effect. A page or scene of its own, no player, time stepped by hand, a fixed seed. For each act and each of four directions,
  about 48 moments 33 ms apart, each drawn four times: whole | effects hidden | the struck one alone on #00ff00 | the striker alone on #00ff00. The exact layout is at the top of `scripts/fx.py`. Let it list the acts from
  the game's own data, so a new skill is checked without anybody remembering it: every skill, plain attack, monster move, heal, level-up, death. Do not write into a folder a running game watches.
- Exit 0 nothing or warnings, 1 FAIL, 2 could not run. "Could not run" is never "fine".

- **Does the room show what the game shows?** If it steps time faster than it draws, changes to particles between two pictures can be lost and effects look weaker than they are [seen]. Draw after every step, or let the
  changes add up until the next picture; compare one effect with the real game before judging any.
- A page for looking that lives in the game's own development server can make open pages reload when its files change. Do not run it beside browser tests: they fail without a fault [seen].

Work in the project's own effects room and with its own drawing code when it has them. Or, once the user agrees, with [effekseer.md](effekseer.md): for great moves only or for every effect of the game.

## Basic to master
1. **Stop at the hit**: both bodies freeze 35-60 ms for a plain hit, about 100 strong, 140 critical; the one hit trembles and is pushed when it ends.
2. **Flash** on the one who is hit, one or two pictures long.
3. **Trail** along the weapon's **real** path, sharp at the head, frayed at the tail. Not a ready-made arc.
4. **Bits** that say what was hit: splinters, leaves, sparks, fur. Start them about 45 ms late so the flash is seen.
5. **Three steps of life**: fast start, peak in the first quarter, quiet end. Flat styles break up into holes; only light fades.
6. **Three sizes**: one big and slow, some medium, many small and fast.
7. **Three colours**: hot middle, main, darker edge. White only at the instant of contact.
8. **Camera**: a small knock in the direction of the blow, for strong hits only.
9. **Warning on the ground** for attacks the player must leave: the real reach, no more, no less.
10. **Quiet by rank**: the plain attack is the quietest thing on screen, so the great skill can be great.

## Warnings, wide areas and beams
- **The mark on the ground and the rule are one formula.** Draw it from the same function or data that deals the damage, and let a test compare the two cell by cell. Marks drawn by hand drift away from the rule [seen].
- **Nothing outlives the next warning.** A blast still burning when the next mark appears hides it: its length is at most the gap between two casts, taken from the game's data. Same for the mark itself: a new cast takes the old one away. Test two casts in a row [seen].
- **Fog, poison, fire over a wide ground**: one layered, moving ground shader, not many solid puffs. Puffs in two tones need tones close together, or they look like camouflage cloth [seen].
- **A beam that sweeps** while the rule strikes in steps is drawn as one beam gliding between the strikes, standing exactly on each strike at its moment [seen].
- **Helpers and ghosts seen small** need a face, eyes and legs. A head on a cone is a chess piece [seen].

- **Draw it in the shape of the rule.** A round ring over a square danger zone is wrong at the corners; round a square *safe* place it makes people stand in the danger [seen].
- **Cut big effects off at the edge of the danger**, or they cover the one safe gap [seen].
- **No decorative rings while it winds up**: they read as an attack. What gathers must also stop when the caster dies, is interrupted or begins something else [seen].
- **Danger and "stand in here" on screen together**: the friendly one has its own colour **and** its own filling, not only another outline [seen].

## It reads as something else
All [seen] in a stylised game with a high camera. Ask of each effect: what would a stranger call this?

| Meant | Reads as | Because | Instead |
|---|---|---|---|
| fire | crystals | straight, faceted spikes | bent S-shaped licks, hot yellow foot, red tip, flicker |
| ghost fire | ice | pale blue **solid** pieces, whatever their shape | flat flame bits and smoke, nothing solid |
| wave | a slab; its white lip icicles | equal flat pieces, spikes for foam | each piece a hump with a long blue back; foam only as small blobs |
| pillar of light | an icicle | eaten away by noise | three whole beams one inside another; it ends wide first, the heart last |
| ray | a plank in the air | square cut end | runs out of the picture, or both ends are points |
| feather, flat blade | a lemon, a lantern | edge-on, or leaning toward a high camera | flat side to the camera, leaning away |
| water shield | ice blocks | built of stems | one bent sheet per plate, overlapping into a ring |
| burning or flooded floor | a bright carpet that hides all | bright all over | mostly dark, thin bright veins |

## Keep in mind
- Brightness order: effects, then figures, then things to use, then ground. Nothing that lasts may be bright.
- Fix a meaning for each colour (friend, foe, heal, poison) and keep it.
- The trail lies in the plane of the arm. A blow seen edge-on still needs some width.
- A light or spark "on the chest" is placed along the way the figure **faces**, not by a fixed offset: turned sideways it would sit behind the body. Look from all four directions [seen].
- Out of the ground: solid spikes that shoot up, overshoot and sink read far better than sprays of leaves or sparks [seen].
- What flies has its head where it is and its tail behind it, never past the shooter.
- No fast full-screen flashing (more than three a second is a danger to some people); offer a calm mode.
- Speed: few draws, a fixed number of particles that overwrite the oldest, short lives.

## Where to make it
Movement and hard bits (shards, rings, ghosts of a mesh) can come from Blender as a model with a clip. Glow, trails, sparks and smoke belong in the **game engine**:
Blender's particles and shaders do not travel through glTF. For a prototype in Blender, render a sheet of pictures, and say that it is a sheet.
**Grand, without drawing every shape in the game's code**: [effekseer.md](effekseer.md). It beat both the game's own drawing and a mixture of the two on a great skill, by the user's eye [seen].
