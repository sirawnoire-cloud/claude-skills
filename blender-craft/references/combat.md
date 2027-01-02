# Fighting moves

How one blow, a chain and a skill look and join, and how the picture stays true to the game's rules. The rules themselves (damage, balance, cooldowns) are **not** made here.
[seen] = learned on a real project, [craft] = common practice: starting points, tune in the game.

## First: read the game's own rules
Look for the combat document and the table of moves (`grep -riE "cooldown|contact|hit|reach|cast"` in docs, data and code). Write down for each move: how long, **when it hits**, how far, how many targets, can it be cut
short, what follows. Those numbers win. None there? Propose them as a plain sentence ("ฟันโดนเร็ว แล้วค้างนิดนึง"), mark them as a proposal, never slip them in. If you find rule and picture apart, say it; do not change a rule to suit a clip.

## The four parts of a blow

| Part | In plain words | The picture's duty |
|---|---|---|
| **ready** | เงื้อ | tells what is coming; for a foe long enough to dodge |
| **blow** | ตี | the damage falls **inside** this part, at or just after the fastest moment |
| **hold** | ค้าง | the weight arrives; the hit freeze sits here |
| **return** | กลับท่า | the price for a big blow; the only part that may be cut short freely |

Times: table in motion.md. A strong move costs a long ready **or** a long return; both short means it looks free, both long means it feels stuck.

- **One clock.** The game's hit moment decides; the clip is stretched part by part so that its blow lands on it, not the other way round. Faster attacks: shorten return first, then hold, then ready; the blow itself hardly.
  Below about 60 % of the time use a shorter clip, not a faster one [craft].
- **Reach**: at the hit moment the weapon's end is where the game says it hits. If the rule reaches further, step in, lengthen the lunge, or let the effect carry the rest; never hit with nothing there.
- Several hits: a visible blow for each. One swing with three damage numbers needs three beats in the effect.
- Shot or spell: it leaves the hand at the end of the arm's stroke; it hits when it **arrives** (distance / speed).

## A chain
1. **The end of one is the ready of the next.** Right-to-left ends on the left; so number two comes from the left. Write the chain as one line of the weapon through the air before posing anything.
2. Each different in direction **and** rhythm: quick, quick, slow and large. Three times the same swing mirrored is one move.
3. The last one is the full stop: biggest shape, longest hold, longest return.
4. **Two ways out of each**: to the next blow (from the hold), and to standing (a separate end of the clip). Going back to standing between blows is what makes a chain stutter.
5. Feet: each blow moves a foot, or none does. Feet that swap in the blend slide. The gap in the check's "joins" must be small for feet as for hands.

## Cutting in: when a move may be broken off
- Mark in each clip: **from here** a dodge may take over, from here the next blow, from here walking. Usual order [craft]: dodge earliest, next blow at the hold, walking at the return. Before the hit only what the rules allow.
- A key pressed a little early is remembered (100-200 ms [craft]), or the game feels deaf.
- Blend: into an attack 40-60 ms, into being hit 0-30, into a dodge 30-50, back to standing 150-200 [craft].
- Blend from the pose the figure is **in**, not from the start of the clip. A cut that lands in the middle of a turn: go the short way round.
- What hangs on the clip (trail, sound, weapon in the other hand, a prop) must be ended by the cut too. Most "ghost trails" are this.

## Striking while moving
- Legs from the run, everything from the waist up from the blow; the waist shares half and half, or the figure breaks in two there.
- Works for light blows, throws, quick shots. Heavy blows need the feet: slow him, or root him, as the rules say.
- Legs follow where he **goes**, chest faces the foe; past about 90 degrees between them play the run backwards or sideways.
- The hips' up-and-down stays with the legs; the blow gives only its turn.

## Who moves the figure
- **The game** moves it (the clip stays on the spot): best where the server or a grid decides. Then a lunge in the picture leans and steps but its middle comes back, and the ground it covers equals the game's.
- **The clip** moves it: only if the game is built to read it. Never half and half: he slides, or snaps back at the end.

## Being hit, dying, dodging
- Three sizes: a twitch laid **over** what he does (plain hits, he goes on), a stagger that breaks his move (only when the rules say so), a fall with getting up. Playing the full stagger at each small hit makes everybody a puppet.
- Direction: the struck side goes first, away from the blow. Front and back at least.
- Dodge: leaves in the first picture, low, long, ends in a crouch from which a blow can start. The time in which he cannot be hit = the time in which the body is visibly fast and low.
- Block: small and stiff, pushed back a little, sparks where the weapon met. Death can start from any pose.

## From a skill's rule to its move
1. The rule in one plain sentence: who, what, how far, how strong, what it leaves behind.
2. **What does the body do that no other skill of this class does?** (turns over the foe, slides under, plants the staff.) Write it before the effect; name and black shape must be enough to tell it.
3. Size by rank: plain attack small and quick; ordinary skill one clear shape; the great one a long ready, one still moment, a wide end.
4. Same class, same family: thief low, from the hip, off the line; smith wide feet, the weapon pulls the body; mage upright, hands lead, robe follows; archer sideways, still head. Then each skill breaks **one** habit of the family.
5. Spells in three clips when the cast time can change: raise (once), hold (loops, alive), release. Never one stretched clip.
6. A skill that lasts (whirl, beam): in, loop, out; the loop's turn = the rhythm of the damage.
7. Shape says what it does: a cone sweeps, a line thrusts, a ring spins or stamps, a buff opens the chest upward, a curse points.

## Foes
- Its warning is a **pose**, not only a mark on the ground, and a different one for each attack, so the player learns it.
- **Every great attack its own black shape**: an arm sunk in the ground, shut like a ball, spread wide, a leg lifted. Names and colours do not replace that [seen].
- The longer the ready, the stronger the blow. A lie (it waits, then strikes) only for bosses, and at most one.
- After a big attack an honest opening: bent, stuck weapon, panting.
- In a crowd, no two begin in the same picture.

### A great fight, before it is called done
- **Film the real game, picture by picture**, not only a room built for looking: leftovers of the cast before, smoke and helpers that read as something else showed only there [seen].
- Include the same attack twice in a row, two different ones back to back, and the change from one stage of the fight to the next.
- Marks on the ground, blasts and beams: vfx.md, "Warnings, wide areas and beams".
- An attack that loops or changes shape by stages: film the **whole set** once, and lay about 12 pictures in a row, large. A fault in one stage of seven passed two looks at thumbnails [seen].
- **Filming that does not lie**: let the creature appear once, remove it, then film, or its model may still be loading and the body is missing. At most three browsers filming at once on one computer: more made good timing look bad (gaps of 480 ms instead of 50).
  Black pictures can be ones the renderer skipped. Cut clips by the recorded clock and the start of the next attack, or a sheet ends in a frozen picture [seen].
  Write nothing into the folders a running development server watches: the page reloads, the film fails, and the **old** pictures still lie there like a result. Look at their times [seen].
- Sounds: a limit of length for each, held by a test; a bell's natural ring ran 2 s over [seen].
- A monster with new moves may have been some test's example of an **old** rule. Point that test at another monster that still uses the rule; do not delete it [seen].
- For the user: **one clip, every attack once, its name and how to escape it written on top.** Anyone can judge that without a technical word.

## Measured
Write a list beside the model, from the game's own numbers (a script that reads the game's data is best, then it cannot go stale). Times in ms **of the clip as it is in the file**; if the game stretches clips, convert.

```json
{"Cut1": {"contact": 260, "reach": 1.3, "next": ["Cut2", "Idle"]}, "Flurry": {"contact": [120, 240, 400]}, "Idle": {}}
```
```bash
~/.claude/skills/blender-craft/scripts/check.sh MODEL.glb --moves moves.json
```
| It says | Meaning | Repair |
|---|---|---|
| hit moment, too early / late | damage falls when the weapon is not striking | move the blow in the clip, or stretch its part; the rule stays |
| hit moment, reaches | the picture is shorter or longer than the rule | step in; lunge; longer trail |
| joins | the next move starts elsewhere | rule 1 of the chain; clips called Cut1, Cut2, Cut3 are compared even without a list |
| grip | the weapon slides out of the fist | parent it to the hand's place; meant only when thrown |
| skip, NOT checked | no list, or weapon in another file | say so to the user; check on a file with the weapon in the hand |

It measures the file, not the game: freezes, blends and stretched times are only seen in the game. So at the end, in the game, slowed to a quarter: one plain chain, one skill cut by a dodge, a blow on the run, being hit in the middle of a skill.
