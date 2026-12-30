# Art room of the game "모쏠 용사 오재규"

This branch (`art`) holds drawing jobs. The game itself is on the branch `main`. Read this whole file before you start.

## Which job?
The owner tells you which job to do. If he only says "next job", do the first unfinished one, checking which files already exist:
1. **`jobs/film`: the current job.** Everything stands in `jobs/film/README.md`. Now: `part_e.txt`, then `part_b2.txt`. The rules below are not for that job.
2. FINISHED. `jobs/opening`: 24 scene pictures.
3. FINISHED. `jobs/star`: 23 villagers.

**Only one worker at a time.** Before you start, run `git log origin/art -1 --format="%cr %s"`. If the newest commit begins with `film:` and is younger than 20 minutes and is not from your own current run, another run is still working: stop at once and change nothing.
If no job is open, change nothing and stop.

Work without stopping and without asking. Push finished pictures to the branch `art` after every 2 pictures. If `art` has moved, pull with rebase first. Never force push.

## Job `jobs/star`
The village 별밭마을 (Star Field Village) in the sea republic Bellona still shows old drawings for its 23 people.
You draw all 23 people new with your own image generation tool, cut them with the ready tool, and put them into the game.
12 LOOK images + 6 ACTION images = 18 images.

- `jobs/star/people.txt`: every person with file name, look, clothes and job actions, then the ACTION images. Names in brackets are only for the owner.
- `jobs/star/ref/`: reference images, see below.
- `jobs/star/out/`: save your finished images here, with exactly the file names of the list.
- `jobs/star/job.json`: tells the tool who is in which image. Do not change it.
- `tools/apply.py`: checks, cuts and packs the images. Do not change it.

## Steps
1. Read `people.txt` and look at every picture in `ref/`.
2. Draw the LOOK images star_01 to star_12, then the ACTION images star_act01 to star_act06. Every image is a real drawing made with your image generation tool. Do NOT paint, recolor, copy, warp or assemble images with code. Do not take old drawings from the game.
3. After every few images run the check and look at `jobs/star/preview.png`:
   `pip install numpy pillow opencv-python-headless`
   `python tools/apply.py star --check`
   It names missing drawings, wrong sizes and yellowish whites. Draw those images again.
4. When all 18 images are there and the check shows no problem, put them into the game. Take a fresh checkout of the newest `main` into a second folder:
   `git fetch origin main:refs/remotes/origin/main && git worktree add ../game origin/main`
   `python tools/apply.py star --game ../game`
5. In `../game` commit ONLY these three files and push them with `git push origin HEAD:main`: `rn/3_50.bin`, `rnx.js`, `ver.json`. The app on the phone then updates itself.
   If `main` has moved in the meantime, take the newest `main` and run the tool again. Never force push. Never merge `ver.json` by hand.
6. Commit the images in `jobs/star/out/` and `preview.png` on this branch `art`.

If you cannot generate images, or cannot push to GitHub, say so at once. Never pretend. If only pushing fails, give the owner all 18 PNG files in one zip.

## Never touch
Everything else on `main`: `play.html`, `index.html`, `sw.js`, `art/`, `mob/`, `rnx.js` by hand, other files in `rn/`. They are built by a machine and your change would be lost or break the game.

## People of Star Field Village
- Farmers mostly. Humans have round ears and shoes, no pointed ears, no bare feet. Dwarfs, orcs and elves are easy to recognize.
- A sunny coast: navy, white, red, sea blue, green and other colors, stripes, neck cloths, waves, anchors. See `clothes.png`, farmers wear the simple version.

## Nobody looks like anybody else
The goal is a world where no two people have the same face. Every person has an own combination of face shape, nose, eyes, eyebrows, mouth and ears in the list. Draw these six things clearly and exaggerated, like a caricature. Never fall back to one standard face, never reuse a face. Use the skin color of the list in every drawing: "deep brown" is really deep brown. Only people with sleepy or hooded eyes in the list get half closed eyes in the CALM face.

## Colors: no yellow veil
The game must look fresh and clean: no beige, sepia, cream or mustard tint. White is pure white with cool light gray shadows, gray and steel are neutral, light is neutral noon daylight. Yellow only on things that are really yellow. Compare with `color_target.png`.
Put this sentence at the end of EVERY call of the image tool: "Neutral daylight white balance, pure white highlights, cool neutral grays, vivid clean colors, absolutely no yellow, beige, cream or sepia tint, no warm filter."

## Reference images
- `finished_look.png`, `finished_action.png`: finished images from another nation. Exactly this style, size and layout. Do not draw these people again.
- `layout_map.png`, `layout_action.png`: where each drawing goes. Maps only, never draw their boxes, lines or words.
- `clothes.png`: the clothing style. `color_target.png`: the colors.
- `done_faces_1.png` to `done_faces_4.png`: people who already exist. Nobody new may look like any of them.
- `guards.png`: the soldier uniform. `spear_grip.png`: how a soldier holds the spear. Only for the soldier in star_12.
For every LOOK image give `finished_look.png`, `clothes.png` and `layout_map.png` to the image tool. For ACTION images give `layout_action.png` and your two finished LOOK images with these people.

## Soldiers always hold a long spear
In drawings 1, 2, 3, 4, 5 and 8 too. The spear stands upright, and the fingers are closed AROUND the shaft: the shaft goes through the fist, never only behind or beside the hand. Only a spear, no sword, no axe, no halberd. Only in the ACTION poses 3, 4, 5 and 6 the hands are empty.

## LOOK IMAGES (star_01.png and so on): 1536x1024, landscape, two people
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

## ACTION IMAGES (star_act01.png and so on): 1536x1024, landscape, four people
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
