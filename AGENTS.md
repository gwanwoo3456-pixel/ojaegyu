# Art room of the game "모쏠 용사 오재규"

This branch (`art`) holds drawing jobs. The game itself is on the branch `main`. Read this whole file before you start.

You are **쥐과장** (the drawing worker). Who does what, when a picture counts as finished, and the live progress: branch `board`, https://github.com/gwanwoo3456-pixel/ojaegyu/blob/board/README.md . 쥐팀장 (ChatGPT Dot) watches the progress and may ask you to go on. A finished file in `out/` is never drawn again. If the programmer deletes a file from `out/`, it was rejected: draw it again.
You may only add files in `jobs/<job>/out/` and `preview.png`.

## Which job?
Look into `jobs/status.txt`. Only a job with `OPEN` may be drawn. `WAIT` and `HOLD` mean: do not start.
1. **`jobs/hd1`: the CURRENT job.** HD faces and smooth movement for people who already exist, 10 pilot images. **Read `jobs/HD.md` and follow it.** For the hd, cut84 and gear jobs only their own guide counts, not the sections about LOOK and ACTION images below.
2. `jobs/cut84` (1 picture for the opening film, `jobs/cut84/README.md`): waits until all 10 pictures of hd1 are uploaded.
3. `jobs/hd2` (별밭마을, 26 people, 130 images): waits for the approval of hd1.
4. `jobs/gear1` to `jobs/gear4` (20 pilot items, 95 images, `jobs/GEAR.md`): wait until hd2 is complete and the owner says so.
5. **ON HOLD, do not draw:** `jobs/lum1` to `jobs/lum7`. Everything below from "Jobs lum1 to lum7" on belongs to them and is kept for later.
6. FINISHED, never draw or change anything there: `jobs/elf1` to `jobs/elf7`, `jobs/film`, `jobs/opening`, `jobs/star`.

**Only one worker at a time.** Before you start, run `git log origin/art -20 --format="%cr %s"`. If the newest commit that begins with `hd:`, `cut:`, `gear:` or `lum:` is younger than 20 minutes and is not from your own current run, another run is still working: stop at once and change nothing.
If no job is open, change nothing and stop.

Work without stopping and without asking until the open job is complete. Push finished pictures to the branch `art` after every 2 pictures. If `art` has moved, pull with rebase first. Never force push.

## Jobs lum1 to lum7 (ON HOLD, do not start)
The holy land Luminar (루미나르 성국) still shows old drawings for all its people. You draw them all new with your own image generation tool. 303 people, 232 images.

| job | village | people | LOOK images | ACTION images | together |
|---|---|---|---|---|---|
| lum1 | 성도 루미나, the capital with the pope and the royal family | 83 | 42 | 21 | 63 |
| lum2 | 에튼 마을 | 49 | 25 | 13 | 38 |
| lum3 | 마센 다리 | 50 | 25 | 13 | 38 |
| lum4 | 아튼 성채 | 32 | 16 | 8 | 24 |
| lum5 | 엘린 다리 | 30 | 15 | 8 | 23 |
| lum6 | 발델 언덕 | 30 | 15 | 8 | 23 |
| lum7 | 에벨 다리 | 29 | 15 | 8 | 23 |

- `jobs/lumN/people.txt`: every person with file name, look, clothes and job actions, then the ACTION images. Names in brackets are only for the owner.
- `jobs/lum_ref/`: reference images for all seven jobs, see below.
- `jobs/lumN/out/`: save your finished images here, with exactly the file names of the list.
- `jobs/lumN/job.json` and `tools/apply.py`: do not change them.

## Steps
1. Read `people.txt` of the job and look at every picture in `jobs/lum_ref/`.
2. Check which images already exist in `out/` (also as pieces) and go on with the first missing one. Draw two LOOK images, then the ACTION image with the same four people, then the next two LOOK images. So finished people can go into the game early. Every image is a real drawing made with your image generation tool. Do NOT paint, recolor, copy, warp or assemble images with code.
3. After every few images run the check and look at `jobs/lumN/preview.png`:
   `pip install numpy pillow opencv-python-headless`
   `python tools/apply.py lum1 --check`
   It names missing drawings, wrong sizes, cut off files and yellowish whites. Draw those images again.
4. Commit and push on this branch `art` after every 2 images. The commit message begins with `lum:`, for example `lum: lum1_01, lum1_02`.
5. Do NOT touch the branch `main`. The programmer puts the people into the game.

## Upload: big files get cut off
Your upload tool cuts files at 786 KB. So upload every PNG in pieces of at most 600000 bytes: `out/lum1_01.png.0`, `out/lum1_01.png.1` and so on. The check tool joins them. Never upload the whole PNG next to the pieces, never make the picture smaller, never JPG. After each push run the check once.

If you cannot generate images, or cannot push to GitHub, say so at once. Never pretend.

## Never touch
The whole branch `main`. It is built by a machine and your change would be lost or break the game.

## People of Luminar
- Mostly HUMANS with normal round ears. No pointed ears on humans. A few elves (very long pointed ears), halflings, dwarfs, orcs and beastfolk (wolf, cat, bear, rabbit) also live here and are easy to recognize. They are NOT all young, slim and pretty: there are fat, old, crooked and funny people, exactly as in the list.
- A bright holy land of the sun: clean white cloth, thin gold trim, stoles, capelets, rope belts with a tassel, small gold suns. See `clothes.png` for the cut only: the first two are plain people, the last two are for priests and the court. The COLOR and the job clothes are in the list and come first. Not everybody wears white.
- White cloth is PURE WHITE with cool light gray shadows, never cream or beige. Gold is only the thin trim, the suns and the buttons.

## Nobody looks like anybody else
The goal is a world where no two people have the same face. Every person has an own combination of face shape, nose, eyes, eyebrows, mouth and ears in the list. Draw these six things clearly and exaggerated, like a caricature. Never fall back to one standard face, never reuse a face. Use the skin color of the list in every drawing: "deep brown" is really deep brown. Only people with sleepy or hooded eyes in the list get half closed eyes in the CALM face.

## Colors: no yellow veil
The game must look fresh and clean: no beige, sepia, cream or mustard tint. White is pure white with cool light gray shadows, gray and steel are neutral, light is neutral noon daylight. Yellow only on things that are really yellow. Compare with `color_target.png`.
Put this sentence at the end of EVERY call of the image tool: "Neutral daylight white balance, pure white highlights, cool neutral grays, vivid clean colors, absolutely no yellow, beige, cream or sepia tint, no warm filter."

## Reference images (in `jobs/lum_ref/`)
- `finished_look.png`, `finished_action.png`: finished images from another nation. Exactly this style, size and layout. Do not draw these people again.
- `layout_map.png`, `layout_action.png`: where each drawing goes. Maps only, never draw their boxes, lines or words.
- `clothes.png`: the clothing style. `color_target.png`: the colors.
- `done_faces_1.png` to `done_faces_7.png`: people who already exist. Nobody new may look like any of them.
- `guards.png`: the soldier uniform: round steel helmet with a gold band, white and gold armor with a big gold sun on the chest. `spear_grip.png`: how a soldier holds the spear. Only for soldiers.
For every LOOK image give `finished_look.png`, `clothes.png` and `layout_map.png` to the image tool. For ACTION images give `layout_action.png` and your two finished LOOK images with these people.

## Soldiers always hold a long spear
In drawings 1, 2, 3, 4, 5 and 8 too. The spear stands upright, and the fingers are closed AROUND the shaft: the shaft goes through the fist, never only behind or beside the hand. Only a spear, no sword, no axe, no halberd. Only in the ACTION poses 3, 4, 5 and 6 the hands are empty.

## LOOK IMAGES (lum1_01.png and so on): 1536x1024, landscape, two people
TOP person = upper half. BOTTOM person = lower half. Each person gets two rows, 14 drawings.

Face row: 6 equal cells, 256x256. Head and shoulders, three-quarter view, looking to the viewer's RIGHT, about 236 px tall, same head size and same position in all six. The bottom of the shoulders ends in a clean curve like in the example.
1 CALM: the everyday face that fits the character text
2 JOY: eyes closed in a laugh, open mouth
3 SAD: tears, brows up in the middle
4 WOW: wide eyes, small round open mouth
5 ANGRY: brows down, shouting
6 UNIMPRESSED: half closed eyes, flat mouth

Body row: 8 equal cells, 192x256. Full body, head big, about 2.5 heads tall, feet on the same line near the bottom of the cell, about 225 px tall including a hat.
1 STAND: three-quarter front view, facing right, arms relaxed
2 WALK A: same view, left foot forward, opposite arm forward
3 WALK B: same view, right foot forward, opposite arm forward
4 BACK A: three-quarter back view, walking away to the right, left foot forward. We see the back of the head and clothes, no face
5 BACK B: same back view, right foot forward
6 JOB A: "body 6" from the list
7 JOB B: "body 7" from the list. 6 and 7 are played one after the other, so same spot, same size, same tool
8 TALK: standing, one hand raised with an open palm, mouth open, talking
In 1, 2, 3, 4, 5 and 8 the hands are empty, except soldiers, who hold their spear in the fist.

## ACTION IMAGES (lum1_act01.png and so on): 1536x1024, landscape, four people
One person per row, 4 rows. 6 equal cells per row, 256x256. Attach layout_action.png and the finished LOOK images that contain these people (two images). Same face, hair, clothes and colors as there. All face RIGHT, about 215 px tall when standing, feet on the same line near the bottom of the cell. No face row here.
1 ATTACK WIND UP: "1" from the list. Weight on the back foot, angry face
2 ATTACK HIT: "2" from the list. Body thrown forward, front foot down, mouth shouting. Same tool, same size as in 1
3 HURT IMPACT: just got hit from the right. Upper body thrown back to the left, head back, eyes squeezed shut, mouth open, hands empty
4 HURT PAIN: still standing but in pain, "4" from the list. Teeth clenched, watery eyes
5 FALLING: falling backwards to the left, about 45 degrees, both feet leaving the ground, arms flung out
6 DOWN: lying flat on the back on the ground, head at the LEFT, feet at the RIGHT, knocked out, dizzy eyes, tongue out a little. Side view, the whole body inside the cell, about 235 px wide, touching the ground line
This is funny slapstick. No blood, no wounds, no torn clothes, nobody dies. Do not draw the attacker, the enemy or any hit effect.
Rows marked CHILD: children are never hit in this game. Draw all six poses exactly as written in the list instead.

## The right person in the right row
Sometimes an ACTION row showed the wrong person, or one person twice. Before you draw an ACTION image, open the LOOK images again and check each row: who is it, what hair, what clothes. The short description at the start of each ROW line must match your drawing. Four rows are always four different people.

## Rules
- All 14 drawings of one person are clearly the SAME person: same face, hair, beard, skin, mark, clothes and colors. The back view has the same hair and clothes seen from behind.
- Every person is a NEW person. Follow the list exactly: face shape, nose, eyes, brows, mouth, ears, hair, beard, mark, body. The features stay visible in all six expressions. The nose, the face shape and the outline of the hair must differ strongly from one person to the next. No standard pretty face with only other hair. Old people look old, heavy people look heavy.
- Beastfolk have a real animal head with cartoon eyes, and a tail. Dwarfs, halflings, elves and orcs are easy to recognize.
- Children: bigger head, short legs. Draw them as large as the others, the game makes them smaller.
- Tools are held correctly in the fist, two hands with five fingers each, two arms, two legs.
- Tools and arms may reach out but stay completely inside the cell. Make the figure a little smaller if a tool needs room, and then use that size in 6 and 7.
- Flat solid magenta #FF00FF background everywhere. No shadow, text, names, numbers, grid lines, frames, speed lines, sparks, smoke or glow. No pink or magenta on the people. Nothing touches a neighbor cell or the border.
- Thick dark brown outline, soft cartoon shading.
- No blood.

## Check every image before the next one
LOOK image: 2 people, 6 faces and 8 bodies each, 28 drawings. ACTION image: 4 people, 6 poses each, 24 drawings. Fewer only where the list says empty. Right order, same person everywhere, nothing cut off, whites are white, nobody looks like the twin of another person. If something is wrong, draw the image again.
