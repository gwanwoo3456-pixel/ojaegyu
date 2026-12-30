# Rounded shoreline foam fix — independent QA candidate (v79)
Base: public gwanwoo3456-pixel/ojaegyu main @ 6895aed025e3ea440ce59d4c5832454ab6ce4617, official v79. No remote writes. No save-game changes. No asset modifications, deletions, or new images required; use existing vn/env_shore_v1.webp.

## Root cause and fix
The v77/v79 dormant SHORE_ON path draws the diagonal source sprite on each logical isometric tile edge, causing a sharp white staircase which crosses the soft rounded shoreline rendered by gBuildG. Re-enabling it reproduces the exact visual failure. Preserve SHORE_ON=0 and use the existing genuine four-frame atlas in wvDraw. gBuildG creates a separate 96x96 sf mask (original curved foam mask multiplied by a soft high-confidence sea weight), never the tile diamond. Composite two staggered mirrored original crops into one small repeating texture per frame; use destination-in against sf, crossfade original animation frames, and keep 2 masked canvas frames per visible shoreline chunk. Texture pattern anchors to world coordinates and longitude wrap, not camera or chunk positions. Previous base foam's chunk-local phase/position offset is replaced by a common pulse at exact chunk coordinates, avoiding mask drift and seams. Reduced-motion preference freezes the new foam frame and base pulse. Missing asset and open water produce no additional draw. Existing water/land/river/lava generation, render depth, weather, boat, gameplay, world collision, and night lighting remain unchanged. Existing night/biome lighting is still later in render(), so new foam is darkened together with water and terrain. Only play.html changes; release version, service worker/cache busting and deployment remain integrator-owned.

## Files
- shore-v79.diff: exact minimal patch for play.html (reapplied byte-for-byte to v79).
- native-qa.cjs: actual v79 terrain and water renderer extracted with original texture atlas and genuine foam asset on a local coastal fixture. No gameplay or saved-state use. Synthetic terrain arrangement solely for technical tests; all visual textures/foam are original repo material.
- actual-shore-world.mjs: full v79 world generation in an isolated VM, exports actual source-generated f/w/sf masks. DOM and material extraction stubbed for mask-only test; terrain mask source and real world geometry unchanged.
- actual-mask-qa.cjs: native Canvas compositor for exact real-world mask snapshots.
- shoreline-native-comparison.jpg: before/after original source renders, including re-enabled old bug, official v79, candidate day, different frame and normal-biome night tint (no lights, not a mobile screenshot).
- native-qa.log: observed test results.
- exact source/asset hashes in SHA256SUMS.
No direct GitHub change. No full physical-device playtest; test on deployed version/iPhone after integrating.

## Reproduce
Obtain v79 and v77 play.html, v79 original vn/env_shore_v1.webp as shore.webp, and original texture atlas TXI.src decoded from v79 lands.js as terrain.webp. "node native-qa.cjs" assumes files v79.html, play.html, shore.webp, terrain.webp and @napi-rs/canvas. "node actual-shore-world.mjs play.html" assumes exact repo gear.js, fx.js, parts.js, lands.js, rnx.js under ../v75-world-restored (all 5 confirmed byte-for-byte identical to v79). Then "node actual-mask-qa.cjs". Actual world generation takes several minutes and is read-only.

## Verified outcomes (07:12 KST)
- Exact patch reapplication = identical candidate bytes; all 5 inline scripts parse.
- Native real-source rendered fixture: 3,450 nontransparent added art pixels, zero outside existing foam/water support; 2,808 animated pixels; 0 camera overlap channel mismatches on 13px pan.
- Exact one-piece versus two-chunk seam comparison: 0 alpha mismatches. Actual N=2688 longitude-wrap texture phase: identical PNG. Reduced-motion exact frames equal. Empty ocean and missing art: no draw. Max 2 cached art frames/chunk.
- DPR2 with zoom 1.15 (native 1688x780 mobile-size fixture): 15,378 visible art pixels, zero outside mask.
- Full isolated v79 world generated with 127 villages, 11,807 camps (178.18s); scan found 1,905 sampled mixed-land/sea neighborhoods. 18 selected geographically distinct cases / 83 coast chunks from exact gBuildG-generated masks tested pixel-wise.
- Across the actual-world samples: 98,188 visible art pixels, zero spill (maximum leaked alpha zero), 86,462 animated pixels, max 2 cached frames/chunk. Incremental native Canvas compositor p50 0.316ms, p95 3.995ms across those scenes; real iPhone performance not measured. Native textured fixture p50 1.018ms, p95 2.647ms in concurrent workload.
- Actual-world-mask-gallery.png is an explicitly diagnostic mask composite, not a full-world screenshot. All actual world masks are captured in actual-shore-masks.json; no user save or location data.
