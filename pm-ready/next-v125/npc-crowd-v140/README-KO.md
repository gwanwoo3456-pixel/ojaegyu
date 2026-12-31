# 하튼 촌 주민 군집/말풍선 겹침 v140 독립 후보

**기준 공개 main 6ad29b223f37bba678627147ee0cbbb801233058**, play SHA256 da644611c3b0e6f129812b76d56b0b7684685cce2b5f5ef98df590c9b3ecfc59. 사용자 화면 실제 하튼 촌·로엔 701년3월3일13시. 공개/원격/사용자 저장 수정 없음.

## 확인된 원인
- phase: 대부분 일반 성인 일과 식사(12시~13.3시, 개별 offset ±.8). 기존 goalOf eat는 모두 여관 V.fx,V.fy 반경2.6으로 보내고 free1은 똑같은 보행 가능 타일 가운데를 무작위로 반복 선택. spawnV는 여러 시민을 중복 위치에 즉시 생성. 이후 기존 충돌 walk는 이미 점유된 최종 목표에서 기다리도록 설계되어 여관 앞 군집/줄막힘 발생.
- citArt는 모든 말풍선을 실제 겹침 검사 없이 출력. 기존 대화 state는 유지하되 일반 ambient 텍스트는 실제 world-space 사각형이 겹칠 때만 순차 표시.
- 대도시 독립 경로 버그: tpath typed arrays 4096칸 고정, 실제 R34=77²(5929), R46=101²(10201). 남쪽/동쪽 경로가 null 또는 잘못된 경로로 처리. 버퍼 크기만 필요할 때 늘리고 기존 BFS/이동/충돌 조건은 그대로.

## 수정 범위 (두 독립 패치)
1. npc-crowd-only-v140.diff: 원래 개인 phase/직업/집/좌표/주민 ID/이동 법칙 유지. 실제 일반 주민 중 안정적으로 선택된 일부는 점심시간 본인 작업지/집 인근에서 쉬고 나머지 여관 주변의 도달 가능한 서로 다른 위치. 통행 가능한 실제 타일, 기존 물리 collider, 다른 주민 점유 및 목표 예약, 플레이어, 문앞 여유를 검사. 구역 밖 무작위 분산 또는 살아있는 주민 텔레포트 없음. 예약은 WeakMap(저장 데이터에 추가 없음). 초기 생성 후 기존 imperial guard 추가 때문에 한 케이스에서 실제 겹침 발견; 스폰 완료 전 해당 일반 주민만 안전한 인근 후보로 조정. 경비병 위치/직업/AI 자체는 변경하지 않음. 이야기/튜토리얼·축제·스크립트/전투/대화 진행/도망/적대 섬·점령군 등 제외.
2. tpath-capacity-v140.diff: 원래 4096 버퍼가 부족한 큰 마을에서만 tq,tp 배열을 w*w로 확장. 보행 조건, BFS 방향/선택, 타일/충돌 수정 없음. 두 패치 독립 적용/역적용 가능. 큰 도시 시민 배치에도 직접 필요하므로 함께 통합 권장.
3. npc-crowd-v140.diff: 위 두 패치의 combined diff. 중복 적용 금지. Combined source cfe0064784ab620d80bb3979e0105f04a1132a607cca2ed44e59b0f70662d986.

## 실제 native 증거
Chrome for Testing 131 headless, 실제 v140 game world, 기존 공개 그림/코드와 일회용 테스트 상태(실제 user save 아님), 동일 fixture RNG. 기타 음원은 미로드/무음. 태그 /*TEST*/에 읽기/테스트 상태 실행 hook만 추가; 생산 후보에는 hook 없음. 기존 user screenshot 원본은 ZIP에 미포함.

- 실제 전체 127개 마을 13시 전수 초기 스폰. 전체 시민(경비병 포함) 4075→4075, 일반 3490→3490, 일반 시민 실제 몸 충돌 겹침877→0, 완전 동일좌표 중복688→0, 잘못된 지면 footprint18→0. 일반↔경비병0→0, 기존 경비병 서로 겹침51→51(동일 경비병 pair ID와 좌표 완전 일치). 실제 국가/마을/경비병 수 변경 없음.
- 실제 하튼 촌/카센 촌/로엔하임 5시각 스폰과 6.4초 주민 tick, 네 마을(솥뚜껑 R46 포함) 실제 11:30→12:30/13→14/17→19 경로 전환 20초/14.4초. 표본 후보 일반 시민 몸 겹침0, 동일 주민 수; 여관 반경3.5 타일 사람 예: 하튼 13시 실제 동일 카메라 21→6, 카센24→7, 로엔30→10, 솥뚜껑27→11.
- 9개 실대사 fixture 겹침 사각형 기준 baseline20쌍, 후보 렌더0쌍. speech 상태/문장 전부 보존, 선택 NPC/경비병/스크립트·긴급 항의 우선 유지. 실제 role guard/tutorial festival/mus/xv/scripted/gq/cv/flee 제외 확인. 최초 자연 스폰 및 전후 screenshot 실제 Loen sprite 24/24 ready, 공개 rn/0_7.bin과 rn/0_9.bin 기존 manifest SHA1/길이 검증. 같은 카메라/주민/701년 3월3일13시 현지 시각 전후 화면. 비교 이미지는 late guard spawn-only 추가 이전 Hattun proof이며 그 변경은 Astell imperial guard 한 케이스에 한정; 최종 Hattun 127 전수 결과 무변동.
- 독립 capacity-only actual tpath guard 포함. 하튼 1560/1560 동일경로, 카센2756/2756 동일경로. 로엔2500→4830 유효(+2330), 경비 경로196→540. 솥뚜껑902→8010 유효(+7108), 경비224→1368. 기존 유효 경로 유실0, 작은 마을 경로 signatures 완전 일치. 대도시 복원 경로는 실제 tile-contiguous, 기존 valid 중 경로50/18개는 확장된 범위로 경로가 바뀜.
- 스폰 비용 같은 headless fixture median3.1→8.8ms, max13.5→50.7ms(대도시), 스폰 시점 및 기존 목표 갱신에만 추가 계산. 실제 iPhone/Android FPS 및 장시간 부하 여전히 별도.
- 다른 staged combat49, class-select, HD1 및 crowd/capacity 5패치 양 순서 exact coapply/reverse와 inline scripts 5/5 PASS, 통합 SHA b95511c3e5fd0c3b4b3ee38e718bfab72444163253f5dda6be2ed5c464b2a143. 다른 기능 runtime은 이 검수에서 재실행하지 않았다. Native 테스트 page errors0.

No remote deployment. All numbers verify local isolated actual engine/native methods, no user storage. Source retained separately; raw route signatures and native fixtures included for independent replay.
