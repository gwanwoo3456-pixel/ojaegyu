# Belona n3 well misplaced exterior ripple — v85 narrow verified fix
Official public v85 read-only manifest SHA256 3b13f44e1f8865abffdb6dbb0581eed27ca2c4d9b4951e42e8bb0e3b9bef9a56. Two exact forms: standalone belona-ripple-v85.diff for official v85, and belona-ripple-after-staged-v85.diff for local v85 after six staged environment fixes (shore, lamp, Astell, Urgan, campfire, eastern plazas). Staged --fuzz=0 replay byte-identical; all 5 inline scripts parse. No remote write, save/gameplay/collision changes, no new/edited art.

## Actual defect
Existing LFW n3 ripple ellipse parameters put bright white ripple rings on Belona well's front stone masonry instead of its opening. Real v85 source art crop from lands.js NBP[3].well [712,701,219,269,0,217] has opening ending around original source y160/161. Original blue interior is masonry with rope/bucket and no unambiguously exposed water surface; no speculative replacement animation. Actual DPR2 native production renderer proves original rings occupy source rows y162.7–192.6 across phases, on front stone rim/band. Remove only n3 from existing LFW parameter map. All other wells and existing art unchanged. No new draws, cache or runtime cost.

## Native QA
- Three original phase renders show 706 / 740 / 642 changed pixels on front stone; none within opening before source row 161.
- Candidate equals native original base well renderer byte-for-byte at each phase.
- Other 17 countries x3 = 51 exact image hash comparisons equal, including existing n4/n5/n7 ripple effects.
- All four cached Astell and four cached Urgan water frames remain byte-identical.
- Real original art and prior existing LFW render comparison gallery included. Isolated native prop fixture, not real iPhone/deployed full playtest.

## Files
Standalone and staged patch forms, build/QA scripts, observed logs/results, source grid/real before-after gallery, source/asset hashes. QA script uses exact shared original assets from earlier fountain QA bundle; reproduce from archive root with plaza/check/play.html and belona/staged-candidate.html plus previous original generic/country well asset inputs, as described in earlier Astell/Urgan QA bundles. Original source art referenced, not changed.
