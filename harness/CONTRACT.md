# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 한 번에 올린다

- 판을 올리기 전에 쓰는 한 장이다. 올리기가 끝났는지는 이 장의 「완료 기준」으로만 판단한다.
- 테스트가 「맞다」고 볼 값은 **원본(태그 `legacy-start` · 가상환경 `.venv`)이 실제로 낸 출력**이다(특성 테스트). 옳은 동작이 아니라 지금 동작을 지킨다.
- 근거: 요청 `notes/request.md` · 지킬 기능 `notes/keep.md` · 문제 `notes/problems.md` · 판단 `notes/decisions.md` · 공식 문서 `notes/REFERENCES.md`
- 기준점 커밋(테스트 · 기대값 · 이 장) 뒤로는 이 장과 `tests/` · `tests/expected/`를 고치지 않는다. 고쳐야 하면 내가 정하고 `notes/decisions.md`에 적는다.

| 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 완료 기준 · 변경 범위 | 3부(지금) | Claude 초안, 내가 확인 |
| 유지할 기능 표의 기능 ID · 테스트 ID 칸 | 4부 기능 고정(`feature-tests`) | Claude, 쓰기 확인 창에서 내가 확인 |
| 기준점 기록 | 기준점 커밋 · 태그 뒤 | 내가 |

## 목표 — 끝나면 참이 되는 것

| 구성 | 지금(원본) | 목표 | 근거 |
|---|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12.x (`.venv312`, 키트 3.12.16) | 지원 표: Wagtail 8.1 = Python 3.11~3.15, Django 6.0 = 3.12~3.14 |
| Django | 4.0.10 | 6.0.x | Wagtail 8.1 = Django 5.2 · 6.0 · 6.1 |
| Wagtail | 2.16.3 | 8.1.x | `notes/request.md` |
| 원본 | `.venv` · 태그 `legacy-start` · `bakerydemodb` | 그대로 남는다 | 돌아갈 기준점 |

## 유지할 기능 — `notes/keep.md`의 줄마다 테스트가 붙는다

기능 ID는 4부 기능 고정 때 `notes/FEATURE_CHECKLIST.md`와 함께 붙인다(`CLAUDE.md` 「ID 규칙」).

| # | 유지할 기능 (유저가 하는 일 → 보이는 결과) | 확인 수단 | 기능 ID | 테스트 ID |
|---|---|---|---|---|
| K1 | 홈과 위 메뉴로 `/blog/` · `/breads/` · `/locations/` · `/gallery/`에 간다 | 테스트 | | |
| K2 | 좁은 창에서 ☰를 누르면 메뉴가 열린다 | **사람(브라우저)** — JS 동작이라 Django 테스트로 못 본다. ☰ 단추와 JS 파일이 응답에 있는지만 테스트한다 | | |
| K3 | `/blog/` 글 목록 순서가 원본과 같다 (글 6개) | 테스트 | | |
| K4 | 태그를 누르면 그 태그의 글만 남는다 | 테스트 | | |
| K5 | 빵마다 원산지와 종류가 보인다 | 테스트 | | |
| K6 | 매장의 영업시간과 영업 상태 문구가 보인다 (시각 고정) | 테스트 | | |
| K7 | `/search/?q=bread`가 맞는 글 · 빵 · 매장을 보여 준다 | 테스트 — 순서는 새 판에서 바뀔 수 있다(`REFERENCES.md` 4-2) | | |
| K8 | 문의를 보내면 감사 화면이 뜬다 | 테스트(테스트 DB에서만 보낸다) | | |
| K9 | `/api/v2/pages/`의 항목 이름과 값이 그대로다 (30개) | 테스트 — 기대값 `tests/expected/` | | |
| K10 | DB의 페이지 30 · 이미지 37개가 그대로다 | 테스트 + 실제 DB 올리기 전후 수 비교 | | |
| K11~ | `keep.md` 「후보」 줄(빵 12개씩 쪽 · 검색 10개씩 쪽 · `/api/v2/images/` · `documents` · 갤러리 · 없는 태그 안내) | 넣을지는 내가 4부 앞에서 정한다 | | |

## 완료 기준 — 내가 돌릴 명령과 기대하는 결과

명령은 저장소 루트의 PowerShell에서 한 줄씩 친다.

| 완료 조건 | 명령 | 기대하는 결과 |
|---|---|---|
| ① 목표 판 | `.\.venv312\Scripts\python.exe --version` | `Python 3.12.` |
| | `.\.venv312\Scripts\python.exe -m pip show wagtail django` | `Version: 8.1.` · `Version: 6.0.` |
| | `.\.venv312\Scripts\python.exe -m pip check` | `No broken requirements found.` |
| ② 유저 기능 그대로 | `.\.venv312\Scripts\python.exe manage.py test` | `OK`, 테스트 수 ≥ 기준점의 수, `skipped` 0 |
| | `.\.venv312\Scripts\python.exe manage.py check` | `System check identified no issues` |
| | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | `No changes detected` |
| | 새 서버(`.venv312 … runserver 8040`)에서 1부 화면 다시 보기, ☰ 메뉴 | 원본과 같다(사람) |
| ③ API · 데이터 그대로 | 같은 테스트 + `/api/v2/pages/` · `/api/v2/images/`의 `total_count` | 30 · 37, 실제 DB 올린 뒤에도 같다 |
| ④ 커밋 | `git log --oneline` · `git tag` · `git status` | 기준점 태그와 올린 커밋이 있고 남은 변경이 없다 |
| 공통 | `git diff <기준점 태그> --stat -- tests harness` | 출력 없음(테스트 · 기대값 · 이 장이 그대로) |
| 공통 | `.\.venv\Scripts\python.exe harness\check_ids.py` | `[ID] 통과` (형식 · 중복 · 누락 · 끊어진 참조 없음) |

## 변경 범위

| 구분 | 파일 | 언제 |
|---|---|---|
| 고쳐도 된다 | `requirements/base.txt` · `requirements.txt` · `runtime.txt` | 올리기 — 고칠 때마다 묻는다 |
| 고쳐도 된다 | `bakerydemo/settings/base.py` · `dev.py` · `urls.py` | 올리기(import · 앱 등록 · `USE_L10N` · `STORAGES`) |
| 고쳐도 된다 | `bakerydemo/{base,blog,breads,locations,search}/*.py` · `templatetags/` · `management/` · `wagtail_hooks.py` | 올리기(import · 패널 · Snippet ViewSet · 검색 `Query`) |
| 고쳐도 된다 | `bakerydemo/*/migrations/` 새 파일 | 새 판이 만드는 마이그레이션만. 옛 마이그레이션 파일은 고치지 않는다(5.0 전 파일은 그대로 둬도 된다 — 5.0 릴리스 노트) |
| 고쳐도 된다 | `bakerydemo/templates/` | 템플릿 태그가 없어진 곳만(아이콘 — `REFERENCES.md` 4-1). JS(jQuery · bootstrap.js)는 둔다(D3) |
| 고치지 않는다 | `tests/` · `tests/expected/` · `harness/` | 기준점 뒤 |
| 고치지 않는다 | `.venv/` · 태그 `legacy-start` · `bakerydemodb`(올리기 전 복사 전까지) | 늘 |
| 고치지 않는다 | `requirements/production.txt` · `settings/production.py` · 운영 배포 파일(Dockerfile · app.json · Procfile …) | 범위 밖(`problems.md` 「올리지 않은 줄」 G6 · G11) |
| 고치지 않는다 | `bakerydemo/static/` 의 JS · CSS | D3 |

## 하네스 점검 — 지금 막지 못하는 구멍 (고치지 않았다, 막을지는 내가 정한다)

권한 파일은 `.claude/settings.json`(공유) · `.claude/settings.local.json`(이 PC의 명령)이다. 권한 규칙은 **명령 글자**만 보고, 명령이 실제로 무슨 파일을 쓰는지는 모른다.

| # | 구멍 | 근거 | 막을 규칙(제안) |
|---|---|---|---|
| H1 | 기대값을 명령으로 쓰는 길: 경로를 글자로 쓰지 않는 스크립트(`python -c` · 임시 .py에서 경로를 이어 붙이기)는 `*tests/expected*` deny를 피한다 | `settings.json` deny는 명령 글자 매칭 | 기준점 뒤 `Edit` · `Write(/tests/**)`를 deny로 옮기고, 완료 기준 「`git diff <기준점> -- tests harness` 출력 없음」을 리뷰가 늘 본다(이미 `review-diff`에 있음) |
| H2 | 기대값 쓰기가 지금은 ask(확인 창)다 | `settings.json` ask `Edit(/tests/expected/**)` — D6 | 기준점 커밋 · 태그 직후 deny로 옮긴다(내가 지시) |
| H3 | 원본 `.venv`에 설치하는 길: `kituv.py pip install … -p .venv`처럼 `-p .venv`가 **맨 끝**이면 deny(`*-p .venv *`)에 안 걸린다 | `settings.json` deny | **막음(D10)** — deny `*-p .venv`. 읽기 명령 `pip list -p .venv`는 내가 친다 |
| H4 | 실제 DB를 바꾸는 길: `manage.py shell` · 임의 관리 명령 · 서버에서의 문의 제출 | 설정의 DB가 `bakerydemodb` 하나(`settings/base.py:116-121`) | **일부 막음(D10)** — ask `shell` · `dbshell` · `load_initial_data` · `runserver`. 남은 것: 다른 관리 명령 · 스크립트. 실제 DB 올리기 전 복사를 그 단계의 선행 조건으로 둔다 |
| H5 | 미디어 파일(`bakerydemo/media/images` · `original_images`)은 git이 무시하고 DB 복사에도 안 담긴다 | `git status --ignored` | 실제 DB 올리기 전에 `media/`도 저장소 밖에 복사한다 |
| H6 | 「됐다」를 Claude 말로만 판단할 위험 | — | 위 「완료 기준」 명령을 내가 직접 친다. 테스트 수 비교는 기준점 때 수를 「기준점 기록」에 적어 둔다 |
| H7 | 커밋에 셋업 파일이 끼는 길 | `.gitignore`가 `.venv*/` · `bakerydemodb` · `settings.local.json` · `media/` · `__pycache__`를 이미 무시함(확인함) | 추가 규칙 없음. DB 복사본은 저장소 밖(`..\`)에 둔다 |

## 기준점 기록 (4부 기능 고정 뒤 내가 채운다)

- 기준점 태그:
- 기준점 커밋:
- 기준점 테스트 수 (`.venv`):
- 페이지 · 이미지 수:
