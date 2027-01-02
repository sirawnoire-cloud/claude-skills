# From plain words to the cause

The user says what they **see**. Find the line, check the cause, and fix that. The words on the left are how people really say it. Never show
this table to the user; answer in their words. No line fits? Ask "ตรงไหนของตัว และเห็นตอนไหน (ยืน / วิ่ง / ตี)?", or send a numbered sheet and ask
for the number.

## Shape

| They say | It usually means | Look at | Fix |
|---|---|---|---|
| "ดูแปลกๆ" / looks weird | proportion or pose, rarely detail | `--ref` overlay, the black shape | the largest red or blue patch first |
| "หัวกลมดิ๊ก", "เหมือนเด็กหัดทำ" | plain ball, features too high | front and side at eye level | rings with cheeks and chin, flatter front, eyes lower |
| "ผมเหมือนกะลา / ก้อนลอยๆ" | hair is one shell or loose lumps | back and top | one low dome from one crown point, its rim split into closed, uneven points: "Hair" in build.md |
| "หัวสูง", "ผมลอย", "ผมเหมือนฝาครอบ" | hair stands on a bigger egg than the skull; hairline too high | "hair" (edge off the skin); each style front, side, back, without band or hat | grow it from the skin, thin at the edge, hairline and fringe lower, wider not higher: "Hair" in build.md. Look at **all** styles |
| "หัวทะลุผม" / "ผมไม่พอดีหัว" | hair of another skull, scaled as a whole | gap to the skin by direction, every style | seat it lock by lock: "Hair" in build.md |
| "ชุดผู้หญิงเหมือนชุดผู้ชาย" | the same outfit made smaller | black shapes of both side by side | another cut, same colours and sign: "A second body" in build.md |
| "ปลายผมปลิว แต่ตรงกลางนิ่ง" | movement starts too low in the hair | a clip of the run, from behind | the whole mass leans, most at the tips: "Loose parts" in skeleton.md |
| "หน้าแปลกๆ" (jaw) | flat underside or wide jaw | the head's outline from three quarters | "Chin" in build.md |
| "ผอม / อกใหญ่ / เอวหาย" | widths do not follow the picture | `--measure` against the model | set the width at that height |
| "แบนๆ" (back or side) | nothing was designed there | `turn.png` back row; "plain back" | a big shape, folds, a seam |
| "เหมือนเอาสีทา", "ลักไก่" | clothes are colour, not pieces, often front only | "painted on"; hide the body, look from behind | build the garment: thickness, hem, neck opening, all round. Go through **all** the clothes, not just the one named |
| "ชิ้นเดียวกันไปหมด", "กลืนกับเสื้อ" | pieces at the same depth and tone | close-up of the border | lift it clearly, dark line or lighter trim, other tone |
| "ลอยๆ" | touches nothing, or nothing holds it | "floating"; four sides | seat it, add strap or root |
| "จม", "ทะลุ", "มันทับ" | one part is inside the other | "sinks", "buried"; the clip and moment | own radius for each layer at every height; turn the body, move the elbow |
| "เลอะๆ", "มีรอยดำ" | overlapping faces, broken shading, inside-out | "inside out"; close-up | join or separate, recompute normals |
| "ดูไม่เหมือน<ของ>เลย" | only right from the front | the black shape alone | look up the real thing, exaggerate its one sign |
| "เหมือนกระโปรง / ลิเก" | outline or colours of something else | black shape; colour count | split the hem, legs visible; fewer, duller colours |
| "เหมือนของเล่น" | symmetric, straight, clean, evenly lit | pose, wear | lean, uneven, chips and dirt low down |
| "น่ากลัวเกิน" / possessed | big white or black eyes on a real face | the face at game size | smaller eyes, a little colour, lower lids |
| "ไม่น่ากลัว" | round, clean, upright, friendly eyes | black shape | low and forward, points, dark sockets with glow, something *wrong* with it |
| "ตัดแปะ", "โดดจากฉาก" | not lit like the place | in the game | same light and shadow, dark patch at the feet, the place's tint |
| "มองไม่เห็น", "กลืนกับพื้น" | too thin, too small or same brightness as the ground | `shape.png` top row; grey picture | thicker, bigger accent, lighter rim |

## Movement

| They say | It usually means | Fix |
|---|---|---|
| "แข็งๆ", "เหมือนหุ่นยนต์" | everything starts and stops together | hips first, then chest, arm, hand; loose parts late |
| "ท่าแปลกๆ" (even after research) | angles were invented; the pose was never laid beside a real picture | pose card, real clip as the base, side by side with `--ref-pose` |
| "เหมือนจะล้ม" | weight is not over the feet ("balance") | move the hips over the standing foot, or put a foot under the weight |
| "เหมือนกันหมด" | one set of moves reused | own idea, stance and rhythm for each |
| "ไถลๆ", "เดินลอย" | feet slide | walk speed = ground the step covers; feet nailed when standing |
| "แกว่งไปมา" (standing) | hips shift all the time | small breath, rare shift that then holds |
| "ถือผิด", "ถือแปลกๆ", "ตอนถือดูงงๆ" | one arm pose for every state, blade leaves the fist the wrong way, or the weight is not carried | the table "Holding things" in motion.md: rest, guard and run each have their own answer; turn the weapon in the hand first |
| "วิ่งถืออาวุธแปลก", "วิ่งแขนแข็ง", "วิ่งเหมือนกางปีก" | legs from a real run, hands nailed in the air | give the arms back their real swing; blades low and back along the forearm |
| "แขนกาง", "ท่านักเลง" | default pose never relaxed | arms down, elbows bent, weight on one leg |
| "ผ้าแข็งเหมือนกระดาน" | cloth is one stiff strip | cloth simulation or a chain of many bones, pinned at the top |
| "ตีต่อกันแล้วสะดุด", "คอมโบไม่ลื่น" | the next blow starts elsewhere, or he stands up between blows | end of one = ready of the next ("joins"); combat.md, "A chain" |
| "ตัวขาดเป็นสองท่อน" (striking on the run) | upper and lower half share nothing | waist half and half; hips from the legs |
| "ไหล่ยุบ", "ศอกเหมือนหลอดงอ", "ข้อมือบิด" | skeleton, not the pose | `--stress`; skeleton.md: collarbone, rings at the joint, second forearm bone |
| "ดาบหลุดมือ", "อาวุธไม่อยู่ในมือ" | hangs on the wrong bone, or on both hands | one place in the hand; the second hand follows ("grip") |
| "กระตุก" | loop does not close, or no blend | first = last picture; blend 50-150 ms |

## Hits and effects

| They say | It usually means | Fix |
|---|---|---|
| "ไม่มีแรง", "เบา" | no wait before, no stop at the hit | longer hold after, freeze at contact, push. **Not more sparks** |
| "ยังไม่ทันฟันก็โดนแล้ว", "ดาเมจไม่ตรง" | the game's hit moment and the picture disagree | `--moves`; move the blow in the clip to the game's moment |
| "ฟันไม่ถึงแต่โดน" | reach of rule and picture differ | step in, lunge, longer trail |
| "กดแล้วไม่ออก", "ติดท่า" | no place where the move may be cut | combat.md, "Cutting in" |
| "หน่วง", "ช้า" | the player's own wind-up is too long | shorten before the hit, not after |
| "อยากให้สวยๆ", "ไม่สวย", "ธรรมดา", "เหมือนกันหมด" | no picture of its own; all white; one layer | "Making it beautiful" in vfx.md: draw the name, three acts, strong colour with a dark twin behind |
| "อยากให้อลังๆ", "ยิ่งใหญ่กว่านี้" (a great move) | too few layers, no gathering before it, nothing falls or rises | three acts, and make it whole with effekseer.md; plain blows stay quiet |
| "ทำเอฟเฟกต์ใหม่ทั้งเกม" | - | effekseer.md, "Reworking a whole game": list, one class first, then batches |
| "คอยาว", "คอยืด" | nothing broad on the shoulders, or a tube of cloth round the neck | look at the same body in another suit first; cover neck and shoulders (build.md) before touching the neck |
| "รก", "ลายตา" | many shapes equally big and bright | one big, the rest small, dark and short |
| "ไม่เข้ากับท่า", "แปะๆ" | wrong plane or starts before the arm | follow the weapon's real path, start at contact |
| "ไฟเหมือนคริสตัล / น้ำแข็ง", "แสงเหมือนแผ่นไม้", "เหมือน<ของอื่น>" (an effect) | straight or solid pieces, cut ends, edge-on | change the shape, not the glow: "It reads as something else" in vfx.md |
| "หลบแล้วยังโดน", "ไม่รู้ต้องยืนตรงไหน" | mark and rule have different shapes, or danger and safe look alike | vfx.md, "Warnings, wide areas and beams" |
| "ไม่รู้ใครตีใคร" | flash at the attacker | the shape goes with the attacker, the flash on the one hit |

## Places and things

| They say | It usually means | Look at | Fix |
|---|---|---|---|
| "โล่งๆ", "เหงา" | nothing to see within a screen, nobody there | "empty", "landmarks" | groups at the edges, a landmark, people with something to do |
| "รก", "มั่วไปหมด" (a place) | small things spread evenly, also on the way | the way in grey | clear the way, gather things at walls in groups |
| "หลงทาง", "ไม่รู้ไปไหน" | no landmark, all ways equally wide and bright | `map.png`, the view from the entrance | one big sign, widest and lightest way = the right one |
| "มองไม่เห็นตัวเอง" | something tall stands nearer to the camera | "hides the hero" | tall things to the far side, or fade them |
| "ซ้ำๆ", "เหมือนก๊อปวาง" | twins side by side, or even rows | "repeats", "even rows" | 3 shapes, turn, scale, groups with gaps |
| "บ้าน/ต้นไม้ลอย" | its foot misses the ground on a slope | "floating" | sink it a little, roots or a footing |
| "เดินทะลุ" / "เดินติดตรงที่โล่ง" | the picture and the rule disagree about what is solid | "in the way" | change one of them, here and everywhere |
| "เหมือนของเล่นวางบนโต๊ะ" (a place) | clean border between thing and ground, one light missing | close-up of the foot | dirt and grass at the foot, same shadow, wear |
| "ไอเทมไม่รู้คืออะไร" | fine only when large | `--px 32`, black | exaggerate its one sign, fewer parts |
| "ของหายากดูไม่หายาก" | only the colour differs | black shapes side by side | a part or an outline of its own |
| "หมวก/เกราะไม่เข้ากับตัว" | judged alone, not on the body | on every body and hair, from behind | items.md, "Armour, clothes, hats" |
| "มอนเหมือนกันหมด" | one body in other colours | `--against` | another base body, another stance |

## Words that carry a wish

"เอาให้มันว้าว / เท่กว่านี้": one bolder idea and a stronger black shape, not more parts. "เรียบๆ / มินิมอล": fewer pieces, better proportions. "เหมือนเกม X":
ask nothing, look X up, name three things that make its look (proportion, line, light), use those. "ทำให้จบทีเดียว": they are tired of rounds: do rung 10 without
being asked, and list what you checked. "เห็นด้วย / โอเค": that part is now locked.

## Good and bad replies

Bad: "Weight painting ที่ clavicle ผิด จะใช้ corrective shape key หรือ re-weight ดี?"
Good: "เจอแล้ว ตอนยกแขน เกราะไหล่ยืดตามแขน จะแก้ให้เกราะแข็งอยู่กับไหล่ แขนขยับลอดใต้เกราะแทน"
