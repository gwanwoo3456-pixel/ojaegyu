# 1팀 코드 인계: 1.015 DEV 기준 (HOLD)

코드 변경분 하나만 있습니다. 게임 파일·그림·소리·영상은 없고 main과 개발판도 바꾸지 않습니다.

- 기준: 1.014 play.html에 main `c4675c3`의 `ops/dev-preview/preview-from-1014.diff`를 적용한 결과
  `a0382d0c83d40857dfc6e285bbed51aac717999d1d23662c7cc8e43c2a30d886`
- 파일: `equip-jail-on-dev1015.diff` (22718바이트)
  `d62f924165c7dca37a543cf0e85643901ceff944bfe68c104054faae4e5513c4`
- 적용 뒤: `da28c5fe906d7a04ca204f964712b66923d2113e5684793e2e9e76e834056977` (4825633바이트)
- 적용: play.html이 있는 폴더에서 `patch -p1 < equip-jail-on-dev1015.diff`

들어 있는 수정: 옷 한꺼번에 바꾸기, 가방 그림, 먼 손 무기, 감옥 무기 영구 유실.
`dev.html`은 바로 패치할 수 없습니다. preview-from-1014.diff를 새로 만들고 dev.html 안의 patchHash·resultHash·크기 값을 함께 바꿔야 열립니다.
