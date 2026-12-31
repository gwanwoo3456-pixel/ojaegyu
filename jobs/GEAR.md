# Gear pilot: 20 items (jobs gear1, gear2, gear3, gear4)

The owner approved a catalog of 1000 pieces of equipment: 54 old ones stay, 946 are new. Before the big work starts, 20 new items are drawn completely, to find out whether every piece really fits on Jaegyu in all directions, attacks and skills. **All four jobs WAIT. Do not start before `jobs/status.txt` says `OPEN`.** hd1, cut84 and hd2 come first.

| step | job | what | images | opens |
|---|---|---|---|---|
| 1 | `jobs/gear1` | the design of every item, with bag icon | 20 | after hd2 is complete and the owner's order |
| 2 | `jobs/gear2` | the items alone in 8 directions, put away, pulled, open, gripping | 25 | after the approval of gear1 |
| 3 | `jobs/gear3` | Jaegyu wearing the 3 armors: walking in 8 directions, standing, rolling, being hit | 15 | after the approval of gear2 |
| 4 | `jobs/gear4` | basic attack of all 7 classes and all 28 skills, wearing the armors | 35 | after the approval of gear3 |

Every step stops when it is complete and waits for the result in `jobs/gear1/review.md`. If a step shows that a layout does not work in the game, the programmer changes the later lists before they open. Never work ahead.

`jobs/gearN/list.txt` has the text for every image. `jobs/gear1/items.csv` is the original planning text of the 20 items in Korean. If the English text and the Korean plan differ, tell the owner.

## Every item is a design of its own
- The outline alone must show which item it is. Never take one item and only change its color.
- Higher rarity means a richer shape, not only more glitter.
- The same item looks the same in every image: same parts, same colors, same decoration, same proportions. From gear2 on, always give the approved `jobs/gear1/out/<id>_design.png` to the image tool.
- No letters, no readable signs, no logos, nothing from existing games or films.

## References (`jobs/gear_ref/`)
- `jaegyu_walk.png`: Jaegyu himself, bare hands. Rows: front right, front left, back right, back left.
- `skill_war.png` and so on: the four skills of a class as they are in the game now. Rows 1 and 2 skill 1 from the front and from the back, rows 3 and 4 skill 2, and so on. 8 poses per row, read from left to right. Some rows look to the left: keep the direction of the row.
- `basic_attack.png`: rows 1 and 2 warrior, 3 and 4 mage, 5 and 6 archer, 7 and 8 summoner, 9 and 10 paladin, 11 and 12 thief, 13 and 14 monk.
- The dark blue UMBRELLA in these pictures only stands for "some weapon". Never draw it. The monk has no weapon in the hand.
- `weapons_old.png`: old weapons of the same kinds. For the size and the kind of handle only. Do not copy their design.
- `color_target.png`: the colors.

## Jaegyu stays Jaegyu
42 years old, short and chubby, messy dark brown hair with three little hairs standing up, thick black square glasses, stubble, blush. Big head, about 2.5 heads tall. Same face and same body in every drawing. When he wears an armor, it replaces his red checked shirt. Do not draw gloves, boots, hat, ring or weapon on him in gear3 and gear4: the game puts them on from gear2.

## Format of all images
- 1536x1024 PNG, flat solid magenta #FF00FF background, no shadow, text, numbers, lines, frames, glow, sparks, smoke or speed lines. No pink or magenta on the items.
- gear1: 3 columns, 2 rows, cells of 512x512. The other steps: 4 columns, 4 rows, cells of 384x256. Read from left to right, then the next row. For the 4x4 images the maps `jobs/hd_ref/layout_walk1.png` and `layout_act.png` show the places.
- Nothing touches the border of its cell. Same scale in all cells of one image (except the bag icon and the close-up in gear1). Items in the middle of the cell. People stand on one ground line about 10 px above the bottom of the cell, 215 to 235 px high.
- Thick dark brown outline, soft cartoon shading in 2 to 3 steps, like the references.
- No yellow veil. White is pure white with cool light gray shadows, steel is neutral gray, gold is only gold where the list says gold. Put this at the end of EVERY call: "Neutral daylight white balance, pure white highlights, cool neutral grays, vivid clean colors, absolutely no yellow, beige, cream or sepia tint, no warm filter."
- Every drawing is made with your image tool. Do NOT mirror, recolor, rotate, warp, enlarge or assemble with code. Left and right pieces are really drawn.

## Upload and check
Pieces of at most 600000 bytes (`out/<name>.png.0`, `.1` ...), branch `art`, commit message begins with `gear:`. Never force push. After every two images: `python tools/gearcheck.py gear1`. Draw everything under PROBLEMS again. You may only add files in `jobs/gearN/out/`.

## For the programmer
Nothing of this is in the game. The 946 new items stay switched off, and the rules, numbers, saves, old 54 items, old pictures and who may wear what stay as they are. The model id (`new-w-001`) is the only key between plan, icon, picture and game: never the name, the rarity or the color. An item is switched on only after review and a real test of all 7 classes, 8 directions and 28 skills, and only on the owner's order. Source of the plan: branch `pm-ready`, commit 63da5ea1, `pm-ready/gear-1000/`, catalog.zip SHA256 c23980379325d0c89643540d81bbb32bec3f342d90605a6789db4bfe4fd78771.
