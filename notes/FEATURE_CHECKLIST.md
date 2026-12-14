# 기능 체크리스트 — `notes/keep.md`를 기능 ID · 데이터 · 커버리지로 펼친 것

기준: 2022년 원본(`legacy-start` · `.venv`)이 원본 DB(`bakerydemodb`)로 실제로 낸 결과. 값은 2026-12-14 원본 서버(8040)에 GET으로 확인했다. 규칙은 `CLAUDE.md` 「ID 규칙」 · 「테스트 표준」을 따른다.
범위: 유저 화면과 외부 연동 API. 관리 화면(`/admin/`)은 범위 밖이다. 이 단계에서는 테스트 · 데이터를 만들지 않는다.

## 공통 데이터 구축 흐름 (모든 기능이 같이 쓴다)

| 단계 | 내용 | 재사용 |
|---|---|---|
| 1 초기 상태 | 원본 DB 스냅샷(`tests/data/` — `bakerydemodb`를 기준점 때 복사)을 임시 파일로 복사 | 테스트 러너 하나(`tests/runner.py`)가 한 번만 한다 |
| 2 사전 데이터 | 그 판의 `migrate`를 돌리고 검색 색인(`update_index`)을 다시 만든다 — 실제 DB 올리기와 같은 순서 | 같은 러너 |
| 3 입력 데이터 | 기능마다 요청 주소 · 폼 값 · 고정 시각 | 테스트 파일의 파라미터 표(`subTest`) |
| 4 기대 결과 | 원본 출력에서 뽑은 값 — 짧은 값은 이 표에, 긴 값(API JSON 등)은 `tests/expected/*.json` | 공통 검증 도우미(글자 · 순서 · 링크 비교)를 한 곳에 둔다 |

- 테스트끼리 데이터를 공유하지만 각 테스트는 트랜잭션으로 되돌려진다(문의 제출 · 검색 기록이 다음 테스트에 남지 않는다).
- 시각에 기대는 기능(F-LOCATION-003)만 시각을 고정한다.
- 이미지 그림 파일(`bakerydemo/media/`)은 git이 추적하지 않는다 — 갤러리 화면은 이 PC의 파일에 기댄다(추측: 다른 PC에서는 그림이 없어 실패할 수 있다).

## 기능 목록

| 기능 ID | 기능 | keep.md / CONTRACT | 테스트 TYPE |
|---|---|---|---|
| F-MENU-001 | 위 메뉴로 모든 화면에 간다 | 메뉴 · K1 | FUNC |
| F-MENU-002 | 좁은 창에서 ☰로 메뉴가 열린다 | 메뉴 · K2 | FUNC(부품 존재) + 사람 |
| F-COMMON-001 | 공용 화면이 열린다 | 홈 · 공용 주소 | FUNC |
| F-COMMON-002 | 갤러리에 그림 목록이 보인다 | 후보 · K11 | FUNC |
| F-COMMON-003 | 사이트맵이 공개 주소를 나열한다 | 후보 · K11 | FUNC |
| F-BLOG-001 | 블로그 글 목록 순서가 그대로다 | 블로그 · K3 | FUNC |
| F-BLOG-002 | 태그를 누르면 그 태그의 글만 남는다 | 블로그 · K4 | FUNC |
| F-BLOG-003 | 없는 태그를 열면 블로그로 돌아가 안내가 뜬다 | 후보 · K11 | FUNC |
| F-BREAD-001 | 빵마다 원산지와 종류가 보인다 | 빵 · K5 | FUNC |
| F-BREAD-002 | 빵 목록 순서가 그대로다 | 빵(G15) | FUNC |
| F-BREAD-003 | 빵 목록은 12개씩 쪽으로 나뉜다 | 후보 · K11 | FUNC |
| F-LOCATION-001 | 매장 목록 순서가 그대로다 | 매장(G15) | FUNC |
| F-LOCATION-002 | 매장 상세에 요일별 영업시간이 보인다 | 매장 · K6 | FUNC |
| F-LOCATION-003 | 매장 상세의 영업 상태 문구가 시각에 따라 바뀐다 | 매장 · K6 | FUNC + REG |
| F-SEARCH-001 | 검색하면 맞는 글 · 빵 · 매장이 나온다 | 검색 · K7 | FUNC |
| F-SEARCH-002 | 검색어가 없거나 맞는 것이 없으면 안내가 뜬다 | 검색 | FUNC |
| F-SEARCH-003 | 검색 결과는 10개씩 쪽으로 나뉜다 | 후보 · K11 | FUNC |
| F-CONTACT-001 | 문의 폼에 입력 칸과 목적 선택지가 보인다 | 문의 · K8 | FUNC |
| F-CONTACT-002 | 문의를 보내면 감사 화면이 뜨고 문의 1건이 저장된다 | 문의 · K8 | INT |
| F-CONTACT-003 | 필수 칸을 비우면 저장되지 않고 폼이 다시 뜬다 | 문의 | FUNC |
| F-API-001 | `/api/v2/pages/`의 항목 이름과 값이 그대로다 | API · K9 | FUNC |
| F-API-002 | `/api/v2/images/` · `/api/v2/documents/`의 응답이 그대로다 | 후보 · K11 | FUNC |
| F-DATA-001 | 페이지 30 · 이미지 37개가 그대로다 | 데이터 · K10 | FUNC |

## 기능별 정의

### F-MENU-001 위 메뉴로 모든 화면에 간다
- 목적: 판을 올려도 메뉴 구성이 같다. 사전 조건: 공통 데이터.
- 입력 · 행동: `/`를 연다 → 위 메뉴 링크를 순서대로 읽고 각각 연다.
- 기대 결과: 링크 글자 · 주소 · 순서 = Breads `/breads/` · Locations `/locations/` · Blog `/blog/` · Gallery `/gallery/` · Contact Us `/contact-us/` · About `/about/`. 각각 200.
- 커버리지: 정상 6개(파라미터 6행). 비정상: `/about-us/` 404(keep.md에 적힌 원본 결과).

### F-MENU-002 좁은 창에서 ☰로 메뉴가 열린다
- 목적: JS 동작은 Django 테스트로 못 보므로 동작에 필요한 부품이 응답에 있는지만 지킨다. 동작은 사람이 본다(2026-12-14 확인).
- 기대 결과: ☰ 단추(`aria-label="Mobile menu"`, 대상 `#main-navigation`)가 있고, 페이지가 부르는 JS(jQuery · bootstrap.js)가 200으로 열린다.
- 근거: 사람 확인 결과는 `keep.md`. 판을 올린 뒤에도 사람이 다시 본다(CONTRACT ②).

### F-COMMON-001 공용 화면이 열린다
- 입력: `/` · `/about/` · `/search/` · `/sitemap.xml` · `/contact-us/`.
- 기대 결과: 모두 200. 홈 제목 「Welcome to the Wagtail Bakery!」.

### F-COMMON-002 갤러리에 그림 목록이 보인다
- 기대 결과: `/gallery/` 200, 보이는 그림 제목의 목록 · 순서 = 원본(`tests/expected/`에 뽑는다).
- 주의: 그림 파일이 이 PC의 `media/`에 기댄다(위 공통 흐름).

### F-COMMON-003 사이트맵이 공개 주소를 나열한다
- 기대 결과: `/sitemap.xml`의 `<loc>` 주소 목록 = 원본(`tests/expected/`). 순서는 원본 순서.

### F-BLOG-001 블로그 글 목록 순서가 그대로다
- 기대 결과: `/blog/` 제목 순서 = The Great Icelandic Baking Show · Desserts with Benefits · Bread and Circuses · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Tracking Wild Yeast (6개, `-date_published` — `blog/models.py:170-174`). 제목마다 상세 링크가 200.

### F-BLOG-002 태그를 누르면 그 태그의 글만 남는다
- 입력: 목록에 보이는 태그 8개 — baking · dessert · fermentation · fire · grain · sandwich · soda · yeast(파라미터 8행).
- 기대 결과: 태그마다 남는 글 제목 목록 = 원본(`tests/expected/`). 예: baking → The Greatest Thing Since Sliced Bread 하나.
- 경계: 목록의 태그 링크는 끝 `/`가 없다(`/blog/tags/baking`) → 301로 `/blog/tags/baking/`. 이 리다이렉트도 지킨다.

### F-BLOG-003 없는 태그를 열면 블로그로 돌아가 안내가 뜬다
- 입력: `/blog/tags/nonexist/`. 기대 결과: 302 → `/blog/`, 따라가면 「There are no blog posts tagged with "nonexist"」.
- 누락값: `/blog/tags/`(태그 없이) → 302 `/blog/`, 안내 없음(원본 코드 `blog/models.py:185-191` — 이 값은 테스트를 만들 때 원본에서 확인한다).

### F-BREAD-001 빵마다 원산지와 종류가 보인다
- 입력: 빵 상세 11개(파라미터 11행). 기대 결과: 상세에 「Origin」 · 「Type」과 그 값 = 원본(`tests/expected/`). 예: Bolani — Origin Afghanistan · Type Flatbread(keep.md).

### F-BREAD-002 빵 목록 순서가 그대로다
- 기대 결과: `/breads/` 제목 순서 = Bolani · Black bread · Bhakri · Bazin · Bammy · Baguette · Bagel · Arepa · Appam · Anpan · Anadama(11개, `-first_published_at` — `breads/models.py:184-187`).

### F-BREAD-003 빵 목록은 12개씩 쪽으로 나뉜다
- 데이터 상태: 빵이 11개라 한 쪽이다(경계 12 직전).
- 입력 → 기대: `?page=1` → 11개 / `?page=2`(넘침) → 마지막 쪽 11개 / `?page=abc`(비정상) → 1쪽 11개.
- 12개 넘는 경계는 예제 데이터로 재현할 수 없다 — 데이터를 더하면 「원본 데이터 그대로」가 깨지므로 더하지 않는다(커버리지 공백으로 둔다).

### F-LOCATION-001 매장 목록 순서가 그대로다
- 기대 결과: `/locations/`의 매장 이름 순서 = 원본(6개, `title` 순 — `locations/models.py:117-121`).

### F-LOCATION-002 매장 상세에 요일별 영업시간이 보인다
- 입력: 매장 6개(파라미터). 기대 결과: 「Opening hours」 아래 요일 · 시간 줄 = 원본(`tests/expected/`). 예: Akranes MON 09:00 - 18:00, TUES 09:00 - 20:00.

### F-LOCATION-003 매장 상세의 영업 상태 문구가 시각에 따라 바뀐다
- 사전 조건: 시각을 고정한다(`is_open`은 서버의 현재 시각 — `locations/models.py:185`).
- 입력(Akranes) → 기대:
  - 월 12:00(영업 안) → 「This location is currently open」
  - 월 08:59(열기 1분 전) → 「Sorry, this location is currently closed」
  - 월 09:00(여는 시각 정각) → open / 월 18:00(닫는 시각 정각) → open(`lte` · `gte`) / 월 18:01 → closed
  - **REG** 화 12:00(영업 안) → closed — 요일 코드가 `TUE` ≠ 저장값 `TUES`. 목 12:00 → closed(`THU` ≠ `THUR`). 원본 버그를 지금 동작으로 지킨다
- 실제 기대값은 테스트를 만들 때 원본 코드로 그 시각에 돌려 뽑는다(위 줄은 코드에서 읽은 예상 — 다르면 멈추고 묻는다).

### F-SEARCH-001 검색하면 맞는 글 · 빵 · 매장이 나온다
- 입력: `q` = bread · baking · the · a · iceland · reykjavik(파라미터 — 뒤 둘은 매장 주소에 걸린다). 기대 결과: 결과 제목 · 링크 · 순서 = 원본(`tests/expected/`). 예: bread → Bagel · Black bread · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread(6개).
- 순서의 근거: 결과는 관련도가 아니라 `Page.objects.live().filter(id__in=…)`의 기본 순서다(`search/views.py:36`) — 새 판의 SQLite 순위 변경(7.4)이 화면 순서에 직접 오지는 않을 것(추측).

### F-SEARCH-002 검색어가 없거나 맞는 것이 없으면 안내가 뜬다
- 누락값: `/search/` → 「You didn’t search for anything!」. 맞는 것 없음: `?q=zzz` → 「No results found」.

### F-SEARCH-003 검색 결과는 10개씩 쪽으로 나뉜다
- 데이터 상태: 어떤 검색어도 6개 이하다(bread 6 · the 6 · a 5).
- 입력 → 기대: `?q=a&page=2`(넘침) → 마지막 쪽 5개 / `?q=a&page=x`(비정상) → 1쪽 5개. 10개 넘는 경계는 F-BREAD-003과 같은 이유로 공백.

### F-CONTACT-001 문의 폼에 입력 칸과 목적 선택지가 보인다
- 기대 결과: `/contact-us/`에 이름 · 이메일 · 제목 · 내용 · 목적 칸, 목적 선택지 Comment · Question · Feedback(keep.md). 칸 이름은 원본 HTML에서 뽑는다.

### F-CONTACT-002 문의를 보내면 감사 화면이 뜨고 문의 1건이 저장된다 (INT)
- 입력: 모든 칸을 채워 POST(테스트 DB에서만). 기대 결과: 「Thanks! We've received your message …」 · 그 폼의 제출 수 +1(원본 DB는 2건 → 3건).
- 연계: 문의 화면의 동작이 저장된 데이터(관리 화면의 제출 목록)를 바꾼다 — 관리 화면 자체는 보지 않고 수만 센다.

### F-CONTACT-003 필수 칸을 비우면 저장되지 않고 폼이 다시 뜬다
- 입력: 필수 칸 다섯(제목 · 이름 · 이메일 · 목적 · 내용) 하나씩 비우기 · 이메일 형식 틀림(파라미터 6행). 기대 결과: 200 폼 다시, 제출 수 그대로.
- **REG** 오류 문구 「This field is required.」는 **제목 칸이 빌 때만** 보인다 — 템플릿이 `form.subject.errors`만 그린다(`templates/base/form_page.html:28-34`). 다른 칸은 저장은 안 되지만 안내도 없다. 지금 동작대로 지킨다.

### F-API-001 `/api/v2/pages/`의 항목 이름과 값이 그대로다
- 입력: `?offset=0` · `?offset=20`(기본 한 쪽 20개 — 30개를 두 쪽으로), 상세 `/api/v2/pages/60/`(홈).
- 기대 결과: JSON 전체가 원본과 같다(`tests/expected/`). `total_count` 30, `detail_url`은 `http://127.0.0.1:8000/…`(사이트 설정값).

### F-API-002 `/api/v2/images/` · `/api/v2/documents/`의 응답이 그대로다
- 기대 결과: images JSON 전체 = 원본(`total_count` 37), documents = `total_count` 0 · `items` 빈 목록.

### F-DATA-001 페이지 30 · 이미지 37개가 그대로다
- 기대 결과: 공개 페이지 수 30(API) · 이미지 37 · 문의 제출 2(DB 스냅샷 기준). 실제 DB 올리기 전후에도 같은 수(CONTRACT ③).

## 기능 간 연계 · 의존

| 연계 | 기능 | 근거 |
|---|---|---|
| 공용 템플릿(`base.html` · `includes/`)이 모든 화면에 들어간다 | F-MENU-001 · 002, 전 화면 | `templates/base.html` — 「공용」이 바뀌면 전체 회귀 |
| 검색 색인이 데이터에 기댄다 | F-SEARCH-001~003 ↔ F-DATA-001 | `update_index` 뒤에만 결과가 나온다 |
| 문의 제출이 데이터 수를 바꾼다 | F-CONTACT-002 → F-DATA-001 | 트랜잭션으로 되돌려 서로 영향 없게 한다 |
| 검색할 때 검색어가 기록된다(`Query.add_hit`) | F-SEARCH-001 | 화면에 안 보이는 쓰기 — 기능으로 넣지 않고, 올릴 때 import만 바뀐다(P6) |

## 원본 버그 · 확인하지 않은 것

- **REG** F-LOCATION-003: 화 · 목요일은 늘 「closed」(원본에서 기록해 확인함).
- **REG** F-CONTACT-003: 오류 문구는 제목 칸만(원본에서 기록해 확인함).
- 원본 그대로 지키는 이상한 점: 없는 태그 안내가 화면에 두 번 나온다(`tests/expected/blog.json`). `/blog/tags/`(태그 없음)는 302 `/blog/`, 안내 없음.
- 확인 안 함: 블로그 상세 · 빵 상세 · 매장 상세의 본문(StreamField) 글자는 기능으로 넣지 않았다 — 화면 본문을 지킬지는 내가 정한다(P4 데이터 위험과 관련). API 홈 상세(`/api/v2/pages/60/`)는 id · meta · title만 준다.

## 일부러 깨 보기 결과 (2026-12-14, 원본 `.venv`, 한 번에 하나 · `git restore`로 되돌림)

| # | 넣은 버그 (파일) | 기능 | 결과 |
|---|---|---|---|
| M1 | 메뉴를 거꾸로 (`base/templatetags/navigation_tags.py:top_menu`) | F-MENU-001 | FAIL ✔ |
| M2 | 블로그 정렬 방향 (`blog/models.py:174`) | F-BLOG-001 | FAIL ✔ |
| M3 | 태그 조건 빼기 (`blog/models.py:get_posts`) | F-BLOG-002 | FAIL ✔ (8행) |
| M4 | 원산지 칸에 종류를 그림 (`templates/breads/bread_page.html:35`) | F-BREAD-001 | FAIL ✔ (11행) |
| M5 | 빵 정렬 방향 (`breads/models.py:get_breads`) | F-BREAD-002 | FAIL ✔ |
| M6 | 쪽 크기 12 → 10 (`breads/models.py:paginate`) | F-BREAD-003 | FAIL ✔ |
| M7 | 매장 정렬 방향 (`locations/models.py:get_context`) | F-LOCATION-001 | FAIL ✔ |
| M8 | 닫는 시각 `gte` → `gt` (`locations/models.py:is_open`) | F-LOCATION-003 | FAIL ✔ (MON 18:00) |
| M9 | 원본 버그를 고침(화 · 목 요일 코드) | F-LOCATION-003 REG | FAIL ✔ (TUE · THU) |
| M10 | 검색에서 매장 결과 빼기 (`search/views.py:35`) | F-SEARCH-001 | 처음 PASS ✘ → 검색어 iceland · reykjavik를 더한 뒤 FAIL ✔ |
| M11 | 「No results found」 문구 (`templates/search/search_results.html:34`) | F-SEARCH-002 | FAIL ✔ |
| M12 | 감사 글을 그리지 않음 (`templates/base/form_page_landing.html`) | F-CONTACT-002 | FAIL ✔ |
| M13 | documents API 등록 빼기 (`api.py`) | F-API-002 | ERROR ✔ |
| M14 | 영업시간을 24시간 꼴로 (`templates/locations/location_page.html:52`) | F-LOCATION-002 | FAIL ✔ (6행) |
| M15 | 없는 태그 안내 문구 (`blog/models.py:189`) | F-BLOG-003 | FAIL ✔ |

넣지 않은 곳: F-MENU-002(☰ JS 동작 — 사람), F-COMMON-002 · 003, F-CONTACT-001 · 003, F-API-001, F-DATA-001 — 모두 원본 출력 전체를 그대로 견주는 테스트라 값이 하나라도 바뀌면 FAIL한다(추측 — 뮤테이션으로 직접 보지는 않았다).

## 최종 검토

- 누락: keep.md의 ✔ 줄과 고른 후보(쪽 나누기 둘 · API images · documents · 갤러리 · 사이트맵 · 없는 태그)가 모두 ID를 받았다. 관리 화면 · `Query` 기록 · `/django-admin/`은 범위 밖으로 뺐다.
- 중복 · 형식: ID 23개, 형식은 `harness/check_ids.py`로 검사한다.
- 커버리지 공백: 쪽 나누기의 「한 쪽을 넘는」 경계(데이터가 모자람), ☰ 동작(사람 확인).
