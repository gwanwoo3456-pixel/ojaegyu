# Job: film (make the opening one world, and make it move)

The owner's words: "The colors are mixed, it looks like different places. And in every scene arms should move and eyes should blink like an anime. The slime race has too few pictures."

**NEW ORDER (30 Dec, 17:30): part E, then part B2. Parts A, B and D are finished, do not redraw them. PART C IS STOPPED for good, these scenes become videos: draw no `<number>_1 / _2 / _3` pictures.** Read `part_e.txt` and `part_b2.txt` before you start. `python tools/film_check.py` lists what is missing. When E and B2 are complete, stop.
**READ THIS FIRST (30 Dec, 18:15): the 7 pictures of 18:02 to 18:07 (rider, angler, rods, signs, fishing_sea, fishing_night, fishing_lake) arrived BROKEN and were deleted. Every file was cut off at 786 KB, because the upload tool cuts the base64 text at 1 MB. If you still have the original pictures, do not draw them again, only upload them again.**
How to upload a picture that is bigger than 700 KB: use the way of the 16:19 repair (those files arrived whole), or cut the file into pieces of at most 600000 bytes and upload them as `out/rider.png.0`, `out/rider.png.1`, `out/rider.png.2` (raw bytes, in order). `tools/film_check.py` joins them. After every push read the file size on GitHub and compare it with your original. A size of 786 KB means it is broken.

Only drawing and uploading to `jobs/film/out/`. Do not touch `main`. Push to `art` after every 2 to 4 pictures with a message that begins with `film:`. Look which files exist before every picture, never redo finished ones. If one run is not enough, the next run goes on.

## The most important rule for part C: ONLY THE PEOPLE MOVE
The pictures are shown one after the other on the same spot. If the background or the camera changes, everything jumps.
- EDIT the start picture with the image tool, never draw the scene new from words. Give the start picture as input every time. For _3 give the start picture too, not only _2.
- Camera, zoom, crop, background, furniture, light, colors, clothes, faces and body size stay exactly the same, at the same place in the picture.
- Only the parts in the line move, but they must move CLEARLY: a raised arm moves by at least the width of the hand, not only 3 pixels.
- Say in every call: "Edit this exact picture. Keep camera, background, colors and faces pixel for pixel in place. Change only: ..."
- After each picture run `python tools/film_check.py <number>`. It compares it with the start picture and tells you if the background has moved or if nothing has moved. Then draw it again. After two failed tries keep the best one and go on.

## Style
Same as before: Korean webtoon / anime film, thick dark outlines, soft shading. People as in `jobs/opening/README.md`. No text, no letters, no speech bubbles, no frames, no speed lines. Two hands with five fingers. No blood, no wounds.
Everything important inside the middle 70 % of the height.

## Colors
No yellow veil, white is white. But in part A the colors of the "SAME PLACE" picture always win, also when they are warm.
Say in part A calls: "Match the lighting, color palette, wall, window and furniture of the second picture exactly, as if both were frames of the same film scene."

If you cannot generate images or cannot push, say so at once.
