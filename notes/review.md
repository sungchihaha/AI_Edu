# 코드 리뷰 기록

## S2 — 2026-12-14 (review-diff 절차, 별도 컨텍스트의 Explore 에이전트)

결론: **필수 수정 0건.** `check` 이슈 0, 러너 끝까지 실행, 29개 중 27개 통과. 실패 2건은 S2 코드가 아니라 Wagtail 2.16 검색 백엔드 동작 때문(S3에서 처리).

| 확인 | 결과 | 근거 |
|---|---|---|
| 범위: tests · harness · .venv | 통과 | `git diff tests-baseline --stat -- tests harness .venv` 출력 없음 |
| 범위: 바뀐 파일 | 통과(예외 2건 기록) | 옛 마이그레이션 11개 import 경로만 변경(D19), static 새 폴더(D17) |
| static 새 파일 | 통과 | 원본 패키지 파일과 `cmp` 동일(CSS 1 · 글꼴 6) |
| 기능: 테스트 | 실패 2 (S2 원인 아님) | `Ran 29 tests` · `FAILED (failures=2)`, skipped 0 |
| 기능: 실패 원인 | 확인됨 | 2.16 `sqlite.py:457-476`이 content_type 없이 object_id로만 거름 → 이미지 id 39·42(「Rye Bread」 · 「Baking Soda」)가 빵 페이지 39·42(Bagel · Bammy)로 잡혔다 |
| 화면 HTML(head.html) | 같음(공백만 다름) | 둘 다 `/static/wagtailfontawesome/css/fontawesome.css` |
| check | 통과 | `no issues (0 silenced)` |
| 매핑 · ID | 통과 | `check_ids.py` → `[ID] 통과` |

참고(고치지 않음): FEATURE_MAP 근거 칸 줄 번호 밀림(S3 기록 때 맞춤) · production.py의 `ManifestStaticFilesStorage`(범위 밖) · 관리 화면 블록 아이콘 `fa-paragraph` · `fa-s15`는 패키지의 관리 CSS hook이 없어져 안 보일 수 있음(관리 화면 범위 밖) · `wagtail_hooks.py:10` 주석에 `modeladmin` 글자 1건(import 아님).
**S3 주의:** Bagel · Bammy를 결과에 넣는 분기(테스트 값에 맞춘 상수)는 규칙 위반이다. 재현 여부는 decisions.md에 따로 적는다.
