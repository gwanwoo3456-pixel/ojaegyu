# 1팀 코드 인계: F15 건물 입구 가림 (HOLD)

코드 추가분 하나만 있습니다(두 줄 추가, 기존 줄 변경 0). 그림·소리·영상은 없고 main과 개발판도 바꾸지 않습니다.

- 파일 `door-clear-dev1015.diff` (7146바이트) `e97cca9be4c722185087715a0ec0d03ce4fa88c4765229ea220316b9b9808ef4`
- 최신 개발판(main `376c451`) play 결과 `c66b29aaa1524e87f92bdad86a2ef2b49f52e89c9e8dd6710beea21aafe4c596` → 적용 뒤 `8858698ea1e5b87952c61557c1024a95afa21605e1fa71423a856cbb51768aea` (4844395바이트)
- 이전 개발판(main `1c7865f`) `e023b86abc851c2a695e6667f029463974e6d8e20a3ac7254410a1927e6818ce` → 적용 뒤 `83b22e1febc1540ed4991334ed7b9a55b310cce89823697afa982e2025515f83`

내용: 기존 doorClearanceFix(64개 이동)와 같은 규칙으로 문을 가리던 나무 48개와 가로등 13개를 가까운 빈 풀밭으로 옮깁니다. 문 좌표, 나무·가로등 개수, 막힌 칸 수는 그대로입니다.
preview-from-1014.diff를 새로 만들고 dev.html의 크기·patchHash·resultHash도 함께 바꿔야 합니다.
