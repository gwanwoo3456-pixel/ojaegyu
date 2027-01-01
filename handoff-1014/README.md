# 1팀 코드 인계 (공개 1.014 기준, HOLD)

코드 변경분만 있습니다. 게임 파일·그림·소리·영상은 없고 main도 바꾸지 않습니다.

기준: 커밋 `7406163b1e1e3f4787bb8aefee2dffe52d8d5369` 의 `play.html`
SHA256 `e75d733fabc94c1b5ab9b3d8597497b33e84cd2750b5e93b4c8117936b7e34c1`

| 순서 | 파일 | 파일 SHA256 | 적용 뒤 play.html SHA256 |
|---|---|---|---|
| 1 | 01-outfit-bag-farhand-combined-1014.diff (옷 한꺼번에 바꾸기·가방 그림·먼 손) | `56dcff8609fbf29953b4c1c9f485ac557d2ebde8d197ab745dfdb7b4f5a26b2e` | `e7572b51760a8d8f815443b4764d1775ee5b4ec9a24a8327529b69647357d6fe` |
| 2 | 02-jail-weapon-keep-1014.diff (감옥 무기 영구 유실) | `edb0f932dae0aeec9b92a9667db147e00a8f2488ebb876636b44d7a77f67c019` | `b762c338c63b59f36eb53274d2390a834bf1f80be7dd768f81121014a253bfbe` |

2번만 1.014에 바로 적용하면 `b598f36f387a9f644cf11bfc24cf29bc5a05cff9bae21f151210a410bd3dcd03`

적용: play.html이 있는 폴더에서 `patch -p1 < 01-….diff` 다음 `patch -p1 < 02-….diff`

- 빈손: 별도 수정 없음. 1.014에 이미 있는 빈손 처리를 그대로 둡니다.
- 새 그림·소리·영상 인라인 추가 0. 946종 OFF는 건드리지 않습니다.
- 다른 버전에는 해시가 달라지므로 적용 뒤 실행·저장만 다시 확인해 주세요.
