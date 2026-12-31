# NPC 고해상도 대화 초상 + 실제 연속동작 원화 업그레이드 작업지시서 초안

## 1. 검수 및 범위
공개 v133, main 3481f0def68be4c19e44dcce15bedf6513120dd2, play.html SHA1 88cf2677c6 / 4,388,201B, rnx.js SHA1 5bcd6b89ed / 125,573B. 공식 art pin 16335b0ce56f4c3ef1779f6d0ac29fcc6834de36. 원격 읽기 전용, 임의 새 art job 생성 없음.
- 고유 원화 1,467명: 로엔287, 1번284, 2번292, 벨로나315, 실바네스283, 특수6. 1,439명 6표정 초상, 28명 몸만 등록. 런타임 alias hq7_0/vn_urs, hq7_2/vn_max는 동일 원화이므로 두 번 제작 금지. 실제 native RSI1469, 세계 생성 후 실존 NPC/XT1463, rsOk1454. 9명 제국 주둔병은 원래 국가 장비 조건 때문에 fallback, 특수6은 일반 outdoor에 미등장. 삭제 금지.
- 별밭 c126_0..22 23명 + e126촌장/i126여관/g126길드 3명 기존 원화까지 우선 26; 실바네스 elf1~7 283명 다음; 기타 1,158명. 원본/직업/국가/저장/대사 유지. 전역 미등록 NPC는 별도 작업으로 전수 확장. 정확한 1467 ID/원본 크기/pack/마을/직무/우선순위는 stable-npc-inventory.csv/json. 조사된 아이115/경비180 보호.

## 2. 원인과 실제 증거
- 원래 LOOK: 1536×1024 두 명, 얼굴 256×256 6칸, 약236px 높이. 실제 등록 얼굴 높이178~267px, 폭183~302px. 공식 packer는 얼굴 WebP q80/alpha88 (얼굴 S=.7 아님), 몸만 S=.7 축소. 몸 원본225px→중앙값164~166px. bust는 400×480 또는500×480 canvas에 최대1.42/1.48/1.72배 확대 후 CSS/DPR에서 다시 확대. 원화 정보량 부족. 코드 sharpening/AI 업스케일/반복 이미지로 대체 금지.
- 실제 pack hash 및 native DPR2 캡처 6명: 별밭 안드비오261×234, 발렌안나287×250, 경비병232×213, 은엽성 셀레라에253×237, 엘라 숲 아이 오르히르262×238, 로엔하임 윌워드188×243. native-source-contact.jpg의 원본 face crop 1:1 및 screenshot 발췌, full screenshot 6장 별도. 일반 대화 일부 화면 가장자리 portrait crop도 확인되었지만 해당 UI layout은 별도 문제.
- rsAct 14컷: 정지0, 앞걷기1·2(0 정지 혼합), 뒤3·4, 직업5·6, 대화7, 공격8·9, 맞음10/아픔11, 넘어짐12/다운13. walk의 phase=dt*sp*5.4. 실제 native 120Hz 2초 측정 성인 앞5.5/뒤3 변화/초, 노인3/2, 아이9.5/5, 경비4.5/2.5, 추격16.5/8.5. 오재규 hFrN RUNQ 4방향 7·7·8·8 distinct 컷, 실제 13/13/15/15 변화/초. 속도만 증가해도 같은 포즈가 깜박임. 실제 새 중간 포즈 필요.

## 3. 그림 제작 규격
모든 원화 실제 ImageGen 1536×1024 PNG, 완전 #FF00FF, 사용자 기준 중립적 깨끗한 색감, 기존 짙은 갈색 외곽선/2~3단계 명암/2.5~3등신. 실제 해당 주민의 승인 LOOK/ACTION와 실제 게임 초상을 원화 참조로 함께 사용. 동일 눈·귀·코·점·흉터·치아·피부·머리·수염·직업복·도구·체형. 글자/칸경계 없음, 잘림/중복인물/변형 금지. 새 job명/경로는 프로그래머 정의 후 사용.
- HD 얼굴 1명/시트, 3열2행 512×512 실제 셀. CALM/JOY/SAD/WOW/ANGRY/UNIMPRESSED 원래 6 mood 순서. 초상 opaque 높이430~475px, 넓은 얼굴은 왜곡 없이 셀 내 배치, 목표 높이 미달은 다시 그리기. 얼굴·모자·어깨 완전, 같은 얼굴 크기와 위치. 1467×6=8802 진짜 초상; 28 기존 초상 미등록 사람도 동일 body 참조 얼굴 제작.
- 이동 1명당 2시트. 4열4행 384×256 셀. 첫 시트 3/4 front right 8컷(첫 두 행), back right 8컷(뒤 두 행); 둘째 시트 front left/back left 각8. 실제 contactL/down/pass/up/contactR/down/pass/up. 발 기준과 머리 크기 일정, raw body 215~235px 높이, 팔/다리/옷/신발/도구 실제 방향. 대칭 캐릭터도 실제 4방향 우선; 비대칭 점/방패/도구 방향 좌우 반전 금지. 8 distinct 움직임, 다른 이미지 반복 금지. 오재규 원래 4방향 dir/back 구조 보존.
- 직업/대화/대기 최소16컷(4×4): 직업8(준비·조절·일·정리), 대화4(입/손), 대기4(호흡·고개·눈). 해당 직업 people.txt body6/7 역할과 도구 그대로 확장. 경비병 창·인사·근무·졸기·연습 기존 규칙, 농부에게 갑자기 칼 금지. 아이 놀이/공놀이/장난감 등 별도 무해한 행동.
- 공격/피격 최소16컷(4×4): 성인 공격8(준비·전환·타격·후속·회복), 피격/회복4, 넘어짐2, 다운/회복2. 기존 사람이 쓰는 도구만, 피격 때 무기 없음 등 기존 규칙. 아이 해당 시트는 실제 놀이 안전16컷으로, 공격/피격/죽음 포즈 금지. 실제 child guard 우회 금지. 공격 시간·데미지·RNG 불변.
- 최소5시트/명(HD1+이동2+생활1+행동1) 전체7335장. 별밭26명130장, 실바네스283명1415장, 기타1158명5790장. 파일 검수와 재작업 별도. 1명 기술pilot → 첫3명 상인 안드비오 c126_0/농부 발렌안나 c126_1/경비병 테오델 c126_22 + 아이 sample c34_13 → 별밭26 → 실바네스 → 기타. 기존 14컷 fallback 절대 삭제 금지.

## 4. 프로그래머 통합안 (아직 구현하지 않음)
1. 기존 RNI/RNX 및 14컷 데이터는 그대로: 안정 ID/원본 pack/저장/직업/대사 무변경. 새 versioned sidecar RN2 id→portrait/body blob offset/size, 6표정 rect·논리 footprint·head anchor, pose rect·foot anchor·frame sequence. 새 lazy rn2/<nation>_<job>_<part>.bin 파일명은 programmer 정의. 기존 core 시작 때 추가 preload 금지. rsOk 원래 통과하고 새 asset decode 완료한 경우만 새 renderer 선택, 누락/오류 시 기존 값 fallback. runtime alias는 같은 데이터.
2. HD 원화 crop 유지·WebP lossless/quality≥95 alpha_quality100. 기존 화면 logical footprint와 c._fc/_hd 유지. 400/500×480 논리 canvas를 유지하면서 DPR2까지 실제 backing store 검증 후 적용. 단순 canvas size 2배 금지: emo는 getImageData 400×400 및 transform1.75, DUI는 480 기준 alpha box, rsHd/관계 portrait는 _fc/_hd를 사용. NPC 전용 logical/backing 변환 모듈에서 감정/alpha/DUI/관계 포트레이트 좌표 검수 후 변경; 전환시 구버전 canvas 복원. 첫 루나 preGlobe 수정 건드리지 말 것. 첫 단계 512px 진짜 HD source 기존 logical canvas에 고품질 축소, 실 DPR2/3 비교; Retina는 논리·물리 분리 검증 후 적용.
3. 새 8 이동컷 dir/back, normalize s.ph mod TAU로 0..7 선택. 기존 walk 속도/거리/AI collision/path/발 위치 불변. 성인 8프레임 ≈10.3 변화/초, 노인6.2, 아이18.6, 순찰8.9; 7/8프레임인 재규와 같은 촘촘한 phase spacing이되 체형별 pace 유지. 빠른 경비추격 native 60fps 검사/필요시 24fps 렌더 제한 따로 QA, 이동 스피드 변경 X. 실제 8행동컷은 기존 progress p.an/s.atk/p._ru로 선택. rsAct 피해감지 side effect 두 번 호출 금지; 기존 공격8→9 타격 이벤트 등 timing/health/affinity/save 무변경. rsGd, rsFall, RSC, rider fallback 유지.
4. 모바일 메모리: 원래 RSM LRU face6/body46, pack blobs RSP_. 기존 body136.1MB+face123.8MB 압축 총259.95MB. 1467 고해상도 preload 금지. 현재 마을/현 대화 사람만 decode, 새 pack은 마을별 소단위(8~16명) lazy, bounded RGBA memory LRU 실제 메모리 수치 기준. Raw 1536 PNG는 기존처럼 art source 보존; 기존 game pack 교체 전에 staged integration, startup/메모리 검사.

## 5. QA 기준
- raw png 1536×1024, chunk<=600000, PNG signature/IEND/CRC/완전 decode/SHA1. 안정 ID row 매칭 100%, 얼굴/복장 일치, distinct pose, 잘림/마젠타 잔여 없음. 각 rect 정합/non-overlap/inside/positive alpha, foot anchor 같은 기준±2raw px; 장식/모자 때문에 몸 크기 변형 금지.
- 실제 pinned native game: 6표정×사람, DPR1/2/3, 568/667/844/932 가로와 회전/비대칭 safe area. 4dir×8 실제 연속 loop, 원래 이름/복장/장비, no repeated/fake movement. 26명 pilot 전량, 이후 마을 배치별. Missing decode fallback screenshot. Child safe guard/guard nation mismatch/기존 combat hit timing HP RNG/quest/AI/loot/save/collision 회귀 방지.
- 원본/실제 native 시각 QA/모든 프레임 rect+hash check. 사용자 중간 승인 요구하지 말고 PMO 검수 후만 반영. 이번 조사는 원화 추가 생성/원격 변경 없음.
