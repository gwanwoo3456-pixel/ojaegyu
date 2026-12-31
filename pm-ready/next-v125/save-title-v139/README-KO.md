# v139 타이틀 저장 손상 P0 후보

기준: public main commit 7950375ed489f7d3fad4d1edc97583f1f434fdf9, play SHA256 05a020b7282f31917af383fe21b74f8b25f1bc02f7af80e975d49495c7c18190.

## 실제 원인
부팅 10438행 P=fresh(); setCls(); recalc(); fit(); title();. mode 기본 title (524행). visibilitychange 10067행은 document.hidden일 때 save() 호출. save 528행은 기존 !P||TEST만 검사. 아직 이어하기/새시작 선택 전인데 P는 이미 새 기본 상태이므로 기존 localStorage 'jg-realm-1'을 덮어쓴다. 부팅 fresh().cls=''라 실제 load()는 이후 레벨/클래스 요건을 만족하지 못해 null 반환. 원래 title() 10094행은 먼저 mode='title'로 바꾸고 if(D)save() 호출하므로 save에 guard만 넣으면 정상적인 타이틀 귀환 마지막 저장을 빠뜨릴 위험. 두 변경만 필요.

- save: if(!P||TEST||mode==='title')return;
- title: if(D)save();mode='title'; 로 순서 변경.
다른 저장 key, TEST, TMD 별도 key, visibility handler, 게임 진행, 보상, 데이터/세이브 마이그레이션 및 음성 무변경.

## 검증 증거와 한계
정확한 실제 fresh/FRESH/save/load/title/visibility listener/closeUI/talk/test-mode title wrapper를 Node vm에서 실행. 관계없는 DOM 및 start/world는 mock. 실제 user localStorage 접근 없음. 가짜 진행 레벨17, 골드123456, XP911, 퀘스트, 가방, 좌표12.5/43.5. 이전 기존 저장894B SHA b44eb36702d82bd8ed711f6b39339bc7dac93316904f9f090c3a43df34bc3615가 기본값732B SHA b375269a96da8e7613c8f9459272c750797e39c87cc10fbe1db2c02181ddc29a로 덮이며 load() null. 수정 후 반복 title 숨김/재진입은 쓰기0, 동일 SHA 원본 보존. Continue, 정상 플레이/메뉴/대화/전환/노동/달리기/낚시, 의도적인 저장후 타이틀, 취소/확정 새시작, 빈 저장, TEST 차단, TMD 전용 자료 분리, D=null 반환 18/18 PASS. 실제 전체 script syntax 5/5; git apply/reverse 바이트 정확.
현재 Cloud 재부팅 환경 Chromium 실행실체 /opt/codex/browsers/chromium/chromium 없음(exit127). 실제 native 브라우저 전체 인게임/기기 테스트는 미검증이며 이를 완료했다고 주장하지 않는다. 독립 퍼사원 실제 native 검증과 통합 측 재검증 필요. 원격 수정·배포 없음.

재현: 정확 공개 v139 play.html을 base/play.html 로 준비, 복사본 candidate/play.html 에 해당 patch 적용. test-save-vm.cjs 실행하면 vm-results.json 생성. test harness는 in-memory test fixture만 사용한다.
