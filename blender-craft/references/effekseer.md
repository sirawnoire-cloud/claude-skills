# Effects with Effekseer, from a plain blow to a boss

Effekseer is a free program for game effects, with players for the web, Unity, Unreal and C++. You write the effect as plain values, its command line turns it into a file the game plays; **the user never has to open it**.
Everything in [vfx.md](vfx.md) (three acts, dark twin, colour carries it, warnings) holds here; the tool alone makes nothing beautiful. Ready-made samples were the weaker choice: one made for the skill's own picture won [seen].

## How much of the game
The user decides: only great moves and bosses, or **every effect**. Ask before the first use in a project: it is a new part of the game (player about 0.4 MB packed, plus the effects: a great skill 0.6 MB, a plain blow 0.03 MB).
- A skill is made **whole** in it, gathering and caster's light included. Half old, half new looks glued.
- **Everything in Effekseer does not mean everything grand.** If each blow roars, no skill is great:

| Size | For | Layers | Lasts | Example |
|---|---|---|---|---|
| small | plain blows, arrows, being hit, footsteps | 3-5 | up to 0.3 s | `templates/hit.py` |
| middle | ordinary skills, healing, buffs | 6-10 | 0.5-1 s | between the two |
| great | each class's great skill, bosses | 10-20 | 1.5-3 s, three acts | `templates/effect.py` |

- **Warnings on the floor**: their edge stays drawn by the game from the rule itself, so it is never wrong by a step. Effekseer may decorate inside it.

### Reworking a whole game, in this order
1. List every effect: who makes it, what it is for, its size, its hit time, how often at once. Nothing may be missing: being hit, dying, healing, level up, item drops, doors, auras.
2. **One class first, one effect of each size**, filmed in the game beside the old ones. The user chooses here; a wrong taste costs three effects, not a hundred.
3. Write down what won: outline, number of tones, tempo, the colours of each class and element. Shared pictures (glint, ray, ring, smoke) in one folder; each class adds its own sign.
4. Then class by class, monsters and bosses after them. Each batch: fx.sh, a clip, the user's word.
5. The old drawing of an effect stays until the new one has won, then goes, or the game carries both. If a file fails to load, the blow must still be seen: keep one plain flash of the game's own.
6. Load what this map and these classes need, not all at the start.

### Is it fast enough
Measured alone in a small window on one M2 Mac, update and draw with the graphics chip, usual / slowest 5% (one picture has 16 ms for everything): 40 blows at once 1.5 / 1.8 ms in Chrome, 1 / 2 in Safari, 4 / 13 in Firefox; 100 blows 2.7 / 3.3, 3 / 5, **10 / 58**; 40 blows + 5 great skills 1.7 / 2.9, 2 / 4, **5 / 31**. So: cap what one screen plays (about 40; the player's own and bosses' first, others' plain blows dropped first), and measure in the real game, in Firefox and on the weakest machine it must run on.
The player holds 4,000 pieces at once and then silently draws no more; 100 blows took 1,250. `getRestInstancesCount()` tells what is left.

## Set up, once
1. Program: github.com/effekseer/Effekseer/releases, the one for this computer. Compare its hash with the release page. It may run from any folder: `EFFEKSEER=/path/Effekseer.app`.
2. Player for the game, same version as the program (web: `EffekseerForWebGL...zip`, needs `effekseer.js` and `.wasm`). MIT; the program's own samples are CC0. Write both into the project's list of licences.

## Make
A great skill, step by step; a small one is the same without the three acts.
```bash
cp ~/.claude/skills/blender-craft/templates/effect.py PROJECT/effects/dawn.py      # a whole example in three acts: read it first
~/.claude/skills/blender-craft/scripts/efk.sh PROJECT/effects/dawn.py              # writes .efkproj and the playable .efkefc, about 2 s
```
1. One sentence: what is its picture (vfx.md, "Draw its name")? Take the class's own sign and colours from the game's code or art.
2. **Time from the rule**: cast + flight in frames = `HIT`. What gathers ends at HIT, the signature begins there.
3. Draw the pictures in code: few flat tones, clear edges, colour inside. Soft photo smoke does not fit a toon game.
4. Layers from the floor up: dark twin (paint) -> body (paint) -> a little light -> thin white heart -> edge (fire, waves) -> sparks.
5. Look at 8 moments **in the game's renderer with real figures**, beside the old effect, then at full speed.

## What went wrong, and why [all seen]
| You see | Because | Repair |
|---|---|---|
| everything plays at once from the start | the start frame sits in an old place of the file, newer versions ignore it silently | `node(at=)` writes the right one (`Generation`); do not hand-write it |
| no dark edge, every layer in the picture's own colour | the layer's colour sits in an old place of the file and is ignored silently | `node(color=)` writes the right one; look for the dark twin in the first sheet |
| a cut does not turn with the blow | a picture that faces the camera ignores `setRotation` | let it lie (`rot=FLAT`), turn the handle; look from four sides |
| a recoloured effect is muddy | `setAllColor` multiplies: orange times blue | one file for each colour, the colour is a constant in the script |
| what should lie on the floor stands up | a picture that faces the camera ignores its turn | `bill=FIXED` (set by itself with `rot`) |
| the whole place turns white | many `add=True` layers on top of each other | body as paint (`add=False`), light layers with alpha under 130, white only in a thin heart |
| a dark sign covers the bright one | layers are drawn in the order of the list | dark twin first |
| flames look like drops or commas | short and wide, or fading while still wide | start narrow, grow tall, thin out to nothing instead of fading |
| a flat cut edge at the floor | a picture facing the camera sinks into the ground | stand it on its foot (`quad`), or move it up and toward the camera |
| a white square | picture missing | efk.sh says so |
| the pillar just vanishes | faded all at once | let it close to a thin line |

## Play it on the web (three.js)
```js
effekseer.initRuntime('effekseer.wasm', () => {
  const fx = effekseer.createContext(); fx.init(renderer.getContext());
  const dawn = fx.loadEffect('effects/dawn.efkefc', 1, () => { /* ready: load at the start of the game, not at the first cast */ });
  // at the cast:       const h = fx.play(dawn, x, 0, z); h.setRandomSeed(7);      cast broken off or caster dead:  h.stop()
  // every frame, AFTER renderer.render(scene, camera):
  fx.update(dtSeconds * 60);
  fx.setProjectionMatrix(camera.projectionMatrix.elements); fx.setCameraMatrix(camera.matrixWorldInverse.elements);
  fx.draw(); renderer.resetState();
});
```
- It is drawn **after** the scene: walls and bodies hide it rightly, but the game's fog, outline and pixel look do not touch it. If the game draws into a target of its own first, draw the effect into that same target.
- `setRotation`, `setScale`, `setSpeed` on a handle make a variation without a new file; `setLocation` every frame lets it follow a body. One long frame must not jump past the hit: start the effect by the game's clock.
- Not in the web player: soft edges of smoke against the ground; heat shimmer needs extra work.
- A crash "float unrepresentable in integer range" has been reported for 1.8 players. 1,600 plays each in Chrome, Safari and Firefox on one Mac did not show it. Play yours a thousand times in every browser the game supports, and on a phone if it runs there.

## Done when
fx.sh passes (photograph it in the game's effects room like any other), the same cast twice in a row is clean, five at once keep the speed, the cast broken off leaves nothing behind, and the user has seen the clip: old beside new, full speed twice, then slowed to a third.
