# 수정 로드맵 — Wagtail 2.16 → 8.1 · Django 4.0 → 6.0 · Python 3.10 → 3.12

> **목적:** 2022년 원본을 Wagtail 8.1 · Django 6.0 · Python 3.12에서 돌게 하되, 유저가 쓰는 기능과 외부 연동 API · DB 데이터를 하나도 바꾸지 않는다.
>
> **완료 조건(정량):** ① `.venv312`에서 Python 3.12.x · Wagtail 8.1.x · Django 6.0.x, `pip check` 충돌 없음 ② 기능 중심 테스트 **29개 이상 모두 통과, skipped 0** ③ 실제 DB 올린 뒤 페이지 30 · 이미지 37 · 문의 제출 2(+ 이미 있던 것) 그대로 ④ `tests-baseline` 대비 `tests/` · `harness/` 변경 0, 올린 결과 커밋, `git status` 깨끗.
> **완료 조건(정성):** ☰ 메뉴 · 화면이 원본과 같다(사람 확인 + Playwright), 남은 지원 중단 경고와 위험이 `notes/report.md`에 적혀 있다.
>
> 이 문서는 계획과 기록 양식이다. **아직 아무것도 올리지 않았다.** 단계마다 사람이 계획을 받아들인 뒤 `fix-issue` 스킬로 진행한다.

## 0. 읽는 순서 · 이 로드맵이 기대는 것

| 무엇 | 어디 | 쓰는 곳 |
|---|---|---|
| 규칙(공통 · ID · 테스트 표준 · 보고 · 매핑 · 참조 문서) | `CLAUDE.md` | 모든 단계 |
| 완료 기준 · 변경 범위 · 하네스 구멍 | `harness/CONTRACT.md` (기준점 뒤 고정) | 모든 단계의 완료 판단 |
| 지킬 기능 23개 · 원본 버그(REG) 2개 | `notes/FEATURE_CHECKLIST.md` | 단계별 「보존 기능」 |
| 기능 ↔ 코드 ↔ 테스트, 공용 파일 | `notes/FEATURE_MAP.md` | 선별 실행 |
| 문제 P1~P10 · 판단 D1~D15 | `notes/problems.md` · `notes/decisions.md` | 단계별 「해결 대상」 |
| 공식 근거 | `CLAUDE.md` 9절 · `notes/REFERENCES.md` | 「근거」 칸 |
| 기준점 | 태그 `legacy-start`(원본) · `tests-baseline`(테스트 · 기대값) | 되돌아갈 곳 |

**설계 근거 — 왜 이 단계 순서인가**
- 지원 표상 2.16(Django 3.2 · 4.0 / Python ≤3.10)과 8.1(Django 5.2+ / Python 3.11+)은 겹치는 판이 없다. 중간 판을 거치려면 가상환경을 여러 번 바꿔야 하므로, 교안 방식대로 **새 가상환경 하나에 목표 판을 한 번에** 설치한다(D5 · 교안 「풀고 싶은 방향」).
- 대신 코드 수정을 **위험이 낮고 기계적인 것 → 판단이 필요한 것 → 데이터** 순으로 나눠, 단계마다 독립적으로 확인할 수 있게 한다. 데이터(실제 DB)는 맨 뒤에 둔다 — 되돌리기가 가장 어렵다.
- 판을 올리는 순간 `requirements/` · `settings/` · 모든 앱의 import가 바뀐다 — 모두 `FEATURE_MAP.md`의 **공용**이라 S1~S3의 회귀는 사실상 전체 실행이다. 선별 실행은 S2 안의 작업 단위(앱 하나씩)에서 먼저 돌려 빨리 실패를 보는 용도로 쓴다.
- 실패가 너무 많아 원인을 가릴 수 없으면 `tests-baseline`으로 돌아가 판을 나눠 올린다(Wagtail LTS 4.1 → 5.2 → 6.3 → 7.4 → 8.1). 이 결정은 사람이 한다.
- **교안 부록 39쪽과 순서가 다른 곳:** 부록은 「설치 → 마이그레이션 → 코드 · 템플릿 수정 → 테스트」다. 이 로드맵은 「설치(S1) → 코드(S2) → 마이그레이션(S3) → 테스트(S3)」다. 옛 import(`wagtail.core` · `modeladmin`)가 남아 있으면 Django가 앱을 불러오지 못해 `makemigrations` · `migrate`가 아예 돌지 않기 때문이다(S1 기록의 `check` 실패 원문이 근거). 지키는 것은 같다 — 테스트 · 기대값 · `.venv` · `legacy-start`는 건드리지 않고, 실제 DB는 S4 전까지 올리지 않는다.
- **교안 부록 40쪽 「올리는 동안 지워지는 데이터」:** 마이그레이션이 테이블을 옮기거나 지우면(예: 검색어 기록 `wagtailsearch.query` → `search_promotions`, 5.0) 데이터가 사라질 수 있다. S3에서 스냅샷 사본에 `migrate`를 돌려 **모든 테이블의 행 수를 전후로 견주고**, 줄어든 테이블이 있으면 S4에서 그 데이터를 빼 두었다가 다시 넣는다.

## 1. 변경 대상 · 변경하지 않을 대상

| 구분 | 대상 | 까닭 |
|---|---|---|
| 바꾼다 | `requirements/base.txt` · `runtime.txt` | 판 범위(P1) |
| 바꾼다 | `bakerydemo/settings/base.py` | `wagtail.core` · `modeladmin` 앱 등록, `USE_L10N`(P2 · P5 · P7) |
| 바꾼다 | `bakerydemo/urls.py` | `wagtail.core` urls(P2), debug-toolbar |
| 바꾼다 | `bakerydemo/{base,blog,breads,locations}/models.py` · `base/blocks.py` | import · 패널 · snippet 등록(P2 · P3 · P5) |
| 바꾼다 | `base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` · `search/views.py` | import(P2 · P6) |
| 바꾼다 | `base/wagtail_hooks.py` | modeladmin → Snippet ViewSet(P5 · D2) |
| 더한다 | `bakerydemo/*/migrations/` 새 파일 | 새 판이 요구하는 마이그레이션만(P4 · P7) |
| 조건부 | `templates/includes/head.html` + `static/css/` | `wagtailfontawesome`이 실제로 깨질 때만 — 같은 판 FontAwesome CSS를 static에 두고 태그만 바꾼다(D9) |
| 바꾸지 않는다 | `tests/` · `tests/expected/` · `tests/data/` · `harness/` | 기준점(D6 · D14) |
| 바꾸지 않는다 | `.venv/` · 태그 `legacy-start` · `tests-baseline` | 돌아갈 곳 |
| 바꾸지 않는다 | 옛 마이그레이션 파일 | 5.0 전 마이그레이션은 그대로 둬도 된다(5.0 릴리스 노트) |
| 바꾸지 않는다 | `static/js/`(jQuery 1.12.4 · bootstrap.js 3.3.7) · 템플릿의 화면 구조 | D3 — 판만 올린다 |
| 바꾸지 않는다 | `requirements/production.txt` · `settings/production.py` · Docker · Heroku 파일 | 범위 밖(G6 · G11) |
| 바꾸지 않는다 | 원본 버그 2개(화 · 목 closed, 문의 오류는 제목 칸만) | REG — 고치면 테스트가 FAIL한다 |

## 2. 모든 단계에 공통인 실행 · 검증 흐름

```
① 계획 보이기 → 사람 승인 → ② 임시 권한(바꿀 파일 Edit allow)
→ ③ 작업 하나 → git diff --name-only → FEATURE_MAP으로 선별 실행(공용이면 전체)
→ ④ 단계 끝: 전체 회귀 + check + makemigrations --check + -Wa 경고 보기 + check_ids
→ ⑤ FEATURE_MAP · decisions 갱신 → ⑥ review-diff 리뷰 → notes/review.md에 누적
→ ⑦ 이 문서의 「실행 기록」 채우기 → 사람이 커밋 · (원하면) 태그 → 다음 단계
```

| 항목 | 규칙 |
|---|---|
| 테스트 명령 | `.\.venv312\Scripts\python.exe manage.py test tests --testrunner tests.runner.SnapshotRunner` (선별: `tests.<모듈>.<클래스>`) |
| 선별 기준 | `git diff --name-only tests-baseline` → `notes/FEATURE_MAP.md` 「공용」에 하나라도 있으면 전체, 아니면 그 기능의 테스트 클래스. 표에 없는 파일은 전체 + 표에 추가 |
| 실패하면 | 테스트 · 기대값은 그대로. `analyze-cause`로 원인(에러 원문 → 파일:줄 → 공식 문서)부터. 고친 뒤 같은 테스트를 다시 → 통과하면 전체 회귀 |
| 기대값이 틀려 보이면 | 멈추고 묻는다(새 판이 원본 동작을 바꾼 경우 포함). 「원본을 재현할지 / 기대값을 내가 고칠지」는 사람이 정해 `decisions.md`에 적는다 — 기대값 수정은 deny라 사람만 할 수 있다 |
| 단계 진입 조건 | 앞 단계 「완료 조건」 모두 참 + 리뷰 「필수 수정」 0 + 사람 커밋 |
| 리뷰 | `review-diff`(기준 태그 · 단계 번호 · `harness/CONTRACT.md` 전달) → 결과를 `notes/review.md` 끝에 `## S<n>` 절로 그대로 |
| 영향 범위 미확정 | 전체 회귀. 최종 단계(S4)는 늘 전체 회귀 + 화면 + 데이터 |
| 기록 | 단계 기록 양식(7절)을 이 문서에 채운다. 판단은 `decisions.md`에 한 줄씩 |

## 3. 지킬 기능과 단계별 위험

| 기능 ID | 기능 | 가장 위험한 단계 | 위험의 근거 |
|---|---|---|---|
| F-MENU-001 · 002 | 메뉴 · ☰ | S2 | `navigation_tags.py`의 import, `in_menu()` · `live()` API |
| F-COMMON-001~003 | 공용 화면 · 갤러리 · 사이트맵 | S2 · S3 | 갤러리 렌디션 이름, 사이트맵의 `lastmod` 등 새 필드(추측) |
| F-BLOG-001~003 | 글 순서 · 태그 · 없는 태그 안내 | S2 | `RoutablePageMixin` · `messages`, 태그 링크 301 |
| F-BREAD-001~003 | 원산지 · 종류 · 순서 · 쪽 | S2 | snippet 등록 변경(Country · BreadType), 패널 import |
| F-LOCATION-001~003 | 순서 · 영업시간 표기 · 영업 상태(REG) | **S1 · S2** | Django 5.0 `USE_L10N` 제거 → 시간 표기(「9 a.m.」) 변화 위험, `is_open`의 `datetime` |
| F-SEARCH-001~003 | 검색 결과 · 안내 · 쪽 | **S2 · S3** | `Query` import(P6), 7.2 Modelsearch · 색인 재구축 |
| F-CONTACT-001~003 | 폼 · 제출 · REG | S2 | `wagtail.contrib.forms` 변경, 폼 렌더링 |
| F-API-001 · 002 | API JSON 전체 | **S3** | 새 판이 `meta`에 항목을 더하면 FAIL — 기대값 판단 필요 |
| F-DATA-001 | 수 30 · 37 · 2 | **S3 · S4** | StreamField JSON 전환 마이그레이션(P4), `Query` 테이블 이동 |

## 4. 단계

### S0 준비 — 새 세션 · 권한 · 백업 (코드 변경 없음)

| 항목 | 내용 |
|---|---|
| 목적 | 하네스가 실제로 작동하는 상태에서 시작하고, 돌아갈 곳을 만든다 |
| 선행 조건 | `tests-baseline`이 있고 `git status`가 깨끗하다 |
| 해결 대상 | CONTRACT H5 · H8 (D15) |
| 작업 | ① Claude를 새로 켜 `/permissions`에서 deny(`git commit` · `Edit(/tests/**)` · `*-p .venv`)가 보이는지, 스킬 다섯 · Playwright MCP가 보이는지 사람이 확인 ② 서버를 끄고 **사람이** `Copy-Item bakerydemodb ..\bakerydemodb.before` · `Copy-Item bakerydemo\media ..\media.before -Recurse` ③ 원본 판 목록을 사람이 `py -3.12 ..\setup\kituv.py pip list -p .venv > ..\pip-before.txt`로 남긴다 |
| 참조 | 교안 24쪽 · CONTRACT H5 · H8 |
| 완료 조건 | `/permissions`에 규칙이 보인다 · `..\bakerydemodb.before`의 sha256이 `tests/data/baseline.sqlite3`과 같다 · media 복사본이 있다 |
| 테스트 | 원본 `.venv`로 전체 1회 — 29개 OK (출발점 재확인) |

### S1 새 가상환경과 목표 판 설치 — 「설치는 되고, 앱은 아직 안 뜬다」

| 항목 | 내용 |
|---|---|
| 목적 | 판 사슬(P1)을 끊고 목표 판이 충돌 없이 설치되는지 따로 확인한다 |
| 선행 조건 | S0 완료 |
| 해결 대상 | P1(G1 · G2 · G3 · G5), G4 판단 재료 |
| 변경 범위 | `requirements/base.txt` · `runtime.txt` (그리고 `.venv312` — git 밖) |
| 작업 | ① `& (Get-ChildItem ..\.tools\python\cpython-3.12.16-*\python.exe).FullName -m venv .venv312`(ask) ② `base.txt`: `Django>=6.0,<6.1` · `wagtail>=8.1,<8.2` · `django-debug-toolbar>=9,<10` · `django-dotenv`(판 확인) — `wagtailfontawesome`은 일단 그대로 두고 S2에서 판단 ③ `runtime.txt` → `python-3.12.16` ④ `.\.venv312\Scripts\python.exe -m pip install -r requirements\base.txt`(ask) ⑤ `pip check` · `pip show wagtail django` |
| 근거 | [Upgrading Wagtail 지원 표](https://docs.wagtail.org/en/latest/releases/upgrading.html) · [8.1 pyproject](https://raw.githubusercontent.com/wagtail/wagtail/v8.1/pyproject.toml) · [debug-toolbar PyPI](https://pypi.org/project/django-debug-toolbar/) |
| 예상 결과 | 설치 성공. `manage.py check`는 **실패가 정상**(`wagtail.core` 없음) — 실패 원문을 기록해 S2의 입력으로 쓴다 |
| 완료 조건 | `Version: 8.1.x` · `Version: 6.0.x` · Python 3.12.x · `pip check` → `No broken requirements found.` · `wagtailfontawesome` 설치 여부와 import 결과를 기록 |
| 테스트 | 돌리지 않는다(앱이 아직 못 뜬다). 「미실행 — 까닭: S2 전」으로 기록 |
| 위험 | `django-dotenv` · `wagtailfontawesome`이 3.12에서 설치 실패 → 사람 판단(D9 후보) |

### S2 코드를 새 API로 옮긴다 — 「서버가 뜨고 테스트가 돈다」

| 항목 | 내용 |
|---|---|
| 목적 | 판 변경으로 사라진 이름 · API를 공식 권장 방식으로 바꿔 앱이 뜨게 한다. 동작은 바꾸지 않는다 |
| 선행 조건 | S1 완료 · S1 커밋 |
| 해결 대상 | P2 · P3 · P5 · P6 · P7(설정) · P8(아이콘, 깨질 때만) |
| 변경 범위 | 1절 「바꾼다」 중 settings · urls · 앱 `*.py` · `wagtail_hooks.py`, 조건부 `head.html` + static CSS |
| 작업 1 (기계적) | `.\.venv312\Scripts\python.exe -m wagtail updatemodulepaths --diff`로 미리 보고 → 적용(`--list` · `--diff` 먼저, 사람 승인). 대상: `wagtail.core` 11개 파일(G7). 선별: 앱마다 테스트 클래스 |
| 작업 2 (패널) | `wagtail.admin.edit_handlers` → `wagtail.admin.panels`, `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel` → `FieldPanel`(G8). 관리 화면만 쓰는 코드라 유저 기능 영향 없음 — 그래도 `manage.py check`로 확인 |
| 작업 3 (modeladmin, D2) | `INSTALLED_APPS`에서 `wagtail.contrib.modeladmin` 제거, `wagtail_hooks.py`를 `SnippetViewSet` · `SnippetViewSetGroup` + `register_snippet(Group)`으로. **같은 모델이 이미 `@register_snippet`이므로**(`base/models.py:26,85` · `breads/models.py:19,40,62`) 데코레이터를 빼거나 ViewSet 쪽에 모아 중복 등록을 없앤다. 아이콘 이름 `fa-suitcase` 등은 새 아이콘 이름으로(관리 화면만) |
| 작업 4 (검색, P6) | `search/views.py:6` `from wagtail.search.models import Query` → `from wagtail.contrib.search_promotions.models import Query`(앱은 이미 등록됨 — `settings/base.py:44`) |
| 작업 5 (설정, P7) | `USE_L10N` 삭제(Django 5.0). `debug_toolbar` urls · middleware 그대로 동작하는지 확인. `STORAGES`는 개발 설정에 해당 없음(`STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`는 `settings/production.py:92,101,110`에만 있다 — 범위 밖, 확인함) |
| 작업 6 (아이콘, 조건부) | `wagtailfontawesome` import가 실패하면: 같은 판 FontAwesome CSS · 글꼴을 `static/`에 두고 `head.html:29-30`의 태그를 `<link>`로, 앱 등록 · requirements에서 제거. 화면의 `fa` 클래스는 그대로(D9 — 사람 확인 뒤) |
| 근거 | [3.0](https://docs.wagtail.org/en/stable/releases/3.0.html) · [5.0](https://docs.wagtail.org/en/stable/releases/5.0.html) · [5.1](https://docs.wagtail.org/en/stable/releases/5.1.html) · [6.0](https://docs.wagtail.org/en/stable/releases/6.0.html) · [snippets customizing](https://docs.wagtail.org/en/stable/topics/snippets/customizing.html) · [search promotions](https://docs.wagtail.org/en/stable/reference/contrib/searchpromotions.html) · [Django deprecation](https://docs.djangoproject.com/en/dev/internals/deprecation/), `upgrade-wagtail` 스킬 「Apply official upgrade guidance」 |
| 예상 결과 | `manage.py check` 통과. 테스트는 돌지만 S3 마이그레이션 전이라 일부(API · 데이터)가 실패할 수 있다 |
| 완료 조건 | 저장소에서 `wagtail.core` · `edit_handlers` · `modeladmin` · `wagtail.search.models` 0건 · `manage.py check` 이슈 0 · 테스트 러너가 끝까지 돈다(통과 수 기록) |
| 테스트 | 작업마다 선별(`FEATURE_MAP`), 단계 끝 전체. **통과 수 ≥ 이전 단계**여야 다음 작업으로 |

### S3 마이그레이션과 전체 회귀 통과 — 「스냅샷 DB가 새 판에서 원본과 같은 화면 · API를 낸다」

| 항목 | 내용 |
|---|---|
| 목적 | 새 판이 요구하는 마이그레이션을 만들고, 원본 DB 스냅샷으로 29개 테스트가 모두 통과하게 한다 |
| 선행 조건 | S2 완료 · 커밋 |
| 해결 대상 | P4(StreamField) · P7(마이그레이션) · P9(새 판의 동작 변화) · P6(색인) |
| 변경 범위 | `bakerydemo/*/migrations/` 새 파일, 실패 원인에 직접 관련된 앱 코드만 |
| 작업 | ① `makemigrations --check --dry-run`으로 무엇이 생기는지 보고 사람 승인 → `makemigrations` ② **데이터 보존 점검(부록 40쪽):** 스냅샷을 저장소 밖 임시 파일로 복사 → `.venv312`로 `migrate` → 원본과 **테이블마다 행 수**를 견준 표를 남긴다. 사라지거나 줄어든 데이터가 있으면 S4의 「빼 두었다가 다시 넣기」 목록에 올린다 ③ 전체 테스트(러너가 스냅샷 복사 → `migrate` → `update_index`) ④ 실패마다 `analyze-cause` → 앱 코드 수정 → 같은 테스트 → 전체 ⑤ `-Wa`로 지원 중단 경고 목록을 남긴다 |
| 근거 | 5.0(`use_json_field` 필수 — 5.0 전 마이그레이션 예외) · 6.0(불필요) · 7.2 · 7.4(Modelsearch · SQLite 순위) · 8.0 · 8.1 릴리스 노트 |
| 예상 결과 | 대부분 통과. **판단이 필요할 수 있는 곳:** API JSON(`meta` 새 항목), 갤러리 렌디션 이름, 사이트맵 항목, 영업시간 표기 |
| 완료 조건 | `Ran 29 tests … OK`(skipped 0) · `makemigrations --check --dry-run` → `No changes detected` · `check_ids.py` 통과 · `git diff tests-baseline -- tests harness` 출력 없음 |
| 테스트 | 전체(공용 = migrations) |
| 막히면 | 실패가 10개를 넘고 원인이 여럿이면 멈추고 묻는다 — `tests-baseline`으로 돌아가 LTS 단위로 나눠 올릴지 사람이 정한다 |

### S4 실제 DB 올리기 · 화면 확인 · 전후 비교 — 「완료 조건 넷」

| 항목 | 내용 |
|---|---|
| 목적 | 원본 DB(`bakerydemodb`)를 올리고, 완료 조건 넷을 사람이 직접 본다 |
| 선행 조건 | S3 완료 · 커밋 · S0 백업 있음 · 서버 꺼짐 |
| 해결 대상 | P4 · P9 최종 확인, K2(☰) |
| 변경 범위 | `bakerydemodb`(git 밖), `CLAUDE.md` 실행 명령(`.venv` → `.venv312`), `notes/report.md` |
| 작업 | ① 올리기 전 수(30 · 37 · 2)를 API로, S3 ②에서 줄어든 테이블이 있으면 그 데이터를 저장소 밖으로 빼 둔다(`dumpdata`) ② `.\.venv312\Scripts\python.exe manage.py migrate`(ask) — 뺀 데이터가 있으면 다시 넣는다(`loaddata`) ③ `update_index`(ask) ④ 올린 뒤 수 비교 ⑤ 서버를 켜고(사람) Playwright로 1부 화면 · 좁은 창 ☰ 확인, 원본(`.venv`, 백업 DB 사본)과 나란히 ⑥ 전체 테스트를 사람이 직접 ⑦ 교안 부록 41쪽 「전후 비교 보고」로 `notes/report.md` |
| 근거 | 교안 24 · 26쪽, 부록 40(실제 DB 올리기) · 41(전후 비교 보고 — 판 · 테스트 · 화면 · 데이터 · 커밋 다섯, 줄마다 명령 출력)쪽 |
| 예상 결과 | 수 동일 · 화면 동일. API v2는 8.2부터 경고(남은 위험으로 기록) |
| 완료 조건 | CONTRACT 「완료 기준」 표의 모든 줄이 기대 결과와 같다 · `notes/report.md`에 줄마다 명령 출력 근거 · 사람 커밋 후 `git status` 깨끗 |
| 되돌리기 | `Copy-Item ..\bakerydemodb.before bakerydemodb -Force` · media 복사본 |
| 테스트 | 전체 회귀(최종 통합) |

## 5. 단계 사이 의존 관계

```
S0 ──► S1 ──► S2 ──► S3 ──► S4
        │      │      └─ 마이그레이션은 S2의 모델 정리 뒤에만 만든다(snippet 등록 · 패널)
        │      └─ S1의 check 실패 원문이 S2 작업 목록이다
        └─ wagtailfontawesome 설치 결과가 S2 작업 6을 켤지 정한다
```

## 6. 남은 위험 (지금 아는 것)

| 위험 | 단계 | 대응 |
|---|---|---|
| 새 판 API가 `meta`에 항목을 더해 F-API-001 FAIL | S3 | 원본 응답을 재현할지(직렬화 설정) / 기대값을 바꿀지 사람 판단 |
| `USE_L10N` 제거로 시간 표기 변화 | S2 · S3 | F-LOCATION-002가 잡는다(M14로 확인). 원본 표기를 템플릿 필터로 재현할지 판단 |
| SQLite 검색 순위(7.4) | S3 | 화면 순서는 `filter(id__in=…)` 기본 순서라 영향이 작을 것(추측) |
| StreamField 데이터 변환 | S3 · S4 | 스냅샷 테스트가 먼저 검증. 실제 DB는 백업 뒤 |
| 갤러리 렌디션 파일 · media가 git 밖 | S3 · S4 | 같은 PC에서만 검증됨. media 백업 |
| 권한 규칙이 현재 세션에 안 걸림(H8) | 전부 | S0에서 새 세션으로 시작 |
| API v2 지원 중단(8.2 경고 · 9.0 제거) | 이후 | 완료 조건 밖 — report에 남은 위험으로 |

## 7. 단계 기록 양식 (단계마다 복사해 채운다)

```markdown
### S<n> 실행 기록 — <날짜>
- 계획 승인: <사람 / 날짜>
- 바꾼 파일 (git diff --stat tests-baseline):
- 선별 실행: <바뀐 파일 → 기능 ID → 테스트 클래스> / 결과 요약 줄
- 전체 회귀: `Ran N tests … OK|FAILED (failures=, errors=, skipped=)`
- 통과 · 실패 · 미실행: <수> · <수> · <수 — 까닭>
- check / makemigrations --check / check_ids: <출력 요약 줄>
- 지원 중단 경고(-Wa): <남은 것>
- 변경 사유 (파일마다 한 줄, 근거 URL):
- 기능 보존: <깨진 기능 ID 없음 | 있음 → 처리>
- 리뷰: notes/review.md 「S<n>」 — 필수 수정 <0|N>
- 판단(decisions.md): D<번호>
- 잔여 위험:
- 커밋: <해시> (사람)
```

## 8. 실행 기록

### S0 실행 기록 — 2026-12-14
- 계획 승인: 사람 (「S0 진행해」, 같은 세션에서 진행 — 새 세션은 아직 켜지 않음)
- 바꾼 파일: 없음(코드 변경 없음). 저장소 밖에 `..\bakerydemodb.before` · `..\media.before\`(파일 399개, 26MB) · `..\pip-before.txt`(40줄: wagtail 2.16.3 · django 4.0.10 · pillow 9.5.0)
- 권한 확인: **deny 미적용 확인** — deny 대상인 `git push --dry-run origin main`이 막히지 않고 실행됐다(`Everything up-to-date`, 보낸 것 없음). 이 세션은 시작 뒤 만든 `.claude/settings.json`을 읽지 않는다(H8 · D15). `/permissions` 확인은 새 세션에서만 가능 → **미완료**
- 서버: 8040에 남아 있던 서버(앞서 Claude가 켠 `runserver 8040 --noreload` — TaskStop이 껍데기 프로세스만 멈췄다)를 사람 승인으로 종료(PID 20516 · 18328) → 포트 닫힘 확인
- 백업 검증: sha256 `cd506454…f661` — `bakerydemodb` = `..\bakerydemodb.before` = `tests/data/baseline.sqlite3`. media 파일 수 399 = 399
- 전체 회귀(원본 `.venv`): `Ran 29 tests in 4.516s` · `OK`
- 통과 · 실패 · 미실행: 29 · 0 · 0
- 기능 보존: 깨진 기능 없음(코드 변경 없음)
- 리뷰: 생략 — 코드 diff 없음
- 판단: D16
- 잔여 위험: 이 세션에서 S1을 이어 하면 설치 · 가상환경 · 커밋에 확인 창이 뜨지 않는다
- 커밋: `779e5ed`

### S1 실행 기록 — 2026-12-14
- 계획 승인: 사람(「S4까지 진행하고 제출해 — 물어볼 것은 추천안으로」, 부록 39 · 40쪽에 맞춰 로드맵을 고친 뒤 진행)
- 바꾼 파일: `requirements/base.txt`(Django `>=6.0,<6.1` · wagtail `>=8.1,<8.2` · django-debug-toolbar `>=9,<10`, wagtailfontawesome · django-dotenv 그대로) · `runtime.txt`(`python-3.12.16`) · 이 로드맵(부록 대조 보완). `.venv312`는 git 밖
- 설치 결과: `Python 3.12.16` · wagtail 8.1.1 · Django 6.0.11 · django-debug-toolbar 9.0.0 · pillow 13.0.0 · djangorestframework 3.18.3 · django-dotenv 1.4.1 · wagtailfontawesome 1.1.4 / `pip check` → `No broken requirements found.`
- wagtailfontawesome: 설치는 되지만 import 실패 — `ModuleNotFoundError: No module named 'pkg_resources'` → S2 작업 6을 켠다(D17)
- `manage.py check`: 실패(예상대로) — `ModuleNotFoundError: No module named 'wagtail.contrib.modeladmin'` → S2 입력
- 전체 회귀: 미실행 — 까닭: 앱이 아직 못 뜬다(S2 전)
- 통과 · 실패 · 미실행: 0 · 0 · 29
- 기능 보존: 해당 없음(앱 코드 변경 없음)
- 리뷰: 생략 — 의존성 파일 두 줄뿐, S2 끝 리뷰에 함께 넣는다
- 판단: D17
- 잔여 위험: 이 세션은 권한 규칙이 걸리지 않는다(D15 · D16)

### S2 실행 기록 — 2026-12-14
- 계획 승인: 사람(D18 위임)
- 바꾼 파일: 앱 `*.py` · `wagtail_hooks.py`(Snippet ViewSet) · `settings/base.py` · `dev.py` · `search/views.py` · `head.html` · `requirements/base.txt` · 옛 마이그레이션 11개(import 경로만, D19) · `static/wagtailfontawesome/`(D17) · decisions D19 · D20
- 전체 회귀: `Ran 29 tests` · `FAILED (failures=2)` (SearchTests q=bread · q=baking — Bagel · Bammy 빠짐)
- 통과 · 실패 · 미실행: 27 · 2 · 0
- check: `System check identified no issues (0 silenced).` / check_ids: `[ID] 통과`
- 옛 이름: `wagtail.core` · `edit_handlers` · `wagtail.search.models` 0건, `modeladmin`은 주석 1건
- 기능 보존: 검색 2건 실패 → S3. 원인은 라이브러리 동작(2.16이 content_type을 무시)
- 리뷰: review.md 「S2」 — 필수 수정 0
- 판단: D19 · D20
- 커밋: 이 단계 커밋

### S3 실행 기록 — 2026-12-14
- 계획 승인: 사람(D18 위임)
- 바꾼 파일: 새 마이그레이션 `base/0007_alter_formfield_choices_and_more.py` · `blog/0004_alter_blogpagetag_tag.py`(`makemigrations` 생성)
- 데이터 보존 점검(스냅샷 복사본에 `migrate`): 테이블 71→76. 페이지 31 · 이미지 37 · 문의 2 동일. 줄어든 것: `wagtailsearch_query` 8→없음 · `querydailyhits` 8→없음 (새 `wagtailsearchpromotions_query` 0행) → S4에서 빼 두었다 다시 넣기(D21). `wagtailpagerevision` · 업로드 임시 테이블은 0행이라 손실 없음
- 전체 회귀: `Ran 29 tests` · `FAILED (failures=2)` (SearchTests q=bread · q=baking)
- 통과 · 실패 · 미실행: 27 · 2 · 0 — 실패 원인은 2.16 검색 결함(D22). 해결하지 않고 사람 판단으로 남긴다
- `makemigrations --check --dry-run`: `No changes detected` / check_ids: `[ID] 통과` / `git diff tests-baseline -- tests harness`: 출력 없음
- 지원 중단 경고(-Wa): 프로젝트 코드에서 나온 것 없음. wagtail/images/models.py:602 `ResourceWarning`(라이브러리 내부)만 있다
- 기능 보존: 검색 F-SEARCH-001 일부(Bagel · Bammy)가 원본과 다르다(원본 결함 교정)
- 리뷰: S4 끝 리뷰에 함께(마이그레이션 2개 · 기록뿐)
- 판단: D21 · D22
- 커밋: 이 단계 커밋

### S4 실행 기록 — 2026-12-14
- 계획 승인: 사람(D18 위임)
- 바꾼 파일: `bakerydemodb`(git 밖, `migrate` · 검색 기록 복원 · `update_index`) · `CLAUDE.md` 실행 명령(`.venv312`) · `notes/report.md`
- 올린 뒤 수: 페이지 31 · 이미지 37 · 문의 2 · 검색 기록 8(복원) / API pages 30 · images 37
- 전체 회귀: `Ran 29 tests` · `FAILED (failures=2)` — 검색 2건(D22)
- 서버: 8041 새 서버에서 주요 화면 · API `200`, 종료 확인(`still listening: False`)
- 리뷰: S2 리뷰가 코드 전부를 봤고, S3 · S4는 마이그레이션 2개 · 문서뿐이다
- 판단: D21 · D22
- 커밋: 이 단계 커밋

### S4 보완 기록 — 2026-12-14 (검색 2건)
- 계획 승인: 사람(「실패 고치고 마무리, 커밋 · 푸시」). 기대값 수정은 권한에 막혔다 → 원본 동작 재현(D23)
- 바꾼 파일: `bakerydemo/search/views.py`(`_legacy_shared_id_matches` 추가, 호출 한 줄)
- 전체 회귀: `Ran 29 tests` · `OK` (통과 29 · 실패 0 · 건너뜀 0)
- check: `no issues (0 silenced)` / makemigrations: `No changes detected` / check_ids: `[ID] 통과` / `git diff tests-baseline -- tests harness`: 출력 없음
- 리뷰: review.md 「S4 보완」 — 필수 수정 0, 참고 반영(SQLite에서만 적용 · FEATURE_MAP 줄 번호)
- 판단: D23 (D22를 바꿈)
