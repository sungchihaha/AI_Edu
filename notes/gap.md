# 차이 분석 — 2022 원본(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10) → Wagtail 8.1 · Django 6 · Python 3.12

이번에는 아무것도 고치지도 설치하지도 않았다. 근거는 이 저장소의 코드(파일:줄) · `requirements/` · `setup/lock-2022.txt`와, 교안 6 · 7쪽이 적은 판 관계다.
Wagtail 8.1 · Django 6의 제거 · 변경 목록은 공식 릴리스 노트를 읽지 않았다 — 그래서 「추측」이라고 적은 줄은 올리기 전에 Wagtail 「Upgrading Wagtail」 · 판별 릴리스 노트의 「Upgrade considerations」로 확인한다.

## 패키지

| # | 막는 것 / 위험 | 근거 | 내용 | 확인 |
|---|---|---|---|---|
| G1 | Wagtail이 Django · Pillow 범위를 묶는다 | `requirements/base.txt:1-3` (`Django>=4.0,<4.1` · `wagtail>=2.16,<2.17`), `setup/lock-2022.txt` (`pillow==9.5.0`) | 목표를 올리려면 `base.txt`의 범위를 새로 적어야 한다. 교안 7쪽: Wagtail 2.16이 Pillow를 10 아래로 묶고 Pillow 9.5에는 Python 3.12용 설치 파일이 없다 | 교안 근거 |
| G2 | Python 3.10 → 3.12 | `runtime.txt:1` (`python-3.10.2`), `setup/lock-2022.txt:1` (Python 3.10.22) | Wagtail 8.1이 지원하는 Python은 3.11부터이고, 3.12를 지원하는 Wagtail은 5.2부터다(교안 6쪽) | 교안 근거 |
| G3 | Django 4.0은 Wagtail 5.0부터 지원하지 않는다 | `requirements/base.txt:1`, lock `django==4.0.10` | 한 번에 Django 6까지 올려야 한다. 중간 판(Django 4.2 LTS 등)을 거치려면 Wagtail 지원 표로 순서를 정한다 | 교안 근거 |
| G4 | `wagtailfontawesome>=1.1.3,<1.2` | `requirements/base.txt:4`, `bakerydemo/settings/base.py`(앱 등록), 서버 로그의 `wagtailfontawesome/wagtail_hooks.py:2 from pkg_resources import parse_version` 경고 | 이 패키지가 현행 Wagtail · setuptools와 맞는지 모른다. `setup/lock-2022.txt:3`이 `setuptools==81.0.0`이 있어야 원본 서버가 뜬다고 적고 있다 — 원본이 `pkg_resources`에 기댄다는 뜻 | 추측 (해당 패키지의 현행 판은 확인하지 않음) |
| G5 | `django-debug-toolbar>=3.2,<4` | `requirements/base.txt:5`, `bakerydemo/urls.py:5,24`(`import debug_toolbar` · `include(debug_toolbar.urls)`가 DEBUG와 무관하게 항상 있다), `bakerydemo/settings/base.py:66,78` | Django 6을 지원하는 판이 아닐 가능성이 높다. 범위를 바꾸면 설정 · urls도 맞춘다 | 추측 |
| G6 | 운영 전용 의존성 | `requirements/production.txt` (`elasticsearch==5.5.3` · `psycopg2>=2.7,<3.0` · `whitenoise>=5.0,<5.1` · `boto3==1.9.189` · `django-storages>=1.8,<1.9` 등) | 챌린지 범위는 개발 서버(`settings/base.py` · `dev.py`)다. 운영 파일은 올리지 않는다고 정하거나, 따로 올릴지 정해야 한다 | 판단 필요 |

## 코드

| # | 막는 것 / 위험 | 근거 | 내용 | 확인 |
|---|---|---|---|---|
| G7 | `wagtail.core` import | `base/blocks.py:3`, `base/models.py:16-17`, `base/templatetags/navigation_tags.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `urls.py:10`(`from wagtail.core import urls`), `base/management/commands/load_initial_data.py:8`, `settings/base.py:60`(`'wagtail.core'` 앱 등록) | Wagtail 3.0에서 `wagtail.core`가 `wagtail`로 옮겨졌고 5.0에서 옛 이름이 빠진 것으로 안다. 모든 import와 `INSTALLED_APPS`를 고쳐야 한다 | 추측 |
| G8 | `wagtail.admin.edit_handlers` · 패널 이름 | `base/models.py:8-15,19,60,129-130,253,261,265,320-321,356-357`, `blog/models.py:13,16,18,38,82-83,156`, `breads/models.py:7-8,14,127-128`, `locations/models.py:10,13` (`ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel`) | Wagtail 5.0에서 `edit_handlers`가 `wagtail.admin.panels`로 바뀌고 위 세 패널은 `FieldPanel`로 합쳐졌다고 안다. 페이지 모델 4개 앱이 모두 걸린다 | 추측 |
| G9 | StreamField 저장 방식 | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py` (`StreamField(...)`에 `use_json_field` 없음) | Wagtail 3~5에서 `use_json_field`를 요구하고 6.0에서 기본이 JSON이 된 것으로 안다. DB 컬럼 형식을 바꾸는 마이그레이션이 필요하고, 실제 DB(`bakerydemodb`)의 본문 데이터가 바뀔 수 있다 — 유지할 기능 「데이터」와 직결 | 추측 |
| G10 | `wagtail.contrib.modeladmin` | `base/wagtail_hooks.py:1-72`, `settings/base.py:57` | Wagtail 6에서 별도 패키지(`wagtail-modeladmin`)로 분리된 것으로 안다. 관리 화면은 챌린지 범위 밖이지만, 앱 등록이 안 되면 서버가 못 뜬다 | 추측 |
| G11 | `elasticsearch5` 검색 백엔드 | `settings/production.py:54` | 현행 Wagtail에서 없어졌을 가능성이 높다. 개발 설정은 `settings/base.py:181`(`wagtail.search.backends.database`)이라 개발 서버에는 걸리지 않는다 | 추측 |
| G12 | 검색 화면 | `search/views.py:5-6,20-30` (`Page.objects.live().search` · `wagtail.search.models.Query` · `Query.get(...).add_hit()`) | `Query` 쪽과 `search_promotions`(`settings/base.py:44`)가 현행에도 있는지 모른다. 유지할 기능 「검색」과 직결 | 추측 |
| G13 | Django 설정 `USE_L10N` | `settings/base.py:152` | Django 5.0에서 이 설정이 없어졌다고 안다 | 추측 |
| G14 | `DEFAULT_AUTO_FIELD` · 마이그레이션 | `settings/base.py:91` (`AutoField`) | 올릴 때 마이그레이션이 새로 생기는지 `makemigrations --check --dry-run`으로 봐야 한다 | 확인 전 |
| G15 | 새 판이 원본의 동작을 바꿀 위험 | `blog/models.py:170-179`(블로그 목록 순서), `breads/models.py:184-197`(`-first_published_at` · 12개씩 쪽), `locations/models.py:185`(`is_open`) | 정렬 · 쪽 나누기 · 시각 처리는 새 판에서 달라질 수 있어 기능 중심 테스트로 고정해야 한다 | 확인 전 |
| G16 | 테스트 0개 | `bakerydemo/*/tests*` 없음 (`ls`로 확인) | 올리다 깨져도 알 수 없다. 4부에서 만든다 | 확인함 |

## 템플릿

| # | 막는 것 / 위험 | 근거 | 내용 | 확인 |
|---|---|---|---|---|
| G17 | 템플릿 태그 라이브러리 | `templates/base.html:1` (`navigation_tags static wagtailuserbar`), `templates/includes/head.html:30-31` (`fontawesome` · `fontawesome_css`), `templates/base/form_page.html:27` · `home_page.html:16` (`pageurl`) | `wagtailuserbar` · `pageurl`은 현행에도 있을 가능성이 높다. `fontawesome`은 G4의 패키지가 주는 태그라 G4와 함께 움직인다 | 추측 |

## 프런트

| # | 막는 것 / 위험 | 근거 | 내용 | 확인 |
|---|---|---|---|---|
| G18 | jQuery 1.12.4 · bootstrap.js 3.3.7 | `templates/base.html:42-43` | 지원이 끝난 JS. 모바일 메뉴(☰)가 이 둘에 기댄다 — 올리면서 바꾸면 「메뉴」 기능을 사람이 브라우저에서 다시 봐야 한다 | 교안 근거 + 코드 |
| G19 | IE8용 html5shiv · respond | `templates/includes/head.html:46-47` | 현행 브라우저에 필요 없다. 지워도 화면은 같을 가능성이 높다 | 추측 |
| G20 | FontAwesome 글꼴 아이콘 | `templates/includes/head.html:30-31` | G4와 함께 움직인다. 아이콘이 깨지면 화면이 달라진다 | 추측 |

## 데이터

| # | 막는 것 / 위험 | 근거 | 내용 | 확인 |
|---|---|---|---|---|
| G21 | 실제 DB 올리기 | `bakerydemodb`(SQLite, git이 추적하지 않음), G9 | 올리기 전에 `Copy-Item bakerydemodb ..\bakerydemodb.before`로 복사한다. 올리기 전후 페이지 30 · 이미지 37개가 같아야 한다 | 수 확인함 (`notes/keep.md`) |
| G22 | API 응답의 `detail_url` | `notes/keep.md` (응답에 `http://127.0.0.1:8000/…`) | 값이 사이트 호스트 설정에서 나온다. DB의 `Site` 설정이 올릴 때 그대로여야 한다 | 확인함 (응답 확인) |
| G23 | 문의 제출 1건 | `notes/keep.md` 「참고」 | 키트 확인 중 DB에 생긴 값. 페이지 · 이미지 수에는 영향이 없다 | 확인함 |

## 읽는 법

- 「패키지」 G1~G3와 「코드」 G7~G9는 올리기를 직접 막는다. 목표 판으로 가려면 반드시 건드린다.
- 「코드」 G12 · G15와 「프런트」 G18은 유지할 기능(`notes/keep.md`의 검색 · 블로그 순서 · 메뉴)을 깨뜨릴 수 있는 줄이다.
- 「추측」 줄은 공식 문서로 확인되기 전까지 사실로 쓰지 않는다.
