# 오재규 독립 성능 검증 도구 (CODE4)

게임 파일(`dev.html` 등)은 읽기만 한다. 시험 서버가 내주는 사본에만 변수 접근용 한 줄을 넣는다.
Node 22 와 Playwright(전역 설치 가능)만 있으면 된다. 이 폴더에서 실행한다.

| 명령 | 재는 것 | 걸리는 시간 |
|---|---|---|
| `node load.js pc720 0 1` / `node load.js iphone_land 50 4` | 첫 방문, 새로고침, 세계 생성 시간, 메모리. 인자는 기기, Mbps, CPU 배수 | 15~60초 |
| `node frame.js pc1080 1 5` | 수도 정지·걷기, 들판, 전투의 프레임과 계산 시간 | 35초 |
| `node tile.js pc1440` / `node tile.js pc1440 96` | 가만히 서 있을 때 바닥을 다시 그리는 횟수. 뒤 숫자는 캐시 칸수를 바꿔 원인을 확인 | 45초 |
| `node quality.js` | 자동 화질 낮춤이 걸리는 프레임 간격 | 30초 |
| `node prof.js pc1080` | 프레임당 비용이 큰 함수와 그리기 호출 수 | 30초 |
| `node fault.js` | 자산 404·끊김·절반 전송·무응답·지연과 복구, 저장 공간 부족 | 3분 |
| `node ext.js` | R2 리더가 막혔을 때 재시도 횟수 | 60초 |
| `node soak.js tour 2` / `node soak.js idle 20` | 127개 마을 순회, 장시간 메모리와 프레임 | 2분 / 지정한 분 |

- 다른 본문 시험: `QA_PAGE=/경로/후보.html node frame.js pc1080`
- 결과 저장 위치: `QA_OUT`(기본 `qa/perf/out`, 커밋하지 않음)
- 순수 계산 시간: `QA_DP=0.1 node frame.js pc1080`. 시험 환경에 GPU가 없으면 일반 실행의 fps는 화면 칠하기에 묶이므로 이 값과 함께 읽는다
- 메모리 비교: `node mem.js 3 이름=본문.html 이름=본문.html`
- 기기 이름은 화면 크기와 배율만 흉내 낸다. 그 기기의 속도가 아니다.
- 시간 측정(load, frame, tile, prof)은 한 번에 하나만 돌린다. 동시에 돌리면 수치가 섞인다.
- 외부 R2 리더는 늘 막아 둔다.
