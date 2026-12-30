# Astell n2 fountain vitality — one narrow production patch
Base official v82 play.html SHA256 f1fa4e83cde00528ddce303deca64d7128093011a9a1904274960d495f201140 (manifest verified). Official latest observed v83 SHA256 9011d56daa14a5e4124ace167c22dfbeb378c2a7bb3cf5754c468d8f49b7f105 (manifest verified). The tested nbD, TPR.well, old LFW and wvT source sections are byte-for-byte unchanged in v83. All three independent shore, lantern and fountain patches apply to v83 with --fuzz=0, and all 5 scripts parse. Combined local v83 SHA256 225dd6fa0e98506ac6ab6c26c740b89ab2f6b9b9c7d21b89ad760f4949f22234. No remote changes, no saves, no collision/gameplay changes, no new or edited image asset.

## Cause and correction
Actual Astell nation's (n2) existing three-tier fountain from lands.js, NBP[2].well at [319,742,244,304,1,242], was absent from the LFW ripple map, so its water was completely static. Simply adding an elliptical ripple would cross the central pedestal and stone supports.
The candidate measures each visible water bowl (top source rectangle x96..148/y45..59, middle x71..173/y95..126, bottom x22..220/y174..244), selects existing blue water-colored pixels and erodes support by one original source pixel. The real original water texture already used in the game via wvT() is composited into four cached phase frames with destination-in against that water-only mask. Smooth crossfade animates glints while keeping stone, pedestal, bowls and actual art unchanged. Uses exact source-to-world transform from existing well draw. No artificial image or new asset. Reduced-motion has fixed phase. Missing original art/texture before ready does nothing and preserves base. Only the new n2 early branch changes; n0 and n1,3..17 follow identical prior code.

## Verified
- Actual source native pixel support, top/middle/bottom: 14/1114/3536 source pixels; animated 14/1096/3525 respectively, 0 outside source mask.
- Native DPR2 render (real source asset and render transforms): 4,460 changed pixels, 0 outside mask; 4,570 changed between frames, 18/1072/3480 per tier. Zero hard-part spill. Base no animation verified.
- 17 non-Astell wells ×3 phase/hour samples = 51 exact before-after image hashes equal, including actual generic n0 asset, current n4/n14 existing colored flame/well and glow wrappers, n3/4/5/7 existing LFW.
- Reduced-motion equality, unready art/texture no overlay, cache exactly 4 frames (1,186,816 bytes raw).
- Full native well rendering p50 .373ms, p95 .803ms over 120 frames. Cold cache generation not included in per-frame timing; actual iPhone frame time unverified.
- Production night tint remains after world props. Night collage shows exact ordinary biome tint as a diagnostic overlay with no scene lights, not a full game screenshot.
- Existing raw art/source SHA1 manifest verified for lands.js, parts.js, and art/3.js, including generic original well. No full physical-device playtest.

## Files
astell-fountain-v82.diff: one patch, only play.html, base v82 and clean v83 reapply. README and SHA256SUMS. QA scripts and output. Before/after collage, original water-only mask, actual measured hard-part-preservation visual. Image inputs are existing original repository art used for QA. Reproduction: at archive root, supply fountain-latest.html (official v82) and fountain/candidate.html after applying patch, envprops/well-*.png extracted via envprops/extract.py from exact lands.js, actual flame/DCD/texture and generic BLI. Then run node fountain/qa.cjs in @napi-rs/canvas environment.
