# Movement

## Order of work for one move
1. **The body question**: "would a real person (animal, thing) of this weight do it like this, for this long?" Answer it in one sentence before any keyframe.
   Where does the weight rest? What starts first? How far does it reach?
2. **Start from a real motion when one exists** (next section). Most odd poses come from inventing angles that a recorded body already knows.
3. **Look it up with your eyes** (the section after): real use first, then two or three games. End with a pose card, not with notes.
4. **Three key pictures**: get ready, contact, rest. Each must be readable as a black shape **and pass beside its reference** before anything lies between them.
5. **Time it** (below), then loose parts, then the gate.
6. Open the move's sheet (`moves/NAME.png`): front, side, game camera, game camera from behind, black shape; five moments each, the fastest and the furthest among them. Then at full speed in the game.

## Real motion first
Free recorded libraries whose licence allows it (for example the CC0 animation packs by Quaternius and KayKit; open the licence page) hold standing, walking, running, swings, falls. Take the hips,
legs and chest from the nearest real clip, and change on top only what this figure needs: the arms for this weapon, a lower stance, a slower weight. Write
from nothing only what no library has (creatures, odd weapons). Fitting to another body: move the joints, keep the bones' directions, scale hip travel by leg length.

## Research that reaches the pose
Reading "the elbow is held high" and then guessing an angle gives an odd pose with a good source. So:

1. **Get pictures, and open them.** An article is not a pose. Find photos, a frame-by-frame sheet or stills of the move, save them in the scratch folder and
   look at them with the image reader; from the front **and** from the side. If pictures cannot be reached, say so to the user, ask for one screenshot, and
   do not write "from references" about something you only read.
2. **Write the pose card** from the picture, one card for each key picture, all measured against the body, never "a bit forward":
   - which foot carries the weight, where the other one stands (in foot lengths)
   - hips and chest: turned how far, leaning how far, and are they turned against each other
   - each hand: beside which part of the body (chin, breastbone, hip), how many hand widths in front of it
   - each elbow: points where, above or below the hand
   - the weapon or thing: from where to where, which side is seen
   - the head: looks at what
3. **Build it, then read the card off your own picture** and compare line by line. A line that differs is a fault, unless the body forces it (short arms): then
   keep the *idea* of the line and write down what you changed.
4. **Put both side by side, same side, same size**: `check.sh model.glb --clips none --ref photo.png --ref-yaw 90 --ref-pose Shoot@0.4`. Turn the camera to match the photo. A
   different build lowers the outline number; judge the *lines*: spine, arms, legs, weapon.
5. **Do it with your own body in words**: go through feet, knees, hips, back, shoulders, elbows, wrists, neck. At each: could I stay like this for ten seconds? Where
   it would hurt or fall, it looks odd.

One pose that is right is worth more than ten sources. Bring that one to the user before building the whole set of moves.

## Basic to master
1. **Stand**: relaxed is not on guard. Shoulders down, weight on one leg, elbows bent. Breath about 2 s and small; the feet do not move. A shift of
   weight now and then, which **holds**.
2. **Walk and run**: a foot on the ground stays there. Speed of the clip = ground the step covers. Running has two moments in the air. The free arm swings against the legs.
3. **Get ready before every action**, the other way first. Big thing: long. Player's plain attack: very short.
4. **Chain**: hips, chest, shoulder, hand, weapon, one after another. A light weapon follows the hand; a heavy one pulls the body.
5. **Blow short, hold long.** The weight is in the wait before and the stop after.
6. **Arcs**: hands and points travel on curves; put a key **on** the path, not only at its ends. More than 180 degrees needs a key every 90.
7. **Late parts**: hair, tail, cloth, pouches arrive after the body and overshoot once.
8. **Own voice**: each figure and each weapon its own stance, step and rhythm. If two moves are the same as black shapes they are the same move; the check tells ("same moves").
9. **Be hit and fall**: struck part first, head last. The fall is with the weapon, not through it, and ends at rest with every limb down.
10. **Life**: looks at what matters, starts, leans into a turn. If the engine adds this, do not put it in the clip as well.

## Numbers to start from, in ms [seen; tune in the game]

| | ready | blow | hold | return |
|---|---|---|---|---|
| light weapon | 40-110 | 45-60 | 70-180 | 200-340 |
| heavy weapon | 120-180 | 75 | 170-270 | 400-440 |
| bow | 270 | 35 | 190 | 330 |
| ordinary monster | 120-270 | 45-90 | 80-180 | 260-460 |
| boss | 260-380 | 65-110 | 160-300 | 380-520 |

A warning the player must react to: 250 ms or more to see it plus about 400 to act, so 650 or more from first sign to hit [read]; the table's "ready" is for blows that need no dodge. Blend into an attack 50, back to standing 150.
A fall about 1 s.

## Creatures
- Blob: squash, stretch, squash, same volume. Four legs walking: back left, front left, back right, front right; running, the spine bends.
- Flier: the body bobs against the wing beat. Snake: a wave that travels from head to tail.
- Jaw, lid, chest that bites: at the widest moment both the eye and the teeth must be seen **by the game camera**; from above, an open lid hides its own inside. The snap itself
  is a few pictures long: let it lunge, and hold the shut pose.
- No real picture exists (a slime, a walking chest)? Take the nearest real thing for each part (a dog's bite, a sack that lands), write its card, and judge the black shape of each key pose.
- A part that pulses (heart, glowing sack): up to about 1.4 times its size; above that it looks pasted on [seen].
- It fights with what it has: horns push, tails sweep, a slime engulfs.
- It **keeps facing** the way it breathes or flies until the breath or flight is over [seen].

## Holding things

**Ask three questions, one for each state. They have three different answers**; one arm pose pasted on all three is why a weapon looks odd.

| | at rest | on guard | running |
|---|---|---|---|
| the question | could I hold it so for ten minutes? | could I strike or block this instant? | could I sprint so, without cutting myself? |
| knife, one or two | hands low by the thighs, points down or back along the forearm; or in the sheath | elbows bent close to the ribs, one hand ahead at chest height, one back by the hip; points at the foe | **arms pump as in any sprint**, knives low by the hips, blades turned back along the forearm |
| one-hand sword, axe, mace | point to the ground beside the leg, or on the shoulder | hilt at the hip or chest, point at the foe | the free arm pumps fully, the weapon arm half; weapon low and back, or on the shoulder |
| two-hand sword, hammer | point or head on the ground, or on the shoulder | both hands, before the hip | on the shoulder, or both hands low across the body; shoulders still turn with the step |
| spear, staff | upright, foot of it on the ground | both hands, point at the foe | one hand at the balance point, level beside the hip, like a hiker with a pole |
| bow | hanging low in the left hand | an arrow on, half drawn, pointing down | in the left hand, level, close to the hip; the right arm pumps |
| shield | hanging at the side | before chest and shoulder | close to the body, moves little; the other arm pumps |

[craft: starting points, not law. Check them on pictures like any pose]

- **The trap on a run**: taking a real run for the legs and then nailing both hands to one place in the air ("like wings"). The legs run, the top is a doll. Keep the recorded
  arms, add the weapon to the hand, and correct only what cuts into the body. The check says "arms: frozen arms".
- **Which way the blade leaves the fist** is the first thing to decide, before any arm angle: out by the thumb (cuts, points) or out by the little finger (turned over; lies along the
  forearm, reads as "thief", quiet on a run). Change it by turning the weapon in the hand, not by bending the wrist.
- Both points up and out while standing means "threat", not "at ease".
- **Empty hands at ease are open hands** hanging at the sides; fists up belong to a fight. Laying the weapon down while standing opens the hands too [seen].
- A knife longer than the forearm reads as a sword, and nothing in the pose will make it look like a thief's knife. That is rung 3, not rung 7.
- Look at it from the side and from behind too: a hold that is clear from the front can put the blade through the thigh.
- Weight goes to the ground, a shoulder or a belt; never into a bent arm for minutes. Big sword on the shoulder; two-hand weapons keep both hands on the run.
- The hand closes round the grip and the wrist stays believable (under about 75 degrees).
- **Arms that cross**: turn the chest first, then the elbow outward, then let the second hand go after the blow. Pulling the wrists apart comes last.
- Short thick (chibi) arms: hold things further from the body than a real person would, or they sink.
- **A longer stride (x1.25) makes the feet skate** unless the clip's ground speed changes with it: measure the slide [seen].
- **Arms held straight out in a sheet = a wrong clip name**, not a broken skeleton: some engines show the rest pose without a word [seen].
- **Another body, same clips**: lower shoulders make a downward blow bite deeper into the ground. Correct the angle of the blade, not the height of the hand, which the arm may not reach [seen].
- **A hand that cannot reach the shaft without going through the chest lets go**: resting on the raised knee it even looked stronger [seen].
- **A hand that must reach something** (mouth, horn, a held thing): give the solver a point in space; do not guess the angles [seen].
- **Mirrored arm**: once raised past the shoulder, the sideways turn changes its sign. Look at both arms, do not trust the mirrored number [seen].
- **A small thing that carries the story** (bell, flute, lamp): about 1.7 times its real size, and out to the side of the head [seen].
- Show the flat of a blade to the camera; edge-on it is a line.
