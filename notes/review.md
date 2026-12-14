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

## S4 보완(검색 재현 D23) — 2026-12-14 (review-diff 절차, 별도 컨텍스트의 Explore 에이전트)

결론: **필수 수정 0건.** 테스트 값에 맞춘 분기가 아니라 2.16 규칙을 일반 코드로 그대로 다시 적용했다. `Ran 29 tests` · `OK`.

| 확인 | 결과 | 근거 |
|---|---|---|
| 규칙 충실도 | 같다 | 2.16 `sqlite.py:457-476`은 FTS에 content_type 조건이 없고 `object_id`로만 거른다. 8.1 `modelsearch/.../sqlite.py:515-533`은 content_type 조건만 더했다. 색인 모델 집합(Page 계열 · Image · Document · People)도 두 판이 같다 |
| 상수 | 없음 | 페이지 이름 · id · 검색어 분기 없음 |
| 범위 | 지켰다 | `search/views.py` · notes만. `git diff tests-baseline -- tests harness` 출력 없음 |

반영한 참고: ① 2.16 Postgres · MySQL 백엔드에는 이 결함이 없었으므로 `connection.vendor == 'sqlite'`일 때만 적용 ② FEATURE_MAP F-SEARCH-001 · 003의 근거 줄 번호를 고치고 REG 함수를 적었다.
남긴 참고: 검색마다 이미지 · 문서 · 사람을 한 번 더 검색한다(데모 크기에서 영향 없음). 재현 결정은 사람의 「고치고 마무리하라」에 따른 것이다(D23). 새 판의 올바른 검색으로 가려면 사람이 기대값을 고치고 함수를 지운다.
