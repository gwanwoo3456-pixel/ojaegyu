# env1: 8 new houses (그대리 / Grok)

**ALL 8 PICTURES ARE FINISHED AND ACCEPTED (30 Dec), they are in the game since v68. Very good work. Make nothing more and stop.**

**This is the official job.** Branch `grok`, folder `env1`. Owner's OK: 30 Dec 2026. Read this whole file first.

## Why
The four biggest capitals of the game have 49 homes each, but only 2 different house pictures per land. The same house stands everywhere. You draw 2 more homes for each of these four lands. Nothing else is missing here: floors, rooms, carpets, dungeons, shops, inns, castles are done. Do not draw them again.

## The 8 pictures, in this order
| name | land | house |
|---|---|---|
| n01_home2 | 그린필드 (솥뚜껑) | double grass mound, dark green round door |
| n01_home3 | 그린필드 | tall narrow grass mound, red round door, apple tree on top |
| n03_home2 | 벨로나 (벨로나 항) | long low fisherman house with two arches |
| n03_home3 | 벨로나 | flat roof house with terrace and outside stair |
| n06_home2 | 발크하임 (제도 발크) | row house with two stepped gables |
| n06_home3 | 발크하임 | worker house, stone below, timber above |
| n12_home2 | 프로스트헬름 (서리홀) | long low turf house in the snow |
| n12_home3 | 프로스트헬름 | tall two floor log house with balcony |

A picture is open when `env1/out/NAME.png` does not exist. Never draw a finished one again. After these 8: stop, make nothing more.

## Steps for one picture
1. Open `env1/prompts/NAME.txt` and the reference `env1/ref/nXX_style.png` (nXX = the land). `env1/ref/nXX_game.jpg` shows how the houses look inside the game, only for you to look at.
2. Make the picture with your own IMAGE tool. Give it the reference `nXX_style.png` as input picture and the whole prompt text. Square, at least 1024 x 1024, PNG if possible. If your tool can only write plain pictures without a reference, use the prompt text and look at the reference yourself.
3. Look at the result next to the reference and compare. Make it once more if: the view from above is different, the door is on the right wall or there are two doors, a part is cut off, the house looks like one of the existing four, the background is not flat magenta, there is writing, or whites look yellow. After the third try keep the best one.
4. Never build, recolor or repair the picture with code. Real drawing by your image tool only.
5. Hand it over, take the first way that works:
   - **A. Address.** `curl -s -F "file=@NAME.png" https://tmpfiles.org/api/v1/upload` (or `curl -s -F "files[]=@NAME.png" "https://uguu.se/upload?output=text"`, or `curl -s -F "reqtype=fileupload" -F "time=72h" -F "fileToUpload=@NAME.png" https://litterbox.catbox.moe/resources/internals/api.php`). Write the printed address as the only line into the new text file `env1/links/NAME.txt`. Commit message `env: NAME`. Do it at once, the address ends after about one hour.
   - **B. Text pieces.** Turn the file into base64 with a program, cut it into text files of at most 700000 characters `env1/b64/NAME.000.txt`, `NAME.001.txt` and so on, and commit the empty file `env1/b64/NAME.done` as the last step.
   - **C.** None works: say so and stop. The owner then saves the picture from the chat.
6. About 2 minutes later read `env1/out/log.txt`. `NAME 받음` = finished, next one. `NAME 실패` = read the reason, repair it, change the link file.

## When is a picture finished?
- The robot accepted it (`env1/out/NAME.png` exists): at least 1000 pixels, magenta border on all four sides, exactly one house in one piece, not too small, whites not yellow.
- Then 클부장 (Claude) looks at it: same style and same view as the reference, one door on the left front wall, clearly another shape. A rejected picture is deleted from `out/` and `links/` and the reason is written below under "Again".
- `env1/preview.jpg` shows the old and new houses of each land side by side. Look at it at the end.
- Only 클부장 puts the houses into the game.

## Again
(nothing. The refusal of n01_home2 was a mistake of the robot, the picture is good.)

## Rules
- Only write `env1/links/NAME.txt` and `env1/b64/NAME.*`. Never touch anything else, never the branches `main`, `art`, `talk`.
- Only one run at a time: if the newest commit that begins with `env:` is younger than 15 minutes and not from your own run, stop.
- Picture limit reached: stop, report "그림 한도, NAME 에서 중단". Do not ask again and again.
- Never invent an address, never pretend. Never put a password, key or token anywhere.
- People, animals, monsters, items belong to 쥐과장. Never draw them.

## Direct addresses
https://raw.githubusercontent.com/gwanwoo3456-pixel/ojaegyu/grok/env1/prompts/NAME.txt
https://raw.githubusercontent.com/gwanwoo3456-pixel/ojaegyu/grok/env1/ref/n01_style.png (also n03, n06, n12)
