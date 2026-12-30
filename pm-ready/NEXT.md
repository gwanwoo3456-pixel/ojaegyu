# 후속 검수 후보 2026-12-31 06:30 KST

대표님 승인된 별도 전달함. 기존 채팅으로 받은 v75 8단계 ZIP은 중복 실행 금지. 아래는 **다음** 독립 후보들이며 현재 main은 변경하지 않았습니다. 최신 main 및 각 선행 적용 상태 확인 후 한 기능씩 검수·적용하세요. 직접 이 브랜치를 main에 병합하면 안 됩니다.

1. `boat-seven-v75/` : 기존 5복장 나룻배 80컷이 반영된 후, loader.js/manifest.json 교체 및 common_pal.webp/common_thf.webp 추가로 7복장 112컷 (8방향×2 실제 원화); 실제 v75 후보 336 렌더, 6 fallback 통과. 6 고유 프레임이 아니라 2 실제 원화 반복 cadence. 모든 장비 지원 아님. `manifest-delta.json`으로 실제 해시/버전 재계산.
2. `knuk-common-v75/`: 일반 무도사 갑옷/권갑 4종의 실제 걷기 두 프레임만 가림 보정. 기존 실제 원본 권갑 이용, 8 조건/69,232 기타 경로 무변경 검증. R2 후보 기반, patch와 실제 최신 main 비교 후 적용. 전체 무도사/쌍검 보정 아님.
3. `oak-season-v75/`: 기존 실제 EPP oak 로엔 활성 경로만 봄·가을·겨울 3 실제 WebP를 적용하는 독립 후보. 원본 실루엣 약 91.84~92.66%, 발 위치 최대 1px, 다른 국가·나무에는 적용 금지. 원본 여름 및 fallback 유지, 공식 사양의 정확한 동일 가지 형상 최종 검수 필요. 후보 v75 기준 patch, 기존 R2 환경11과 충돌 여부 확인, 절대 원본 manifest 미리보기로 덮어쓰지 않음.

각 기능의 원본, 크기와 SHA는 첨부된 manifest/README를 확인하십시오. 실제 폰 검수 미완료. 권한·비밀·삭제·force push·타 가지 변경 금지.

4. `npc-choice-v75/`: 대화 P0/나라창 이후 NPC 메뉴 중앙 정렬 및 320px 최소폭, 실제 88 상태·24터치 체크. R2 실제 적용/JS 구문 통과. 작은 화면 캐릭터 가림 tradeoff 명시. 최신 main 확인 후 적용.
5. `talk-draft-review/`: 61개 반복 문구 교체 검토용 초안. board 문제 없음과 충돌하므로 **자동 적용 금지**, 최신 원문과 ID 대조 후 검수 결정.

6. `twin-common-v75/`: common_thf 쌍검 twin0~3 f5/f11 8조건의 원본 근거 원화 겹침 수정. 기존 원화 뒤 draw, 신규 asset 없음. R2 patch와 공식 v75 대체 patch는 중복 적용 금지, 기존 monk 후보와 함께 실제 검증. 20,330 기타 경로 불변, 6 metadata fallback, 실제 iPhone 미검증. v76+의 실제 선행 변경이 모두 반영된 상태에서 최신 main 비교·rebase 후 적용. 전체 장비 완료 아님.

7. `boat-summoner-v75/`: AFTER boat-seven-v75 exact verified seven-outfit loader; adds 16 genuine summoner frames (8dir×2), total 128, 384 native draw/6 fallback. Three staged game files only, loader+manifest replacement/new WebP, compare delta and register latest version. Not all gear.
8. `tutorial-resume-v76/`: exact v76 combined farm+fish reward persistence patch with source repro before/after and first30 QA evidence. Apply once only, compare latest official main and retest other tutorial steps; no duplicate farm/fish candidates. Verified old state remains unchanged. Actual phone/playthrough not verified.

9. `rain-ground-v78/`: after ENV11, 2 actual rain contact sprites/patch 26,630B, full world 126 villages 48,510 draws invalid0, native mobile-sized QA, exact clean v78 apply+syntax. Device not verified.
10. `gift-resume-v76/`: actual gift paid but affinity omitted if app reloads dialogue, fixes transaction and immediate save; actual v78 clean with farm-fish. Do not change other dialogue, payouts.
11. `twin-extra-v78/`: magic and rare thief 8+8 narrow exact source corrections after common thief+monk, 4 patch chain clean on v78 (5 inline syntax). Do not claim all gear or auto-merge.

12. `astell-season-v78/`: exact Astell national tree 3 seasonal genuine crown variants, original hardpart and alpha 100% preserved; strict only v78 matching NBP[2] branch. 15 tests+4-season full-engine. Latest main verify and 3 new assets, no whole manifest overwrite.
13. `boat-monk-v78/`: AFTER boat-seven then boat-summoner, adds 16 real common monk cuts; 9 outfits/144 real cuts (base/leather/all seven common jobs), 432 native calls, 6 fallback. Not all gear. Exact 3 files and manifest delta, latest official verify.
14. `weapon-extra-two-v78/`: after existing 4 narrow patches add legend thief then magic monk, total 48 verified cases. Latest main compare; all candidate code clean v78 combined 5 inline syntax, not full gear nor device.

15. `legal-save-v79/`: paid fine old charge elimination, jail checkpoint persistence, unfinished court rollback three exact sequential patches. Actual original 5 failures→combined 32/32 full engine pass + all 18 prison maps, actual v79 local apply/5 syntax with farm+gift, no phone. P0 save/transaction regression priority; use only dependent court patch after jail, not standalone.

16. sylvanes-season-v79/: 3 genuine seasonal crowns on exact national tree alpha/hardpart100%, actual 15tests/5syntax/4-season and coapply. After previous trees verify exact source, 3 assets only.
17. boat-magic-war-v79/: AFTER boat-monk, 16 genuine magic warrior cuts, 10 outfits/160, v79 480 native/6 fallback, rank1 warrior only and preserve selector fallback. All gear incomplete.
18. first-greet-v79/: elder1 choice only, v79 actual 8 viewport/safe and 16 touch passes, 9 other windows unchanged. Does not duplicate general dialogue/nation. Apply after checking current choice candidate.
19. knuk-rare-v79/: rare monk 8 narrow cases, after common→magic monk, exact v79 independent. 56 total narrow correction cases across monk/thief. Old thief v75 contexts changed with v79 idle registry; do not blindly apply, exact consolidated v79 thief rebase in progress.

20. weapon-v79-chain/: **REPLACES older common/magic/rare/legend thief patch variants**, official v79 single full chain preserving new idle registry, actual full source and 5 syntax. If previous thief fixes applied, compare before applying, no duplication. Legend monk separate exact patch after common→magic→rare monk. Combined actual v79 passes; 64 narrow combos, not all gear.

21. greenfield-season-v79/: exact fourth national tree, 3 genuine assets, original alpha and 13,780 hard pixels preserved, 15 tests/5 syntax and all 4 country patches coapply. Verify latest main, use manifest delta.
22. shore-rounded-v79/: replaces disabled zigzag foam with real original rounded mask and existing genuine 4-frame atlas. 18 actual world regions/83 chunks, 98,188 visible pixels/zero spill, 86,462 animated, native p95 3.995ms. Only play.html, original atlas unchanged; no phone. Do not reenable SHORE_ON; compare latest main first.
23. quota-safe-v79/: exact index installer patch, controlled quota tests protect existing installed cache and saves and preserve existing full/minimum choices. No video or manifest removal, real physical phone not tested. Separate possible 34-video on-demand minimum-install change is REVIEW ONLY and not included here.

24. harkan-season-v80/: exact fifth national crown overlays with original alpha and hard/rope/root 31,462 pixels unchanged, 3 genuine images, all 5 country coapply, 16 native/VM, 5 syntax, actual v80 full closure. Rebase to latest v81+ without replacing full manifest.
25. leather-thief-v79/: 8 extra narrow twindagger leather body cases AFTER v79 consolidated thief chain (and prior monk chain). Actual 8+2 forced, 20,330 unchanged; latest v80 preflight all prior plus leather clean, 5 syntax and idle registry unchanged. Not full gear.
26. bottle-text-v81-review/: exact one neutral replacement for inaccessible map island, original anchor confirmed once in v81 main. Review only, not gameplay change, no future access promise; preserve P.isg/rewards/triggers.

27. base-thief-v80/: actual HMD base thief 8 narrow cases AFTER consolidated thief + leather; 7 jobs/94 keys 282 each armed/sheathed/forced states pass, 20,338 unrelated unchanged. Actual only front-right 3 phases, all gear/real phone incomplete.
28. base-monk-v82/: actual HMD monk 8 narrow after common→magic→rare→legend monk; thief chain independent. Exact v82 original source applied (worker filename says v81), 69,256 unchanged and full 7 jobs/94 keys×3 toggle tests. Total 88/190 narrow. No device.
29. lantern16-v82/: fix gold-dragon n16 lower pole floating flames using existing actual closed lantern art, zero lower post and 647 visible upper lantern changed pixels by day, day→night 6506 upper, all other lamp/torch/18 flags/fire/night hashes unchanged. Clean after shore patch v82 all 5 inline syntax; no new art or phone.
30. raid-resume-v82/: actual first30 tutorial raid resumes next calendar day on each reload; marker-only fix 7 actual jobs start→tuIn→tuBat→warp/save/load 5 enemies each and unchanged rewards. Same day on resume and elapsed30 ticks preserved; legacy no-marker saves may experience original first resume once. Exact v82 apply clean. No video/story/loot change or phone.
31. notebook-close-v82/: AFTER first-greet-v79, Perplexity exact displayed diff extends three choices win1/fish1/work1, 48/48 emulator taps, center ±23.5→0, no other 6 change. Separate wide-screen NPC close × CSS moved 44px to avoid actual sparkle occlusion 306→0; root reconstructed same two-line change on v82 and both apply+5 scripts. Choice_center prerequisite for close × visual before/after. No actual phone.

32. boat-magic-arc-v80/: AFTER magic warrior rank1 candidate; 16 real original-style archer frames added, total 11 outfits/176 genuine cuts, 528 native draw/6 fallback actual v80, exact 3 files loader+manifest+new WebP. Preserve all currently deployed 9 outfits and apply warrior first; no complete gear claim or device.
33. leather-monk-v83/: actual existing leather far glove 8 extra narrow .86 source clipping after base monk and previous 4-tier monk series, native exact 8/8; all prior patches applied on official 69942272 v83 (worker label v82), 69,256 unchanged, base+leather 564 each armed/sheathed/force-state, zero fail, 5 syntax and idle registry exact. Total 96/190 narrow. No device or all gear.

34. luminar-season-v83/: genuine revised seasonal original olive crown, all 3 WebP239516B, source alpha and 29,001 original hard pixels exact, 18 actual tests/5 syntax/6-country coapply & 7 branches. Official v83 already includes Loen/Astell and rain: do not duplicate, verified their behavior unchanged. Strict NAT5 original country branch.
35. astell-fountain-v83/: actual three-tier Astell water-only animation uses genuine existing TXI texture; original stone/rims unchanged, 4460 changed pixels with zero outside mask, 4570 temporal, 17 other wells ×3 tested byte-identical. Reduced-motion, fallback, cached4 frames and native p95 .803ms. All shore22/lamp29/fountain clean on v83 with 5 syntax, no new image or actual device.

36. boat-magic-mag-v83/: AFTER magic archer #32, 16 genuine magic mage cuts, total 12 outfits/192 real cuts, exact 576 native draw/6 fallback against v83. 3 game files plus QA, latest manifest recompute. 18 bodies/extra gear/device still not covered.
37. iron-monk-v84/: actual iron 0–3 common monk f5/f11 8 narrow cases, armature silhouette larger than knuk profile and independent actual .86 profile measured. Apply AFTER monk chain plus previous base/leather as appropriate; actual latest 3feed564 v84 clean all prior+new, 5 syntax/69,256 unchanged, 8 forced+32 source-trace cases. Total 104/190 narrow, not all gear/device.
38. urgan-water-v83/: AFTER Astell fountain #35, n9 moss-well real measured 120×42 pool crop uses existing exact texture. 820 safe source pixels, 809 temporal; 146 original floating leaves unchanged, DPR2 386 edited/417 temporal zero spill, other 17 ×3 51 exact hashes + Astell cached frames unchanged. 4 frames raw 80,640B, full p95 1.073ms. No new art or device.

39. nox-season-v84/: exact genuine 7th country Nox purple forest, 3 WebP258220B. Source alpha and hard20,846 pixels exactly preserved; 19 actual tests/5 syntax/full engine/seven-country +8 branch tests, actual v84 Loen/Astell/rain remain unchanged. Original r13/bio7 tree only, other dark branches untouched, no full manifest overwrite or actual phone.

40. weapon-v85-rebase/: exact official v85 20b31968 already contains six verified 48 combinations (four modern thief+common/magic monk) Omit #20 full prior chain/old duplicates. Single v85 semantic rebase for missing leather/base thief REPLACES #25 and #27 old context patches. Remaining monk rare→legend→base→leather→common iron→new base iron; all prior clean, 5 syntax and idle unchanged. New iron base 8 true original HMD, 69,256 unchanged. 112/190 narrow total; 48 installed at v85, 64 candidate-only. Check latest first.
41. static-seam-v85/: existing old synthetic saves stuck between overlapping real solids. Exact v83 actual engine 109 formerly zero motion cases, 79 complete escape including 29/29 tile-clear static seams and actual two save/load cases; 30 still blocked safely when no clear path; zero new penetration/wall/static worsening. 15,726 unaffected nonoverlap/20,000 soft overlap paths identical. NPC 228 diagnostic pauses goal occupied, no forced bypass. Exact v85 preflight +5 syntax. Does not authorize teleport or global collision removal.
42. campfire-v85/: actual existing large roadside flame art static while sparks move; adds masked genuine 5-frame animation only inside flame, original firepit/ground/wood/source alpha preserve. 4700 source pixels 1863 temporal/zero leakage, 6 phase/mirror 1151–2442 changed zero outside, other11×3 33 identical; p95 .910ms, reduced motion/cache fallback. Follows existing shoreline/lantern/fountain/Urgan chain, all v85 syntax. No new image/physical phone.
43. se-morality-v85-review/: Perplexity actual 568/667 gauge 8px→90–96px by moving narrow info panel below HP/MP, 10 tested conditions/127 names, 844/932 unchanged; root reconstructed only actual shown CSS on exact v85 and syntax passes. **REVIEW ONLY pending 721–843 and temporary banner/touch regressions**; do not auto-apply until follow-up confirmed (boss hides narrow panel, 170×66 cover). No actual phone or gameplay change.

44. cheongram-season-v85/: 8th genuine seasonal Korean pine crown, new growth/old needles/snow, original tree hard 26,677 pixels and alpha exact; 3 webp 266,946B, 19 VM/native,5 syntax,8-country+9 branch coapply actual v85, official 2 tree/rain/grass unaffected. Exact r15/bio0 national tree only, no full manifest replacement or physical phone.
