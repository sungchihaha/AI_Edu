# 기능 ↔ 코드 ↔ 테스트 매핑

한 줄 = 기능 ID | 기능 | 코드(파일:함수 — 직 · 간접 의존) | 테스트 ID | 근거. `harness/check_ids.py`가 이 표를 읽는다(형식 · 누락 · 끊어진 참조).
규칙은 `CLAUDE.md` 「매핑 유지」다. 기능 · 코드 · 테스트가 바뀌면 이 표를 같이 고친다.

## 선별 실행 — 바뀐 파일 → 돌릴 테스트

1. `git diff --name-only <기준점>`으로 바뀐 파일을 본다.
2. 아래 「공용」 표에 있는 파일이 하나라도 있으면 **전체**를 돌린다.
3. 아니면 「기능」 표의 코드 칸에서 그 파일을 찾아, 그 줄의 테스트 클래스만 돌린다: `manage.py test tests.<모듈>.<클래스> --testrunner tests.runner.SnapshotRunner`.
4. 표에 없는 파일이면 전체를 돌린다(그리고 이 표에 더한다).

## 공용 — 바뀌면 전체 회귀

| 파일 | 까닭 |
|---|---|
| `requirements/*` · `requirements.txt` · 가상환경 | 모든 코드의 판이 바뀐다 |
| `bakerydemo/settings/*` · `bakerydemo/urls.py` · `bakerydemo/api.py` | 모든 요청이 지난다 |
| `bakerydemo/templates/base.html` · `templates/includes/*` · `base/templatetags/navigation_tags.py` | 모든 화면에 들어간다 |
| `bakerydemo/*/migrations/*` | 테스트 DB를 만든다(`tests/runner.py`) |
| `bakerydemo/base/models.py` · `base/blocks.py` | 홈 · 갤러리 · 문의 · 공용 블록 — 여러 앱이 쓴다 |
| `tests/runner.py` · `tests/support.py` · `tests/probes.py` · `tests/data/*` | 모든 테스트가 쓴다(기준점 뒤 고치지 않는다) |

## 기능

| 기능 ID | 기능 | 코드 | 테스트 ID (클래스) | 근거 |
|---|---|---|---|---|
| F-MENU-001 | 위 메뉴로 모든 화면에 간다 | `templates/includes/header.html` · `base/templatetags/navigation_tags.py:get_site_root,top_menu` | T-MENU-001-FUNC-001 · T-MENU-001-FUNC-002 (`test_menu_common.MenuTests`) | 공용 |
| F-MENU-002 | 좁은 창에서 ☰로 메뉴가 열린다 | `templates/base.html:42-43` · `templates/includes/header.html` · `static/js/*` | T-MENU-002-FUNC-001 (`test_menu_common.MenuTests`) + 사람 | JS 동작은 사람 |
| F-COMMON-001 | 공용 화면이 열린다 | `base/models.py:HomePage,StandardPage,FormPage` · `templates/base/home_page.html` · `urls.py` | T-COMMON-001-FUNC-001 · T-COMMON-001-FUNC-002 (`test_menu_common.CommonTests`) | 공용 |
| F-COMMON-002 | 갤러리에 그림 목록이 보인다 | `base/models.py:GalleryPage` · `base/templatetags/gallery_tags.py` · `templates/base/gallery_page.html` | T-COMMON-002-FUNC-001 (`test_menu_common.CommonTests`) | |
| F-COMMON-003 | 사이트맵이 공개 주소를 나열한다 | `urls.py:sitemap` (wagtail.contrib.sitemaps) | T-COMMON-003-FUNC-001 (`test_menu_common.CommonTests`) | |
| F-BLOG-001 | 블로그 글 목록 순서가 그대로다 | `blog/models.py:BlogIndexPage.get_context` · `templates/blog/blog_index_page.html` · `blog/models.py:BlogPage` | T-BLOG-001-FUNC-001 · T-BLOG-001-FUNC-002 (`test_blog.BlogTests`) | `blog/models.py:170-174` |
| F-BLOG-002 | 태그를 누르면 그 태그의 글만 남는다 | `blog/models.py:BlogIndexPage.tag_archive,get_posts,get_child_tags` · `templates/blog/blog_index_page.html` | T-BLOG-002-FUNC-001 · T-BLOG-002-FUNC-002 (`test_blog.BlogTests`) | `blog/models.py:180-196` |
| F-BLOG-003 | 없는 태그를 열면 블로그로 돌아가 안내가 뜬다 | `blog/models.py:BlogIndexPage.tag_archive` · `templates/includes/messages.html` | T-BLOG-003-FUNC-001 (`test_blog.BlogTests`) | `blog/models.py:185-191` |
| F-BREAD-001 | 빵마다 원산지와 종류가 보인다 | `breads/models.py:BreadPage,Country,BreadType` · `templates/breads/bread_page.html` | T-BREAD-001-FUNC-001 (`test_bread_location.BreadTests`) | |
| F-BREAD-002 | 빵 목록 순서가 그대로다 | `breads/models.py:BreadsIndexPage.get_breads` · `templates/breads/breads_index_page.html` | T-BREAD-002-FUNC-001 (`test_bread_location.BreadTests`) | `breads/models.py:184-187` |
| F-BREAD-003 | 빵 목록은 12개씩 쪽으로 나뉜다 | `breads/models.py:BreadsIndexPage.paginate,get_context` | T-BREAD-003-FUNC-001 (`test_bread_location.BreadTests`) | `breads/models.py:194-205` |
| F-LOCATION-001 | 매장 목록 순서가 그대로다 | `locations/models.py:LocationsIndexPage.get_context` · `templates/locations/locations_index_page.html` | T-LOCATION-001-FUNC-001 (`test_bread_location.LocationTests`) | `locations/models.py:117-121` |
| F-LOCATION-002 | 매장 상세에 요일별 영업시간이 보인다 | `locations/models.py:LocationOperatingHours,LocationPage.operating_hours` · `locations/choices.py` · `templates/locations/location_page.html` | T-LOCATION-002-FUNC-001 (`test_bread_location.LocationTests`) | 시간 표기는 Django 설정(`USE_L10N`)에 기댄다 |
| F-LOCATION-003 | 매장 상세의 영업 상태 문구가 시각에 따라 바뀐다 | `locations/models.py:LocationPage.is_open,get_context` · `locations/choices.py` · `templates/locations/location_page.html:23-25` | T-LOCATION-003-FUNC-001 · T-LOCATION-003-REG-001 (`test_bread_location.LocationTests`) | REG: 화 · 목 |
| F-SEARCH-001 | 검색하면 맞는 글 · 빵 · 매장이 나온다 | `search/views.py:search` · `search/views.py:_legacy_shared_id_matches`(REG — 2.16 SQLite 검색의 id 공유 결과 재현, D23) · `templates/search/search_results.html` · 각 모델의 `search_fields` | T-SEARCH-001-FUNC-001 (`test_search_contact.SearchTests`) | `search/views.py:16-43` · `:55-71` |
| F-SEARCH-002 | 검색어가 없거나 맞는 것이 없으면 안내가 뜬다 | `search/views.py:search` · `templates/search/search_results.html` | T-SEARCH-002-FUNC-001 (`test_search_contact.SearchTests`) | |
| F-SEARCH-003 | 검색 결과는 10개씩 쪽으로 나뉜다 | `search/views.py:search`(Paginator) | T-SEARCH-003-FUNC-001 (`test_search_contact.SearchTests`) | `search/views.py:80-88` |
| F-CONTACT-001 | 문의 폼에 입력 칸과 목적 선택지가 보인다 | `base/models.py:FormPage,FormField` · `templates/base/form_page.html` | T-CONTACT-001-FUNC-001 (`test_search_contact.ContactTests`) | |
| F-CONTACT-002 | 문의를 보내면 감사 화면이 뜨고 문의 1건이 저장된다 | `base/models.py:FormPage` · `templates/base/form_page_landing.html` | T-CONTACT-002-INT-001 (`test_search_contact.ContactTests`) | |
| F-CONTACT-003 | 필수 칸을 비우면 저장되지 않고 폼이 다시 뜬다 | `base/models.py:FormPage` · `templates/base/form_page.html:28-34` | T-CONTACT-003-FUNC-001 · T-CONTACT-003-REG-001 (`test_search_contact.ContactTests`) | REG: 오류 문구는 제목 칸만 |
| F-API-001 | `/api/v2/pages/`의 항목 이름과 값이 그대로다 | `api.py` · 각 페이지 모델(필드 · StreamField) | T-API-001-FUNC-001 (`test_api_data.ApiTests`) | 공용 |
| F-API-002 | `/api/v2/images/` · `documents`의 응답이 그대로다 | `api.py` | T-API-002-FUNC-001 (`test_api_data.ApiTests`) | 공용 |
| F-DATA-001 | 페이지 30 · 이미지 37개가 그대로다 | `*/migrations/*` · `tests/data/baseline.sqlite3` | T-DATA-001-FUNC-001 (`test_api_data.DataTests`) | 공용 |

## 다대다 — 한 테스트가 여러 기능에 걸치는 곳

| 테스트 ID | 주 기능 | 함께 지키는 기능 | 까닭 |
|---|---|---|---|
| T-DATA-001-FUNC-001 | F-DATA-001 | F-CONTACT-002 | 문의 제출 수(2)를 함께 센다 |
| T-API-001-FUNC-001 | F-API-001 | F-DATA-001 | `total_count` 30 |
| T-COMMON-001-FUNC-001 | F-COMMON-001 | F-MENU-001 · F-COMMON-002 · F-COMMON-003 | 공용 주소에 메뉴 · 갤러리 · 사이트맵 주소가 든다 |
