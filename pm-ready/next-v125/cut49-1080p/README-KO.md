# Cut49 루나에게 이불을 덮어주는 장면 — 최종 로컬 후보

- 실제 게임 v142 bdfbd793befd56d0666f632275bc382544398614: op/49.mp4 원본 1152x768 H.264 24fps 145컷, 6.041667초, 1,362,084B SHA1 ad3ad042a8. op/49.webp 1536x1024 243466B SHA1 79705a31d9.
- 실제 Grok 영상 원본 1728×1152 3:2, 24fps 145컷 6.041667초, AAC 스트림 포함. 24 시점 원본 정밀 접촉 시트 검수: 이불을 처음부터 끝까지 덮은 상태, 재규는 손바닥으로 이불 위에 가볍게 놓은 뒤 손을 떼고 물러남. 루나 완전한 옷/자는 자세/지도/펜 그대로. 이불 들거나 벗기는 장면 없음. 영상 자체 글자/자막/UI 없음.
- 최종 1728x972 중심 crop y90..1062, 1.111배 Lanczos 1920x1080. 영상 자체 원본을 1920으로 변환했으며 native 1080p로 처음부터 생성된 것은 아님. 최종 H.264 24fps 145컷 6.041667초 yuv420p SAR1:1, 오디오/자막/데이터 완전 제거. strict full decode PASS, 24 시점 최종 시각 QA에서도 머리·손·퀼·이불 유지.
- poster op/49.webp: 승인된 genuine ImageGen 1536x1024 PNG를 WebP q95로 변환, 인물·방·이불 원본 그대로. 영상 없을 때 쓰는 동일 그림.
- 49전용 fit patch: v142는 31/79/84만 1920x1080 aspect 보정 활성화되므로 단순 교체시 18.5% 세로왜곡 및 기존 확대에서 일어선 재규 머리 잘림. 현재 49에서만 16:9 contain 전체 그림, 3:2 포스터 동일 논리좌표로 안전 프레임, 비율 정확1:1. 844x390 기기는 좌우 약75px neutral bars으로 얼굴·손·이불을 완전히 보이게 한다. 원래 G 4대사/OVP timing/오리지널 anchor 값/다른 영상·BGM·게임 로직 불변. Final native 568/844/932 및 자동회전 390x844 16비디오+4poster 상태 20/20 GL error0/js errors0.
- 적용 시 반드시 실제 최신 main 기준 clean git apply --check, media exact SHA1/bytes 및 play.html 실제 SHA1/bytes recompute, 공식 버전번호 최신 main에서 정상 증가. 원격 stage/배포는 사용자 명시 승인 및 PMO 지시 후만. 이 ZIP은 private local candidate.
- 물리 아이폰 기기는 별도. QA native Chromium/정확 v142 renderer; 단 실제 음향은 final MP4에서 완전히 제거했으므로 기존 게임 엔진 자체 BGM/효과음만 원래대로.

Reassemble 49.mp4.00 through 49.mp4.13 in byte order, then validate SHA256 85208e44be7ab1778e7e9ffcf6137e1ed9382572cb165961746763275ae814b7 and byte length 8172415.
Only op/49.mp4, op/49.webp and 49-only diff; use latest main clean apply and manifest hash recompute. No unrelated changes.

