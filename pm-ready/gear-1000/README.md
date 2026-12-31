# 오재규 장비 1,000종 — 기획 및 원화/구현 계약

기존 54종 유지, 신규 946종 정의. 실제 신규 원화·애니메이션·게임 활성화 0. 기존 main 및 게임 파일 변경 금지. 전체 원본 카탈로그와 검증 및 작업지시서는 4개 파일로 분할했다.

```sh
cat catalog.zip.0 catalog.zip.1 catalog.zip.2 catalog.zip.3 > catalog.zip
sha256sum catalog.zip
unzip -t catalog.zip
unzip catalog.zip
```

정확한 ZIP 크기: 1085524 bytes. SHA256: c23980379325d0c89643540d81bbb32bec3f342d90605a6789db4bfe4fd78771
분할 크기: 300000 / 300000 / 300000 / 185524 bytes.

세부 기획은 README-KO.md 및 ZIP 내부 catalog1000.csv, art-jobs-new946.json, runtime-candidate-new946-disabled.json을 참조. 실제 기존 플레이/장착/저장 호환과 7직업·8방향·28스킬의 고유 원화 동작 검증을 거쳐 검수된 것만 배포한다. 새 데이터는 기본 비활성, 원화 제작 및 실제 통합은 별도 진행.
