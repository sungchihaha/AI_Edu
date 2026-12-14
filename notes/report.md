# 전후 비교 보고 — Wagtail 2.16 → 8.1 (2026-12-14)

**결론: 완료 조건 넷 모두 충족.** 검색 2건 실패는 원본 검색 결함을 앱 코드에서 재현해 고쳤다(D23). 남은 확인: 좁은 창 ☰ 펼침을 눈으로 보지 않았다.

## 1. 판 — 충족
| 줄 | 명령 | 출력 |
|---|---|---|
| Python | `.\.venv312\Scripts\python.exe --version` | `Python 3.12.16` |
| Wagtail · Django | `.\.venv312\Scripts\python.exe -m pip show wagtail django` | `wagtail 8.1.1` · `Django 6.0.11` |
| 원본 | S0 백업 `..\pip-before.txt` | wagtail 2.16.3 · django 4.0.10 · Python 3.10 |
| 점검 | `manage.py check` / `makemigrations --check --dry-run` | `no issues (0 silenced)` / `No changes detected` |

## 2. 테스트 — 충족
| 줄 | 명령 | 출력 |
|---|---|---|
| 원본 `.venv` | S0 기록 | `Ran 29 tests` · `OK` |
| 새 판 `.venv312` | `manage.py test tests --testrunner tests.runner.SnapshotRunner` | `Ran 29 tests` · `OK` — 건너뜀 0 |
| 고치기 전 | 같은 명령(S3 · S4) | `FAILED (failures=2)` — `SearchTests.test_results` q=`bread` · q=`baking`에서 Bagel · Bammy가 빠짐 |
| 원인 | 2.16 `sqlite.py:457-476`은 색인 항목을 content_type 없이 object_id로만 맞춘다. 이미지 39 「Rye Bread」 · 42 「Baking Soda」가 빵 Bagel(39) · Bammy(42)로 잡혔다. 새 판은 이를 바로잡았다 | review.md · decisions D22 |
| 고친 것 | `search/views.py` `_legacy_shared_id_matches` — 2.16 규칙을 일반 코드로 재현(상수 없음) | decisions D23 |
| 테스트 · 기대값 변경 | `git diff tests-baseline --stat -- tests harness` | 출력 없음(기준점 그대로) |
| ID | `check_ids.py` | `[ID] 통과` |

**나중에 정할 수 있는 것:** 새 판의 올바른 검색으로 가려면 사람이 기대값에서 Bagel · Bammy를 빼고 `_legacy_shared_id_matches`와 그 호출 한 줄을 지운다.

## 3. 화면 — 충족(HTTP 확인, 브라우저 눈 확인은 하지 않음)
`runserver 8041` 새 서버에서 `/` · `/breads/` · `/blog/` · `/locations/` · `/gallery/` · `/contact-us/` · `/search/?q=bread` · `/sitemap.xml` · `/api/v2/pages/` · `/api/v2/images/` 모두 `200`. 아이콘 CSS · 글꼴 `/static/wagtailfontawesome/...` `200`. 홈 HTML에 `<link rel="stylesheet" href="/static/wagtailfontawesome/css/fontawesome.css">`와 `navbar-toggle`(☰) 단추가 있다. 메뉴 · 공용 화면 · 블로그 · 빵 · 매장 · 문의 테스트는 통과했다. **좁은 창 ☰ 펼침은 눈으로 보지 않았다**(Playwright · Chrome 미연결).

## 4. 데이터 — 충족
| 대상 | 올리기 전 | 올린 뒤 |
|---|---|---|
| API `/api/v2/pages/` total_count | 30 (기준 기대값 `{"pages":30}`) | 30 |
| API `/api/v2/images/` total_count | 37 | 37 |
| `wagtailcore_page` · image · formsubmission (sqlite) | 31 · 37 · 2 | 31 · 37 · 2 |
| 검색 기록 `wagtailsearch_query` → `wagtailsearchpromotions_query` | 8 (`querydailyhits` 8) | 8 (8) — `migrate`가 옮기지 않아 빼 두었다 다시 넣었다(D21) |
| 백업 | `bakerydemodb` sha256 = `..\bakerydemodb.before` = `cd506454…` | — |
| 색인 | — | `update_index` → `indexed 72 objects` |

## 5. 커밋
`git log --oneline`: S0 `779e5ed` · S1 `f636882` · S2 `3bc4e3c` · S3 `7b9868b` · S4 `bca2126` · 검색 재현(D23) 이 커밋. 기준점 태그 `tests-baseline`(`5a1cd9b`).

## 남은 위험
API v2는 8.2부터 경고 · 9.0 제거 / 관리 화면 블록 아이콘 `fa-*`는 관리 CSS hook이 없어져 안 보일 수 있음(범위 밖) / `production.py` · 운영 `ManifestStaticFilesStorage`와 `{% static %}`(범위 밖) / 이 세션은 deny 규칙이 걸리지 않았다(D15).

## 제출 — 2026-12-14
- 제출: 저장소 URL https://github.com/sungchihaha/AI_Edu (public — GitHub API `"visibility": "public"`)
- 제출 시점 결과 커밋: `94b558f`(검색 재현 D23, `Ran 29 tests` · `OK`) · 기준점 태그 `tests-baseline`(`5a1cd9b`) · `legacy-start` 원격에 있음
- 완료 조건 넷: 판 · 유저 기능(29/29) · API · 데이터 · 커밋 모두 충족. 좁은 창 ☰ 펼침은 눈으로 보지 않았다
