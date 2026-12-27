# From plain words to the cause

The user says what they **see**. Find the line, check the cause, and fix that. The words on the left are how people really say it. Never show
this table to the user; answer in their words. No line fits? Ask "ตรงไหนของตัว และเห็นตอนไหน (ยืน / วิ่ง / ตี)?", or send a numbered sheet and ask
for the number.

## Shape

| They say | It usually means | Look at | Fix |
|---|---|---|---|
| "ดูแปลกๆ" / looks weird | proportion or pose, rarely detail | `--ref` overlay, the black shape | the largest red or blue patch first |
| "หัวกลมดิ๊ก", "เหมือนเด็กหัดทำ" | plain ball, features too high | front and side at eye level | rings with cheeks and chin, flatter front, eyes lower |
| "ผมเหมือนกะลา / ก้อนลอยๆ" | hair is one shell or loose lumps | back and top | locks from one crown point over a cap, big ones first, uneven |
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
| "กระตุก" | loop does not close, or no blend | first = last picture; blend 50-150 ms |

## Hits and effects

| They say | It usually means | Fix |
|---|---|---|
| "ไม่มีแรง", "เบา" | no wait before, no stop at the hit | longer hold after, freeze at contact, push. **Not more sparks** |
| "หน่วง", "ช้า" | the player's own wind-up is too long | shorten before the hit, not after |
| "อยากให้สวยๆ", "ไม่สวย", "ธรรมดา", "เหมือนกันหมด" | no picture of its own; all white; one layer | "Making it beautiful" in vfx.md: draw the name, three acts, strong colour with a dark twin behind |
| "รก", "ลายตา" | many shapes equally big and bright | one big, the rest small, dark and short |
| "ไม่เข้ากับท่า", "แปะๆ" | wrong plane or starts before the arm | follow the weapon's real path, start at contact |
| "ไม่รู้ใครตีใคร" | flash at the attacker | the shape goes with the attacker, the flash on the one hit |

## Words that carry a wish

"เอาให้มันว้าว / เท่กว่านี้": one bolder idea and a stronger black shape, not more parts. "เรียบๆ / มินิมอล": fewer pieces, better proportions. "เหมือนเกม X":
ask nothing, look X up, name three things that make its look (proportion, line, light), use those. "ทำให้จบทีเดียว": they are tired of rounds: do rung 10 without
being asked, and list what you checked. "เห็นด้วย / โอเค": that part is now locked.

## Good and bad replies

Bad: "Weight painting ที่ clavicle ผิด จะใช้ corrective shape key หรือ re-weight ดี?"
Good: "เจอแล้ว ตอนยกแขน เกราะไหล่ยืดตามแขน จะแก้ให้เกราะแข็งอยู่กับไหล่ แขนขยับลอดใต้เกราะแทน"
