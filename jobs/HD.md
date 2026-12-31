# HD people: big faces and smooth movement (jobs hd1, hd2, ...)

The people of the game already have approved drawings. They stay the SAME people. You draw them again larger and with many more movement steps, with your own image generation tool. This is not a job for new designs.

## Order
1. `jobs/hd1` **OPEN**: the pilot. Two merchants of 은엽성, `c28_0` and `c28_1`, 10 images.
2. `jobs/hd2` **WAITS for the approval of hd1**: the 26 people of 별밭마을, 130 images. Start with `c126_0`, `c126_1`, `c126_22` as the list says.
3. Later, not open yet: the other 281 people of Sylvanes (1405 images, the child `c34_13` first), then all others (1158 people, 5790 images).

What is open is written in `jobs/status.txt`. Only a job with `OPEN` may be drawn. When hd1 is complete, stop and wait: 쥐팀장 looks at it, the programmer writes the result into `jobs/hd1/review.md` and opens hd2. If `review.md` says a picture must be drawn again, the programmer has deleted it from `out/`; read the reason there and draw it again.

## Pictures that you already have
The pilot pictures that you already drew count if they fit these rules: 1536x1024 PNG, the right cells, the right file name. Upload them to `jobs/hd1/out/` and do not draw them twice. The two single portraits of 1254x1254 do not fit into this format. Do not upload them, use them only as your own reference.

## Files
Every person has five images, 1536x1024 PNG. The name begins with the id of the person, so nobody can be mixed up:

| file | cells | what |
|---|---|---|
| `<id>_face.png` | 3 columns, 2 rows, 512x512 | six faces |
| `<id>_walk1.png` | 4 columns, 4 rows, 384x256 | rows 1-2: walking FRONT RIGHT, 8 steps. Rows 3-4: walking BACK RIGHT, 8 steps |
| `<id>_walk2.png` | 4 columns, 4 rows, 384x256 | rows 1-2: walking FRONT LEFT, 8 steps. Rows 3-4: walking BACK LEFT, 8 steps |
| `<id>_life.png` | 4 columns, 4 rows, 384x256 | 1-8 job, 9-12 talking, 13-16 standing |
| `<id>_act.png` | 4 columns, 4 rows, 384x256 | adults: 1-8 attack, 9-12 hurt, 13-14 falling, 15 down, 16 sitting up. Children: 16 drawings of play |

Read the cells from left to right, then the next row. `jobs/hdN/people.txt` has the text for every drawing.

## Before every image
Give the image tool: `jobs/hdN/ref/<id>.png` (this person, approved) and the layout map of the image from `jobs/hd_ref/` (`layout_face`, `layout_walk1`, `layout_walk2`, `layout_life`, `layout_act`). After the face image is done, give it too for the other four. For soldiers also `spear_grip.png` and, in hd2, `ref/guards.png`. The layout maps only show places: never draw their boxes, lines, numbers or words. The red box is about the size of the body, the green line is the ground.
In the reference the first six drawings are the faces, then 8 body drawings, then 6 action drawings.

## Same person
Same face shape, nose, eyes, brows, mouth, teeth, ears, skin, marks, hair, beard, body, clothes, hat and tools as in the reference, in all drawings. If the text and the reference picture differ, the reference picture is right. Marks stay on the side of the body where they are: a scar on the left cheek, a bag on one hip, a feather on one side of the hat do not jump to the other side when the person walks to the left.

## Faces: `<id>_face.png`
Order: 1 CALM, 2 JOY, 3 SAD (tears), 4 WOW, 5 ANGRY, 6 UNIMPRESSED, like in the reference.
Head and shoulders, three-quarter view, looking to the viewer's RIGHT. 430 to 475 px high from the top of the hair or hat to the bottom of the shoulders, the same size and position in all six. A wide hat or wide ears must fit into the cell: then make the whole portrait a little smaller, but never under 430 px, and never squeeze it. The shoulders end in a clean curve. Draw real detail: iris, eyelids, lashes, teeth, strands of hair, seams of the clothes. Do not enlarge the old small picture.

## Walking: `<id>_walk1.png`, `<id>_walk2.png`
One full loop in 8 steps, in this order:
1 contact, LEFT foot in front with the heel on the ground. 2 down, weight on the left foot, body lowest. 3 passing, right leg swings past the left. 4 up, body highest, on the ball of the left foot. 5 contact, RIGHT foot in front. 6 down on the right foot. 7 passing, left leg swings past. 8 up on the right foot. After 8 comes 1 again.
- The arms swing against the legs. Hair, skirt, coat and bag follow a little.
- FRONT RIGHT: we see the face, the person walks to the right and a little toward us. BACK RIGHT: we see the back of the head, no face, the person walks to the right and away. FRONT LEFT and BACK LEFT: the same to the left, really drawn. Never mirror a picture.
- 8 really different steps. Never repeat a step, never put a standing figure between them.
- The body is 215 to 235 px high including the hat. Same head size in all 16. The feet of the standing leg are on the same ground line, about 10 px above the bottom of the cell. Body in the middle of the cell.
- Old people take small steps and lean forward, heavy people sway, children bounce.

## Life: `<id>_life.png`
The job uses exactly the tool of the list. 1-8 is one smooth loop with small changes from one drawing to the next. Same spot, same size, same tool. A farmer never suddenly has a sword. Talking and standing: only mouth, eyes, head, shoulders and one hand move.

## Action: `<id>_act.png`, adults
Funny slapstick, never cruel. Same tool and same size of the tool in 1-8. All face RIGHT. No attacker, no enemy, no hit effect. No blood, no wounds, no torn clothes, nobody dies.

## CHILDREN
Children are never hit and never hit anybody in this game. A child has no attack, hurt, falling or down drawings. Their `_act.png` has 16 drawings of harmless play as written in the list: ball, toy, hopping, laughing, a small stumble without pain. There are no children in hd1 and hd2.

## Colors and style
Thick dark brown outline, soft cartoon shading in 2 to 3 steps, like the reference. Flat solid magenta #FF00FF background. No shadow on the ground, text, names, numbers, grid lines, frames, speed lines, sparks, smoke or glow. No pink or magenta on the people. Nothing touches the border of its cell.
No yellow veil: white is pure white with cool light gray shadows. Compare with `jobs/hd_ref/color_target.png`. Put this sentence at the end of EVERY call of the image tool: "Neutral daylight white balance, pure white highlights, cool neutral grays, vivid clean colors, absolutely no yellow, beige, cream or sepia tint, no warm filter."
Every image is a real drawing made with your image tool. Do NOT paint, recolor, copy, mirror, warp, sharpen, enlarge or assemble images with code.

## Upload and check
- Pieces of at most 600000 bytes: `out/c28_0_face.png.0`, `.1` and so on. Never the whole PNG next to the pieces, never smaller, never JPG.
- Push to the branch `art` after every image or two. The commit message begins with `hd:`, for example `hd: c28_0_face, c28_0_walk1`. If `art` has moved, pull with rebase. Never force push.
- After every person: `pip install numpy pillow opencv-python-headless`, then `python tools/hdcheck.py hd1`. Draw everything under PROBLEMS again and look at everything under LOOK AT. `jobs/hd1/preview/` then has an overview and the four walking loops as moving GIF pictures: watch them. The walk must be smooth, without jumping, and the person must stay the same.
- You may only add files in `jobs/hdN/out/`. Never touch other jobs, `ref/`, `people.txt`, `job.json`, the tools or the branch `main`.

## For the programmer: how it goes into the game later
Nothing changes in the game with this job. The old packs, the 14 old frames with their numbers 0-13, ids, saves, names, jobs and dialogues stay as they are and remain the fallback. The 32 walking frames get their own names (`fr0-7`, `br0-7`, `fl0-7`, `bl0-7`), also `job0-7`, `talk0-3`, `idle0-3`, `atk0-7`, `hurt0-3`, `fall0-1`, `down0`, `up0` and `play0-15` for children, see `frames` in `job.json`. They come in separate new packs that are loaded only when needed.
