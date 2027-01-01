# Places: maps, towns, dungeons

The law of building (SKILL.md) for ground. A place is not a model to look at but one to **walk through**: judged from the game's camera, by someone who does not know the way.
Marks as in ladder.md: [seen], [read], [craft].

## Order: each right alone before the next
1. **The sentence and the walk**: what is this place, what happened here, what does the player do between entrance and exit? Five beats at most (arrive, learn, be tested, rest, the big thing).
2. **Bare ground**: floor, heights, water, walls as grey boxes, nothing else. Walk it in the game with the real hero and speed. Ways, widths, distances, dead ends are settled here. **User look 1**: a picture from above with the way drawn in, and two from the game's camera.
   Dressing a bad layout is the same mistake as hair on a bad skull.
3. **Landmarks**: the one big thing of the place, then one small memorable thing for each part. Seen from the way, each another black shape. Still grey.
4. **Buildings and big nature**, in groups, along the edges and between the ways.
5. **Ground colour and paths**: calm. The player, monsters and things to use stand out from it, tested in grey.
6. **Small things**, telling what people do here. Few on the way, many at walls and corners.
7. **Light and air**: one sun or one kind of fire, one mood; the brightest spot lies where the player should go.
8. **Life**: people and animals with something to do, grass, smoke, water, sound.

Look from the game's camera after **every** step, at the same five spots, old beside new.

## Ways
- From the entrance one sees where to go, or a sign of it: light, a path, a tower above the roofs.
- The main way is wide (three people side by side [craft]), side ways narrower, secrets narrow. A fight needs a room as large as the largest attack and its escape.
- Something in the distance draws, something near rewards: no walk of more than about ten seconds with nothing to see [craft]. Empty places read as lonely [seen].
- Dead ends hold something. Ways close in a loop, so nobody walks back the same way.
- The world never simply stops: a bank, wood, wall, water or fall at the edge [seen].

## The camera decides the building
- **What stands between the camera and the hero hides him.** From a high camera a thing covers ground behind it, more the taller it is and the lower the camera looks: at 50 degrees about 0.8 of its height [seen]. Tall things on the far side and at the edges; near side low, or faded by the game.
- From above one sees **roofs, tops and floor**: the care goes there. Roofs a little too large, walls a little leaning, doors about 1.25 times the hero.
- Nothing reaches into the space of a person's head over ground one can walk on [seen].

## Kits
Pieces on a grid, all with the origin at the same place of the footprint. Grey pieces first: prove that they close a loop, turn a corner and meet at two heights, **then** make them pretty. At least: straight, inner corner, outer corner, end, door, and one broken version of the straight one.

## Nature
- **Groups of 3-7 with gaps**, one big, some middle, small ones at their feet. An even sprinkle looks computer-made [read, seen].
- Three or more shapes of a kind, each turned freely and scaled 0.8-1.25; no twin beside a twin.
- Trees grow **out of** the ground: roots spread or the foot sunk a little. Stones lie a third deep, all layers the same way.
- Crown = 3-6 clumps over a dark core, light by the clump, not by the leaf [read]. Grass takes the ground's colour at its root [seen].

## Towns and rooms
- One centre everybody passes, one border, quarters told apart by shape of roof and by trade. A shop is known by what stands before it.
- **Every thing has a reason to stand there**: who put it, what for? A table has stools, a well has a bucket and a wet floor, a camp has a way in.
- Wear follows use: the path is bare, corners are dirty, the threshold is hollow.

## Measure, then look
`scripts/scene.sh SCENE.json --out DIR` or `scene.sh WORLD.glb --hero 1.8` (a scene out of Blender). The top of `scene.py` says what the file holds. **Let the game's own map code write it**, so the check sees what the player gets.
It finds: places nobody can reach, gaps too narrow, things that float, are buried or stand in the way, ground on which the hero is hidden, twins side by side, even rows, empty screens, no landmark near, doors too low, a world that stops, things standing twice.
Then open `map.png`, and **take pictures in the game at the spots it names**. It cannot see ugly, nor whether a place feels like anything. A WARN is a reason to look, not a verdict: an orchard may stand in rows, an arch may be walked through.

The user's look: three pictures (arriving, the landmark, a normal corner) at the game's camera, **and a short clip of the walk**. A place that is fine in stills can be dull or confusing on foot.

## Speed
Count what is on one screen, not what is in the world: same shapes drawn as copies of one, far things simpler, lamps few and fixed in number, pieces of the world loaded round the player. Measure the slowest spot before and after.
