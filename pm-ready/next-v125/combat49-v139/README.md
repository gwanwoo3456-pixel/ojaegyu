# Combat49 v139 — PM-ready only

Verified candidate for exact public game main v139, 7950375ed489f7d3fad4d1edc97583f1f434fdf9. This is not deployed. Contains seven individually approved ultimate clips, 21 ordinary mixed skill cues and 21 basic effort variants. No new music and no private/real-person voice recording.

1. Verify target play.html and bgm.js SHA256 in integrity.json.
2. Apply combat49-v139.diff.
3. Concatenate bgm-append.js.part00 through part14 in numeric order, byte exact, verify append SHA256, append once to original bgm.js.
4. Verify resulting hashes in integrity.json; use normal official version/cache update only at approved main deployment. Never apply combined package on top of already integrated seven-only sample.

Native QA: 322/322 fixture checks, 82/82 full game Chromium checks + 16/16 actual audio priority-lane sequence checks, 0 global JS errors, 201/201 original file/source QA. Physical iPhone Safari not tested. Original BGM data and existing samples retained. Existing game state, skills, cooldown and saves untouched.

See integrity.json for exact 49 media hashes and CC0 source credits.
