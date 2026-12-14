# 지킬 기능 체크리스트 — 2022년 원본(`legacy-start`) 기준

한 줄은 「유저가 하는 일 → 보이는 결과」다. 원본 서버(`runserver 8040`)에 요청해 확인한 줄은 ✔, 아직 화면에서 확인하지 못한 줄은 ？(사람이 직접 본다).

## request.md의 여덟 줄

- ✔ 메뉴: 홈(`/`)과 위 메뉴로 `/blog/` · `/breads/` · `/locations/` · `/gallery/`에 간다 → 모두 200 (`/about-us/`는 404)
- ✔ 메뉴: 좁은 창에서 ☰ 단추를 누르면 메뉴가 열린다 → 사람이 VS Code 브라우저에서 확인(2026-12-14): Breads · Locations · Blog · Gallery · Contact Us · About (jQuery 1.12 · bootstrap.js 3.3.7에 기댄다)
- ✔ 블로그: `/blog/`의 글 목록 순서가 원본과 같다 → 글 6개 (순서는 4부 테스트의 기대값으로 고정)
- ✔ 블로그: 태그 단추를 누르면 그 태그의 글만 남는다 → `/blog/tags/baking/` 등 (태그: baking · dessert · fermentation · fire · grain …)
- ✔ 빵: 빵마다 원산지와 종류가 보인다 → `/breads/`에 Origin Afghanistan / Type Flatbread, Origin Scandinavia / Type Rye bread
- ✔ 매장: 영업시간과 영업 상태 문구가 보인다 → `/locations/akranes/`에 「Opening hours」 · 「This location is currently open」(닫혔으면 「Sorry, this location is currently closed」, `templates/locations/location_page.html:23-25`). `locations/models.py:185 is_open`이 만든다. 시각에 따라 바뀌므로 테스트는 시각을 고정한다
  - **원본 버그(REG):** 화 · 목요일에는 영업시간 안이어도 늘 「closed」다 — `is_open`이 요일을 `TUE` · `THU`로 만들지만 저장값은 `TUES` · `THUR`(`locations/choices.py`). 지금 동작대로 고정한다
- ✔ 검색: `/search/?q=bread`가 맞는 글 · 빵 · 매장을 보여 준다 → 결과 화면 200
- ✔ 문의: `/contact-us/`에 이름 · 이메일 · 제목 · 내용 · 목적(Comment · Question · Feedback)을 보내면 「Thanks! We've received your message …」가 뜬다
- ✔ 외부 연동 API: `/api/v2/pages/`의 항목 이름과 값이 그대로다 → 전체 30개 (빵 11 · 블로그 6 · 매장 6). 값에 `detail_url`이 `http://127.0.0.1:8000/…`로 나온다(사이트 호스트 설정값)
- ✔ 데이터: 페이지 30개 · 이미지 37개(`/api/v2/images/`)

## 화면에서 찾아 더한 후보 (요청에 없던 것 — 넣을지 사람이 정한다)

- ✔ 빵 목록은 12개씩 쪽으로 나뉜다 (`breads/models.py:197`, `/breads/?page=2` 200)
- ✔ 검색 결과는 10개씩 쪽으로 나뉜다 (`search/views.py`)
- ✔ 외부 연동 API는 `/api/v2/images/` · `/api/v2/documents/`도 연다 (둘 다 200). 요청에는 pages만 있다
- ✔ 갤러리 화면 `/gallery/`가 열린다
- ✔ 없는 태그를 열면 `/blog/`로 돌아가 「There are no blog posts tagged with "nonexist"」 안내가 뜬다 (`blog/models.py:189`, `/blog/tags/nonexist/` → 302 → 안내 확인)
- ✔ `/sitemap.xml` · `/search/` 같은 공용 주소가 열린다? ？ — 확인하지 않았다

## 참고

- 문의 보내기를 확인하느라 원본 DB(`bakerydemodb`)에 문의 제출 1건이 생겼다(페이지 · 이미지 수는 그대로). DB는 git이 추적하지 않는다. 4부에서 올리기 전에 `Copy-Item bakerydemodb ..\bakerydemodb.before`로 복사할 때 이 1건도 함께 담긴다.
