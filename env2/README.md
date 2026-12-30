# env2: 8 more houses (그대리 / Grok)

**This is the official job.** Branch `grok`, folder `env2`. The first set `env1` was excellent, all 8 pictures are in the game. This is the same work for four more lands. Read this whole file first.

## Why
The capitals of these four lands have 33 homes each and only 2 different house pictures. Fire and water in the game already move by code, no pictures are needed for them. Floors, rooms, shops, inns, castles are done: do not draw them.

## The 8 pictures, in this order
| name | land | house |
|---|---|---|
| n04_home2 | 실바네스 (은엽성) | hollow fallen log |
| n04_home3 | 실바네스 | slim tree house with spiral stair |
| n07_home2 | 샤흐라 | long low house with three white domes |
| n07_home3 | 샤흐라 | wind tower house |
| n10_home2 | 카라둠 (철산성) | giant barrel house |
| n10_home3 | 카라둠 | stepped stone tower with a crane |
| n15_home2 | 청람국 (한별성) | L shaped thatched farm house |
| n15_home3 | 청람국 | two floor pavilion house |

A picture is open when `env2/out/NAME.png` does not exist. Never draw a finished one again. After these 8: stop, make nothing more.
**The door is always on the LEFT front wall**, also when the reference shows it on the right: the game mirrors your picture.

## Steps for one picture
1. Open `env2/prompts/NAME.txt` and the reference `env2/ref/nXX_style.png` (nXX = the land).
2. Make the picture with your own IMAGE tool. Give it the reference `nXX_style.png` as input picture and the whole prompt text. Square, at least 1024 x 1024, PNG if possible. If your tool can only write plain pictures without a reference, use the prompt text and look at the reference yourself.
3. Look at the result next to the reference and compare. Make it once more if: the view from above is different, the door is on the right wall or there are two doors, a part is cut off, the house looks like one of the existing four, the background is not flat magenta, there is writing, or whites look yellow. After the third try keep the best one.
4. Never build, recolor or repair the picture with code. Real drawing by your image tool only.
5. Hand it over, take the first way that works:
   - **A. Address.** `curl -s -F "file=@NAME.png" https://tmpfiles.org/api/v1/upload` (or `curl -s -F "files[]=@NAME.png" "https://uguu.se/upload?output=text"`, or `curl -s -F "reqtype=fileupload" -F "time=72h" -F "fileToUpload=@NAME.png" https://litterbox.catbox.moe/resources/internals/api.php`). Write the printed address as the only line into the new text file `env2/links/NAME.txt`. Commit message `env: NAME`. Do it at once, the address ends after about one hour.
   - **B. Text pieces.** Turn the file into base64 with a program, cut it into text files of at most 700000 characters `env2/b64/NAME.000.txt`, `NAME.001.txt` and so on, and commit the empty file `env2/b64/NAME.done` as the last step.
   - **C.** None works: say so and stop. The owner then saves the picture from the chat.
6. About 2 minutes later read `env2/out/log.txt`. `NAME 받음` = finished, next one. `NAME 실패` = read the reason, repair it, change the link file.

## When is a picture finished?
- The robot accepted it (`env2/out/NAME.png` exists): at least 1000 pixels, magenta border on all four sides, exactly one house in one piece, not too small, whites not yellow.
- Then 클부장 (Claude) looks at it: same style and same view as the reference, one door on the left front wall, clearly another shape. A rejected picture is deleted from `out/` and `links/` and the reason is written below under "Again".
- `env2/preview.jpg` shows the old and new houses of each land side by side. Look at it at the end.
- Only 클부장 puts the houses into the game.

## Again
(nothing yet)

## Rules
- Only write `env2/links/NAME.txt` and `env2/b64/NAME.*`. Never touch anything else, never the branches `main`, `art`, `talk`.
- Only one run at a time: if the newest commit that begins with `env:` is younger than 15 minutes and not from your own run, stop.
- Picture limit reached: stop, report "그림 한도, NAME 에서 중단". Do not ask again and again.
- Never invent an address, never pretend. Never put a password, key or token anywhere.
- People, animals, monsters, items belong to 쥐과장. Never draw them.

## Direct addresses
https://raw.githubusercontent.com/gwanwoo3456-pixel/ojaegyu/grok/env2/prompts/NAME.txt
https://raw.githubusercontent.com/gwanwoo3456-pixel/ojaegyu/grok/env2/ref/n04_style.png (also n07, n10, n15)
