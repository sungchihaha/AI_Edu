# 문제 기록 (초안) — 무엇을 올리고, 무엇을 올리지 않나

`notes/gap.md`의 차이 분석을 문제로 묶은 **초안**이다. 무엇을 풀지는 내가 읽고 정한다(고른 문제는 아래 표의 「채택」 칸에 표시한다).
기준: 올리기를 막는 줄, 그리고 `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄만 문제로 올렸다. 뺀 줄은 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
「추측」은 공식 문서로 확인하기 전까지 사실로 쓰지 않는다(근거 줄의 확인 칸은 `gap.md`와 같다).

| 채택 | 문제 | 한 줄 | 막나 / 깨나 | 근거 |
|---|---|---|---|---|
| ☑ | P1 | 판 번호가 서로 묶여 있다 | 막는다 | G1 G2 G3 G5 |
| ☑ | P2 | `wagtail.core` import가 옛 이름이다 | 막는다 (추측) | G7 |
| ☑ | P3 | 편집 패널 이름이 옛 것이다 | 막는다 (추측) | G8 |
| ☑ | P4 | StreamField 저장 방식이 바뀐다 | 데이터를 깰 수 있다 (추측) | G9 G21 G22 |
| ☑ | P5 | 모델 관리 앱(`modeladmin`)이 옮겨졌다 | 서버가 못 뜰 수 있다 (추측) | G10 |
| ☑ | P6 | 검색 화면의 부품이 현행에도 있는지 모른다 | 「검색」 기능을 깰 수 있다 (추측) | G12 |
| ☑ | P7 | Django 설정 · 마이그레이션이 판마다 바뀐다 | 막는다 (추측) | G13 G14 |
| ☑ | P8 | 화면 JS · 아이콘이 지원 끝난 것에 기댄다 | 「메뉴」 기능을 깰 수 있다 | G17 G18 G19 G20 |
| ☑ | P9 | 새 판이 원본의 동작을 바꿀 수 있다 | 「블로그 순서」 · 「쪽 나누기」 · 「영업 상태」를 깰 수 있다 | G15 |
| ☑ | P10 | 테스트가 하나도 없다 | 깨져도 모른다 | G16 |

## P1 판 번호가 서로 묶여 있다 (P1~P3과 얽혀 있어 한 번에 푼다)

- **무엇이 막나:** Wagtail 2.16이 Django 4.0 · Pillow 10 미만을 묶고, Pillow 9.5에는 Python 3.12용 설치 파일이 없다. 하나만 올리면 다른 것이 깨진다(교안 7쪽). Python은 3.11부터가 Wagtail 8.1의 지원 범위다.
- **근거:** `requirements/base.txt:1-3,5`(`Django>=4.0,<4.1` · `wagtail>=2.16,<2.17` · `django-debug-toolbar>=3.2,<4`), `runtime.txt:1`, `setup/lock-2022.txt`(`pillow==9.5.0` · `django==4.0.10`)
- **완료 상태:** `.venv312`에서 `pip show wagtail django`가 Wagtail 8.1 · Django 6이고 `--version`이 3.12.x다. `pip check`에 충돌이 없다.
- **확인 방법:** `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `.\.venv312\Scripts\python.exe --version` · `.\.venv312\Scripts\python.exe -m pip check`
- **얽힘:** 한 번에 올리면 P2 · P3 · P4 · P5 · P7이 함께 터진다. 나눠 올리려면 Wagtail 지원 표로 순서를 정한다(막힐 때, 교안 25쪽).

## P2 `wagtail.core` import가 옛 이름이다 (추측)

- **무엇이 막나:** 앱 코드가 옛 모듈 이름 `wagtail.core.*`를 쓴다. 새 판에서 이 이름이 없다고 안다. 앱 등록(`INSTALLED_APPS`)도 같다.
- **근거:** `base/blocks.py:3`, `base/models.py:16-17`, `base/templatetags/navigation_tags.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `urls.py:10`, `base/management/commands/load_initial_data.py:8`, `settings/base.py:60`
- **완료 상태:** 저장소에서 `wagtail.core`가 하나도 남지 않고 서버가 뜬다.
- **확인 방법:** 저장소 검색으로 `wagtail.core` 0건 · `manage.py check` 통과 · 홈이 `Welcome to the Wagtail Bakery!`로 열린다.

## P3 편집 패널 이름이 옛 것이다 (추측)

- **무엇이 막나:** `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel`과 `wagtail.admin.edit_handlers` import가 새 판에서 없어진 것으로 안다. 페이지 모델이 있는 앱 넷이 모두 걸린다.
- **근거:** `base/models.py:8-15,19,60,129-130,253,261,265,320-321,356-357`, `blog/models.py:13,16,18,38,82-83,156`, `breads/models.py:7-8,14,127-128`, `locations/models.py:10,13`
- **완료 상태:** 모델 파일이 새 패널 이름만 쓰고 `manage.py check`가 통과한다. 관리 화면의 편집 모양은 범위 밖이라 보지 않는다.
- **확인 방법:** 저장소 검색으로 옛 패널 이름 0건 · `manage.py check` 통과.

## P4 StreamField 저장 방식이 바뀐다 — 데이터를 깰 수 있다 (추측)

- **무엇이 막나 / 깨나:** `StreamField(...)`에 JSON 저장 옵션이 없다. 새 판은 JSON 저장을 쓰는 것으로 안다. 본문 컬럼을 바꾸는 마이그레이션이 실제 DB(`bakerydemodb`)의 본문 데이터를 바꿀 수 있다 — 「데이터」 기능과 직결.
- **근거:** `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py`(StreamField 필드). 데이터는 `notes/keep.md`(페이지 30 · 이미지 37 · API 응답의 `detail_url`).
- **완료 상태:** 올린 뒤에도 페이지 30 · 이미지 37, `/api/v2/pages/` 응답의 항목 이름과 값(`detail_url` 포함)이 올리기 전과 같다. 본문이 화면에서 같게 보인다.
- **확인 방법:** 올리기 전에 `Copy-Item bakerydemodb ..\bakerydemodb.before`로 복사 → 올린 뒤 `/api/v2/pages/` · `/api/v2/images/`의 `total_count`와 응답을 기대값(`tests/expected/`)과 견준다. 본문은 블로그 · 빵 상세 화면의 글을 원본과 견준다.

## P5 모델 관리 앱(`modeladmin`)이 옮겨졌다 (추측)

- **무엇이 막나:** `wagtail.contrib.modeladmin`이 별도 패키지로 옮겨졌다고 안다. 관리 화면은 범위 밖이지만, 앱 등록이 안 되면 서버가 못 뜬다.
- **근거:** `base/wagtail_hooks.py:1-72`, `settings/base.py:57`
- **완료 상태:** 서버가 뜬다. 관리 화면 동작은 확인하지 않는다.
- **확인 방법:** `manage.py check` 통과 · 서버가 뜨고 유저 화면이 열린다.
- **결정(2026-12-14):** 코어의 Snippet ViewSet(`wagtail.snippets`)으로 옮긴다 — 새 패키지 없이 `base/wagtail_hooks.py` 한 파일만 바꾼다. 까닭은 `notes/decisions.md`.

## P6 검색 화면의 부품이 현행에도 있는지 모른다 (추측)

- **무엇이 깨나:** 「검색」 기능이 `Page.objects.live().search` · `wagtail.search.models.Query`에 기댄다. `search_promotions` 앱도 등록돼 있다.
- **근거:** `search/views.py:5-6,20-30`, `settings/base.py:44,181`(`wagtail.search.backends.database`)
- **완료 상태:** `/search/?q=bread`가 원본과 같은 글 · 빵 · 매장을 같은 순서로 보여 준다.
- **확인 방법:** 4부 기능 중심 테스트(검색 기능)로 원본의 결과 제목 · 순서를 고정하고 올린 뒤에 통과한다.

## P7 Django 설정 · 마이그레이션이 판마다 바뀐다 (추측)

- **무엇이 막나:** `USE_L10N`이 Django 5.0부터 없어졌다고 안다. 올린 뒤 새 마이그레이션이 생기는지 모른다(`DEFAULT_AUTO_FIELD`).
- **근거:** `settings/base.py:91,152`
- **완료 상태:** `manage.py check`에 경고가 없고 `makemigrations --check --dry-run`이 빠진 마이그레이션이 없다고 한다(또는 있다면 내가 아는 것만 있다).
- **확인 방법:** `.\.venv312\Scripts\python.exe manage.py check` · `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run`

## P8 화면 JS · 아이콘이 지원 끝난 것에 기댄다

- **무엇이 깨나:** 모바일 메뉴(☰) 접기가 jQuery 1.12.4와 bootstrap.js 3.3.7에 기댄다. 올리면서 JS를 바꾸면 「메뉴」 기능을 사람이 브라우저에서 다시 봐야 한다. 아이콘은 글꼴 패키지(`wagtailfontawesome`)에 기댄다.
- **근거:** `templates/base.html:42-43`, `templates/includes/head.html:30-31,46-47`, `settings/base.py:65`, `requirements/base.txt:4`
- **완료 상태:** 좁은 창에서 ☰를 누르면 메뉴가 열리고 아이콘이 원본처럼 보인다. 지원 끝난 JS가 남아 있지 않다(또는 남기기로 내가 정한 것을 `notes/decisions.md`에 적는다).
- **확인 방법:** 서버를 켜고 브라우저에서 창을 좁혀 ☰를 눌러 본다(사람이 직접). 서버 로그에 정적 파일 404가 없다.
- **결정(2026-12-14):** JS는 두고 판만 올린다. ☰ 메뉴가 그대로면 jQuery · bootstrap.js는 남긴다. `wagtailfontawesome`만 판 호환을 확인한다. 까닭은 `notes/decisions.md`.

## P9 새 판이 원본의 동작을 바꿀 수 있다

- **무엇이 깨나:** 블로그 글 순서 · 빵 목록 `-first_published_at` 순과 12개씩 쪽 나누기 · 매장 영업 상태(`is_open`, 시각 의존)는 새 판에서 달라질 수 있다.
- **근거:** `blog/models.py:170-179`, `breads/models.py:184-197`, `locations/models.py:185`
- **완료 상태:** 올리기 전에 만든 기능 중심 테스트가 올린 뒤에도 모두 통과한다.
- **확인 방법:** `.\.venv312\Scripts\python.exe manage.py test` · 테스트 수가 고정 때보다 줄지 않았다.

## P10 테스트가 하나도 없다 (먼저 푼다)

- **무엇이 막나:** 올리다 깨져도 무엇이 깨졌는지 알려 줄 것이 없다. 나머지 모든 문제의 확인 수단이 이것이다.
- **근거:** `bakerydemo/*/tests*` 없음(`ls`로 확인, `gap.md` G16)
- **완료 상태:** `notes/keep.md`의 줄마다 기능 중심 테스트가 있고 원본(`legacy-start` · `.venv`)에서 모두 통과하며, 일부러 넣은 버그마다 FAIL이 뜬다. 테스트를 커밋하고 태그를 단 것이 기준점이다.
- **확인 방법:** `.\.venv\Scripts\python.exe manage.py test` · `git tag`에 기준점 태그가 보인다.

## 서로 얽힌 문제

- P1 · P2 · P3 · P4 · P5 · P7은 판을 올리는 순간 함께 터진다. 한 번에 푼다.
- P10은 다른 모든 문제보다 먼저다(기준점).
- P8 · P9는 올린 뒤에 화면과 테스트로 확인한다.

## 올리지 않은 줄

| 줄 | 이유 |
|---|---|
| G4 (`wagtailfontawesome` 패키지) | P8에 합쳤다 — 아이콘과 함께 움직인다 |
| G6 (운영 전용 의존성 — elasticsearch · psycopg2 · boto3 · whitenoise …) | 내가 「이번에 올리지 않는다」고 정했다. 운영 배포는 챌린지 범위 밖이다 |
| G11 (`elasticsearch5` 검색 백엔드) | `settings/production.py`에만 있고 개발 설정(`settings/base.py:181`)은 데이터베이스 백엔드를 쓴다. G6과 같은 이유 |
| G17 (템플릿 태그 라이브러리) | P8에 합쳤다 |
| G23 (문의 제출 1건) | 문제가 아니라 상태다. 「그대로 둔다」로 정했고 `keep.md`에 적었다 |

## 내가 정할 것

1. ~~채택~~ — 전부 채택했다(2026-12-14).
2. ~~P5 · P8~~ — `notes/decisions.md` D2 · D3.
3. `gap.md`의 「추측」 줄(P2 · P3 · P4 · P5 · P6 · P7)은 `notes/REFERENCES.md`를 쓰며 공식 문서로 확인한다.
