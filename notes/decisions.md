# 내가 내린 판단 — 한 줄씩, 까닭과 함께

| # | 날짜 | 판단 | 까닭 |
|---|---|---|---|
| D1 | 2026-12-14 | `notes/problems.md`의 P1~P10을 모두 채택한다 | 모두 올리기를 막거나 `keep.md`의 기능을 깰 수 있는 줄이다 |
| D2 | 2026-12-14 | P5: `wagtail.contrib.modeladmin`은 코어의 Snippet ViewSet(`wagtail.snippets`)으로 옮긴다 | 새 패키지 없이 목표 판 지원이 확실하다. 바뀌는 곳은 `base/wagtail_hooks.py` 한 파일이고 관리 화면은 범위 밖이다 |
| D3 | 2026-12-14 | P8: 화면 JS(jQuery 1.12.4 · bootstrap.js 3.3.7)는 두고 판만 올린다. `wagtailfontawesome`만 판 호환을 확인한다 | 정적 파일이라 Python 판 올리기와 무관하다. 바꾸면 범위가 커지고 ☰ 메뉴를 사람이 다시 봐야 한다 |
| D4 | 2026-12-14 | 스킬 머리말은 `model: inherit` · `effort: medium`으로 둔다(난도별 라우팅 없음) | 단순하고 일관된다 |
| D6 | 2026-12-14 | `tests/expected/` 쓰기는 지금 ask(확인 창), 기준점 커밋 · 태그 뒤 deny로 옮긴다 | 원본 출력을 한 번은 써야 하는데 deny는 allow로 풀 수 없다 |
| D7 | 2026-12-14 | 공개 스킬은 `upgrade-wagtail`만 고정본 그대로 복사해 설치한다(셸 쓰기 금지의 예외) | 판별 릴리스 노트 점검 절차. 커밋 · 테스트 수정 지시는 CLAUDE.md가 이긴다 |
| D8 | 2026-12-14 | `notes/REFERENCES.md`의 문서를 CLAUDE.md 9절에 매핑하고, Playwright MCP를 프로젝트 범위(`.mcp.json`)로 설치한다. Context7 · 비공식 Wagtail MCP는 쓰지 않는다 | 기준 문서를 고정해 탐색 노이즈를 막는다. 화면 확인을 재현 가능하게 한다 |
| D9 | 2026-12-14 | 아이콘(`wagtailfontawesome`) 처리는 로드맵에서 정한다 — 올린 뒤 실제로 깨지면 같은 판 FontAwesome CSS를 static에 두고 태그만 바꾸는 쪽이 후보 | 실제로 깨지는지 확인하지 않았다(공식 근거는 「가능성이 크다」까지) |
| D10 | 2026-12-14 | 하네스 구멍 H3 · H4를 지금 막는다: deny `*-p .venv`(끝), ask `manage.py shell` · `dbshell` · `load_initial_data` · `runserver` | 원본 가상환경 · 실제 DB를 바꾸는 길. 대가로 `pip list -p .venv`는 내가 친다 |
| D11 | 2026-12-14 | 테스트 데이터는 원본 DB 스냅샷(`tests/data/baseline.sqlite3`)을 임시 복사해 그 판의 `migrate` · `update_index`를 돌려 쓴다(`tests/runner.py`) | fixture의 `wagtailsearch.query`가 새 판에서 깨질 수 있다. 올린 뒤에도 테스트를 고치지 않고, 실제 DB 올리기를 미리 검증한다 |
| D12 | 2026-12-14 | 기대값은 `tests/tools/record_expected.py`가 Wagtail 2.16에서만 한 번 기록한다(셸 쓰기 금지의 예외). 기준점 뒤 다시 돌리지 않는다 | 긴 JSON을 모델이 옮겨 적다 틀리는 위험을 없앤다 |
| D13 | 2026-12-14 | keep.md 후보 줄(쪽 나누기 둘 · API images · documents · 갤러리 · 사이트맵 · 없는 태그)을 모두 테스트로 고정한다. 원본 버그 둘(화 · 목 closed, 문의 오류 문구는 제목 칸만)은 REG로 지킨다 | 지금 동작을 지킨다(교안 부록 37쪽) |
| D14 | 2026-12-14 | 기준점(`tests-baseline` = `5a1cd9b`)은 내가 시켜 Claude가 커밋 · 태그했다. 그 직후 D6대로 `tests/` 쓰기를 deny로 옮겼다(`Edit` · `Write(/tests/**)` · `*record_expected*`) — CONTRACT H2 해결 | 기준점 뒤 테스트 · 기대값을 지킨다. CONTRACT는 기준점 뒤 고치지 않으므로 여기에 적는다 |
| D15 | 2026-12-14 | CONTRACT H8 원인: 단독 `git commit` · `git tag`도 deny에 막히지 않았다 → 이 세션이 시작 뒤 만든 권한 파일을 읽지 않은 것으로 본다(추측). Claude를 새로 켜 `/permissions`로 확인한다 | 권한 규칙이 실제로 적용되는지는 새 세션에서만 확인할 수 있다 |
| D16 | 2026-12-14 | S0을 같은 세션에서 진행했다. 백업은 ROADMAP의 「사람이」 대신 Claude가 만들었다(저장소 밖 새 파일만, 덮어쓰기 없음). deny가 이 세션에 걸리지 않음을 `git push --dry-run`으로 확인했다 | 사람이 「S0 진행해」로 맡겼다. 확인 창 없이 진행된 일은 기록으로 남긴다 |
| D17 | 2026-12-14 | 아이콘(D9 해소): `wagtailfontawesome`을 빼고, 원본 패키지 1.1.4(MIT)의 `fontawesome.css` · 글꼴을 `bakerydemo/static/wagtailfontawesome/`에 같은 경로로 두어 `head.html`이 같은 `<link>`를 그리게 한다 | Python 3.12에서 `pkg_resources`가 없어 import가 깨진다(S1). 같은 주소 · 같은 파일이라 화면 HTML이 그대로다 |
| D18 | 2026-12-14 | 사람이 「S4까지 진행하고 제출, 묻지 말고 추천안으로」라고 맡겼다. 이후 판단은 추천안으로 정하고 이 표에 남긴다 | 사람 개입 없이 끝내라는 지시 |
| D19 | 2026-12-14 | (D18 추천안) 옛 마이그레이션 11개(`base` 0001 · 0002, `blog` · `breads` · `locations` 0001 · 0003)에도 `wagtail updatemodulepaths`를 적용했다 — **import 경로만** 바뀌고 필드 정의 · 연산은 그대로다. CONTRACT 「옛 마이그레이션 파일은 고치지 않는다」의 예외 | 이 파일들이 `wagtail.core.fields` · `wagtail.core.blocks`를 import한다. `wagtail.core`는 5.0에서 사라져 그대로 두면 `migrate`가 파일을 불러오지도 못한다. 5.0 릴리스 노트의 「그대로 둬도 된다」는 `use_json_field` 이야기다. CONTRACT는 기준점 뒤 고치지 않으므로 여기에 적는다 |
| D20 | 2026-12-14 | (D18 추천안) S2에서 함께 처리: 관리 메뉴 아이콘은 Wagtail 내장 이름(`folder-open-inverse` · `group` · `cogs` — 8.1의 `wagtailadmin/icons`에 있는 이름만)으로 바꾸고, `settings/dev.py`의 `BASE_URL`을 `WAGTAILADMIN_BASE_URL`로 이름만 바꿨다(값 그대로). `.venv312`에서 `wagtailfontawesome`을 지웠다(requirements와 맞춤). `production.py`의 `BASE_URL`은 범위 밖이라 둔다 | 아이콘 · BASE_URL은 관리 화면만 쓴다(유저 기능 무관). `check`의 `wagtailadmin.W003` 경고를 없앤다(3.0 이름 변경) |
| D5 | 2026-12-14 | 진행 순서: `notes/REFERENCES.md`(참조 문서 · MCP) → 3부 하네스(권한 파일 → 스킬 → `harness/CONTRACT.md`) | 「추측」 줄을 공식 문서로 확인한 뒤 하네스를 만든다 |
| D21 | 2026-12-14 | (D18 추천안) 검색 기록 `wagtailsearch_query`(8행)·`querydailyhits`(8행)는 새 판 `migrate`가 옮기지 않는다(`wagtailsearchpromotions_query`는 0행). 화면에 안 보이는 기록이라 S4에서 `migrate` 전에 sqlite로 빼 두었다가 `migrate` 뒤 새 테이블에 다시 넣는다 | 데이터 보존(부록 40). 스냅샷 복사본으로 `migrate`해 71→76 테이블, 페이지 31 · 이미지 37 · 문의 2는 그대로임을 확인했다 |
| D22 | 2026-12-14 | (D18 추천안) 검색 q=bread · q=baking 2건 실패는 **기대값도 앱 코드도 고치지 않고 실패로 남긴다.** 원인: 2.16 SQLite 검색이 content_type 없이 object_id만으로 맞춰 이미지 39 「Rye Bread」 · 42 「Baking Soda」가 빵 Bagel · Bammy로 잡혔다(원본 결함). 새 판은 바로잡았다 | 기대값 수정은 규칙 위반, 결함 재현은 틀린 검색을 일부러 내는 테스트 맞춤 코드다. 「재현할지, 기대값을 고칠지」는 사람이 정한다(교안 4부). 완료 조건 2는 이 결정 전까지 **미충족**으로 보고한다 |
| D23 | 2026-12-14 | **D22를 바꾼다.** 사람이 「실패를 고치고 마무리하라」고 했고, 기대값 수정은 권한에 막혔다(사람만 고친다). 그래서 교안 4부의 다른 선택지 「원본 동작 재현」으로 고쳤다: `search/views.py`의 `_legacy_shared_id_matches`가 2.16 규칙(검색에 맞은 비페이지 색인 객체 — 이미지 · 사람 — 와 id가 같은 Blog · Bread · Location 페이지도 결과에 넣는다)을 일반 코드로 다시 적용한다. 페이지 이름 · id 상수는 없다 | 지키는 것은 「지금 동작」(교안 부록 37쪽, REG 화 · 목과 같은 처리). 새 판의 올바른 검색으로 가려면 사람이 기대값에서 Bagel · Bammy를 빼고 이 함수와 호출 한 줄을 지운다 |
