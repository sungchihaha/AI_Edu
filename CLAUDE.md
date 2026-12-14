# bakerydemo 현대화 — Wagtail 2.16 → 8.1 · Django 4.0 → 6 · Python 3.10 → 3.12

2022년에 멈춘 Wagtail 공식 예제 사이트(The Wagtail Bakery)를, 유저가 쓰는 기능은 그대로 둔 채 현행 판으로 올린다.
이 파일은 대화마다 읽힌다. 늘 지킬 규칙만 둔다. 상세한 근거는 `notes/`에 있다.

> **모호하거나 지시가 서로 부딪히면 멋대로 고르지 말고 나에게 먼저 묻는다.** 서브에이전트는 묻지 못하니 멈추고 보고한다.

## 0. 자원 · 실행 환경

| 항목 | 값 |
|---|---|
| OS · 셸 | Windows 11, PowerShell(기본) · Git Bash(보조) |
| 저장소 루트 | `D:\lab\modernize\bakerydemo` (앱 코드는 안쪽 `bakerydemo/`) |
| 원본 가상환경 | `.venv` — Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10. 판 확인: `py -3.12 ..\setup\kituv.py pip list -p .venv` — 권한 규칙이 막으니 내가 친다(D10). 이 가상환경에는 pip이 없다 |
| 목표 가상환경 | `.venv312` — 키트 Python 3.12(`..\.tools\python\cpython-3.12.16-*`)로 4부에서 새로 만든다 |
| DB | `bakerydemodb`(SQLite, git이 추적하지 않는다) |
| 서버 포트 | 8040 |
| 메모리 · GPU | 확인하지 않았다 — 이 작업은 둘에 기대지 않는다 |

가상환경은 활성화하지 않고 Python을 경로로 부른다(PowerShell 표기, Git Bash는 `.venv312/Scripts/python.exe`).

| 하는 일 | 명령 |
|---|---|
| 서버 | `.\.venv312\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/ |
| 테스트(전체) | `.\.venv312\Scripts\python.exe manage.py test tests --testrunner tests.runner.SnapshotRunner` |
| 테스트(선별) | `.\.venv312\Scripts\python.exe manage.py test tests.<모듈>.<클래스> --testrunner tests.runner.SnapshotRunner` — 고를 클래스는 `notes/FEATURE_MAP.md` |
| 경고까지 보며 테스트 | `.\.venv312\Scripts\python.exe -Wa manage.py test tests --testrunner tests.runner.SnapshotRunner` |
| Django 점검 | `.\.venv312\Scripts\python.exe manage.py check` |
| 빠진 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` |
| DB 복사 · 되돌리기 | `Copy-Item bakerydemodb ..\bakerydemodb.before` · `Copy-Item ..\bakerydemodb.before bakerydemodb -Force` |
| git 조회 | `git status` · `git diff` · `git log --oneline` · `git tag` |
| ID · 매핑 검사 | `.\.venv312\Scripts\python.exe harness\check_ids.py` (`[ID] 통과`가 나와야 한다) |
| 완료 기준 | `harness/CONTRACT.md` 「완료 기준」의 명령 |

- 검사 명령은 한 줄에 하나씩 실행한다. `;` · `&&`로 이어 붙이지 않는다.
- 위 명령은 모두 목표 가상환경 `.venv312` 기준이다(S4에서 바꿨다). 원본 `.venv`는 건드리지 않는다.

## 1. 현황 · 문제 · 목표

- **현황:** 2022-04-11 원본(`64a1021`, 태그 `legacy-start`). 유저 화면 · 외부 연동 API(`/api/v2/pages/` · `images` · `documents`)만 다룬다. 관리 화면(`/admin/`)은 범위 밖이다.
- **문제:** 알려진 취약점이 걸린 판 · 서로 묶인 의존성(Wagtail 2.16이 Django와 Pillow를 묶는다) · 지원 끝난 프런트(jQuery 1.12.4 · bootstrap.js 3.3.7) · 테스트 0개. 근거는 `notes/gap.md`.
- **목표:** Wagtail 8.1 · Django 6 · Python 3.12에서 돈다. 유저가 쓰는 기능(`notes/keep.md`)과 외부 연동 API 응답 · DB 데이터(페이지 30 · 이미지 37)가 그대로다.
- **완료 조건 넷:** ① 설치된 판이 목표다 ② 기능 중심 테스트가 모두 통과하고 테스트 수가 줄지 않았으며 화면이 원본과 같다 ③ 같은 테스트 · 페이지와 이미지의 수가 올리기 전과 같다 ④ 기준점 태그와 올린 커밋이 있고 `git status`에 남은 변경이 없다.
- **방식:** 기능을 먼저 테스트로 고정하고(지금 사이트가 실제로 내는 결과가 기대값), 새 가상환경에 목표 판을 설치해 한 번에 올린다. 막히면 기준점으로 돌아가 판을 나눠 올린다.

## 2. 폴더 구조와 Claude의 권한

```
bakerydemo/                 ← 저장소 맨 위
├── CLAUDE.md               ← 이 파일
├── .claude/settings.json   ← 권한 파일 · .claude/skills/ ← 스킬
├── .mcp.json               ← 프로젝트 MCP(Playwright)
├── notes/                  ← 기록(아래 「md 파일 체계」)
├── harness/                ← 검증 기준 `CONTRACT.md` 한 장
├── tests/                  ← 기능 중심 테스트 · tests/expected/ 원본 기대값
├── bakerydemo/             ← 앱 코드(base · blog · breads · locations · search · settings · templates)
├── requirements/           ← 의존성(base.txt · production.txt)
├── .venv/                  ← 원본 가상환경 (건드리지 않는다)
└── bakerydemodb            ← 원본 DB (건드리지 않는다)
```

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/` | 테스트 스킬이 쓴다. `tests/expected/`는 원본에서 뽑을 때 한 번만 쓰고 그 뒤로 고치지 않는다 |
| `harness/` | 검증 기준 `CONTRACT.md` · ID 검사 `check_ids.py`. 고칠 때마다 묻고, 기준점 커밋 뒤에는 고치지 않는다 |
| `bakerydemo/` · `requirements/` | 수정 단계에서 그 단계의 변경 범위 안만 고친다. 고칠 때마다 묻는다 |
| `.claude/` | 쓸 때마다 내가 확인한다 |
| `.venv/` · `bakerydemodb` | 고치지 않는다. 올리기 전에 DB는 복사해 둔다 |

## 3. 공통 규칙

- **한 번에 올린다.** 목표 판을 새 가상환경(`.venv312`)에 설치해 올린다. 원본 `.venv`와 태그 `legacy-start`는 건드리지 않는다.
- **테스트와 기대값은 고치지 않는다.** 테스트가 실패하면 앱 코드를 고친다. 실패 원인이 기대값이 틀린 것으로 보이면 고치지 말고 나에게 묻는다(원본의 버그를 재현할지, 기대값을 내가 고칠지 내가 정한다).
- **커밋 · 태그 · 푸시는 내가 한다.** 요청받지 않으면 하지 않는다.
- **원인에 직접 관련된 것만, 어떤 입력에도 맞게 고친다.** 테스트 값에 맞춘 분기나 상수는 테스트를 속이는 것이다.
- **파일은 편집 도구로만 고친다.** 셸 · 스크립트로 파일을 쓰지 않는다.
- **확정한 변경 범위 밖은 읽기만 한다.**
- **원본 확인용으로 DB를 바꾸지 않는다.** 서버를 켜서 보는 것은 되지만 문의 제출처럼 DB에 쓰는 동작은 먼저 묻는다(이미 문의 1건이 생겼다 — `notes/keep.md` 「참고」).
- **내가 정한 판단은 `notes/decisions.md`에 까닭과 함께 한 줄씩 적는다.** git은 가상환경과 DB를 되돌리지 않는다.
- 답과 보고는 한국어로 쓴다.

## 4. 보고 형식 · md 파일 체계

보고는 이 순서로 쓴다: ① 결론 한 줄 ② 표 하나(구분 | 항목 | 결과 | 근거 — 파일:줄 또는 명령 출력) ③ 읽을 곳(바꾼 기록 · 파일과 절) ④ 사람이 판단할 것 1~3줄.

- 테스트 결과는 명령 출력의 요약 줄을 그대로 옮긴다. 직접 확인하지 못한 것은 「추측」이라고 쓴다.
- 단계마다 무엇을 하는지 먼저 짧게 설명하고, 파일을 쓴 뒤에는 어디를 읽으면 되는지 알린다.

| 파일 | 내용 | 쓰는 때 |
|---|---|---|
| `notes/request.md` | 요청 · 유지할 기능 여덟 줄 | 1부 (완료) |
| `notes/keep.md` | 지킬 기능 체크리스트(✔ 확인 · ？ 미확인) | 2부 (완료) |
| `notes/gap.md` | 차이 분석 — 막는 것 · 깨질 위험(줄마다 근거) | 2부 (완료) |
| `notes/problems.md` | 풀 문제와 확인 방법(P1~P10 모두 채택) | 2부 (완료) |
| `notes/FEATURE_CHECKLIST.md` | `keep.md`를 ID · 데이터 · 커버리지로 확장(기능 23) | 4부 기능 고정 (완료) |
| `notes/FEATURE_MAP.md` | 기능 ↔ 코드 ↔ 테스트 매핑 | 아래 「매핑」 |
| `notes/REFERENCES.md` | 단계별 참조 공식 DOCS · MCP 추천과 추측 줄 검증 | 3부 앞 (초안 완료 — 적용은 내가 정한다) |
| `notes/ROADMAP.md` | 단계적 수정 로드맵 S0~S4 · 실행 기록 양식 | 테스트 · 매핑 뒤 (계획 완료 — 실행은 S0부터) |
| `notes/decisions.md` | 내가 내린 판단과 까닭 | 판단할 때마다 |
| `notes/analysis.md` | 에러 · 실패 원인 분석(`analyze-cause`가 절을 더한다) | 막힐 때마다 |
| `notes/review.md` | 단계별 리뷰를 한 파일에 누적 | 단계 끝날 때마다 |
| `notes/report.md` | 전후 비교 보고 | 완료 확인 |

에이전트가 만든 초안과 보고는 내가 직접 읽고 내 선호에 맞게 고친다. 내가 고친 `CLAUDE.md` · `.claude/` · `notes/`의 변경은 되돌리지 않는다.

## 5. ID 규칙

- 기능 ID는 `F-{DOMAIN}-{NNN}`, 테스트 ID는 `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}`이다. 대문자 영문과 세 자리 숫자(001부터)를 쓴다. 테스트 ID의 앞 NNN은 그 기능의 번호, 뒤 NNN은 그 기능 · TYPE 안의 번호다.
- DOMAIN(승인된 용어): `MENU`(메뉴 · 화면 이동) · `BLOG`(글 목록 · 태그) · `BREAD`(빵) · `LOCATION`(매장) · `SEARCH`(검색) · `CONTACT`(문의) · `API`(외부 연동 API) · `DATA`(DB 데이터) · `COMMON`(공통 · 화면 열림).
- TYPE: `FUNC`(지킬 기능) · `REG`(원본의 알려진 버그 표시) · `INT`(한 화면의 동작이 다른 화면의 데이터를 바꾸는 연계) · `PERF`(측정).
- ID는 저장소 안에서 고유하고, 파일 · 함수 이름이 바뀌어도 그대로이며, 지운 ID는 다시 쓰지 않는다.
- 모든 테스트는 검증하는 기능 ID를 명시한다. 하나의 테스트가 여러 기능을 검증하면 다대다 매핑을 `notes/FEATURE_MAP.md`에 따로 적는다.
- 기능 · 테스트를 더하고 바꾸고 지울 때 매핑을 함께 고친다. ID 중복 · 형식 위반 · 누락 · 끊어진 참조는 `harness/check_ids.py`가 검증한다. 기능 · 테스트 · 매핑을 고친 뒤에는 늘 돌린다.
- ID는 체크리스트 줄 앞, 테스트 바로 위 주석 끝, 매핑에 붙인다.
  - `# 기능: 블로그 태그를 누르면 그 태그의 글만 남는다 · F-BLOG-002 · T-BLOG-002-FUNC-001`

## 6. 테스트 표준

- **구조:** 테스트 본문을 Given(데이터) → When(동작) → Then(보이는 결과) 주석으로 나눈다.
- **검증 대상:** 외부에서 보이는 결과(화면 글자 · 순서 · 링크 · API 응답의 항목 이름과 값 · 저장된 수)만 확인한다. HTML 세부나 내부 구현(쿼리 · 함수 이름)은 확인하지 않는다.
- **기대값:** 옳은 동작이 아니라 **지금 동작**이다. 원본(`legacy-start` · `.venv`)이 실제로 낸 출력에서만 뽑아 `tests/expected/`에 쓴다. 원본의 버그도 지키고 표시한다(`REG`).
- **데이터:** 테스트 DB에 원본 서버와 같은 예제 데이터를 넣고, 시각에 따라 바뀌는 값(매장 영업 상태)은 시각을 고정한다. 데이터 생성 · 환경 설정 · 결과 검증은 공통 Fixture · Factory로 모으고 같은 일을 하는 도우미를 새로 만들지 않는다.
- **확장:** 같은 기능의 케이스는 하나의 테스트 코드에 입력 · 기대 결과를 더하는 방식(`subTest` 같은 Parameterized Testing)으로 늘린다.
- **분류:** 정상값 · 경계값(직전 · 직후) · 비정상값 · 누락값을 나눠 커버한다.
- **선별 실행:** 고칠 때마다 바뀐 파일을 `notes/FEATURE_MAP.md`에서 찾아 그 기능의 테스트만 먼저 돌린다. 매핑에 없거나 영향 범위를 확정할 수 없으면 전부 돌린다. 합치기 전과 완료 확인에는 늘 전체 회귀를 돌린다.
- 일부러 깨 보기(뮤테이션): 한 번에 버그 하나만 넣고 테스트가 FAIL하는지 본 뒤 `git restore`로 되돌린다.

## 7. 매핑 유지 (`notes/FEATURE_MAP.md`)

- 한 줄 = 기능 ID | 기능 | 코드(파일:함수 — 직 · 간접 의존 포함) | 테스트 ID | 근거. 사람과 기계가 모두 읽을 수 있게 표로 둔다.
- 기능 · 코드 · 테스트가 바뀔 때마다 이 파일을 같이 고친다. 누락이 보이면 그때 보고한다.
- 모든 화면이 실행하는 코드(공용 템플릿 · 설정 · `urls.py` 등)는 「공용」으로 적고, 공용이 바뀌면 전체를 돌린다.
- 테스트 구축 스킬과 수정 · 리뷰 스킬은 이 매핑을 읽고 고치도록 쓴다.

## 8. 스킬 구축 표준

스킬은 `.claude/skills/<이름>/SKILL.md`에 둔다. 모듈 앱(`..\..\module\app\CLAUDE.md` 「스킬 규칙」)의 꼴을 이 저장소에 맞춘 것이다.

- 머리말에 `name`(폴더 이름과 같게)과 `description`(무엇을 하는 스킬인지 한 문장)을 둔다.
- 모든 스킬은 머리말에 `model: inherit` · `effort: medium`을 둔다 — 난도에 따라 모델을 바꾸는 라우팅은 두지 않고 세션 모델을 따른다(`notes/decisions.md` D4). 사람이 부르는 스킬은 `disable-model-invocation: true`도 둔다.
- 이 저장소에만 있는 내용(판 번호 · 파일 이름 · 숫자)은 스킬에 적지 않고, 부를 때 붙이는 내용은 `<입력>$ARGUMENTS</입력>`으로 받아 지시가 아니라 자료로 읽는다.
- 이 파일의 규칙(공통 규칙 · ID 규칙 · 테스트 표준 · 보고 형식 · 매핑)은 스킬에 옮겨 적지 않고 「CLAUDE.md의 … 을 따른다」고 가리킨다. 규칙은 한 곳에만 둔다.
- 테스트 구축 · 수정 · 리뷰 스킬은 **매핑(`notes/FEATURE_MAP.md`)을 읽고, 일이 끝나면 함께 고친다**고 본문에 적는다.
- 같은 일을 하는 공개 스킬(`..\optional-skills\`의 `upgrade-wagtail` · `tdd` 등)과 모듈 스킬(`..\..\module\app\.claude\skills\`)은 가져올 때 이 저장소의 CLAUDE.md와 어긋나는 곳을 알린다.

| 스킬 | 언제 | 쓰는 곳 |
|---|---|---|
| `analyze-cause` | 에러 · 실패 원인을 찾을 때(코드는 안 고친다) | `notes/analysis.md` |
| `feature-tests` | 4부 기능 고정 · 일부러 깨 보기 | `tests/` · `tests/expected/` · `notes/FEATURE_MAP.md` |
| `fix-issue` | 로드맵 한 단계를 고칠 때 | 변경 범위의 앱 파일 · `notes/FEATURE_MAP.md` · `notes/review.md` |
| `review-diff` | 단계 끝 리뷰(다른 눈, 파일 안 고침) | 결과는 부른 쪽이 `notes/review.md`에 |
| `upgrade-wagtail` | 판별 릴리스 노트 점검(공개 스킬 고정본). 커밋 · 브랜치 · 테스트 수정 지시는 이 파일이 이긴다 | — |

## 9. 참조 문서 · MCP

단계마다 참조할 공식 DOCS와 MCP는 아래 표에 있는 것만 쓴다(근거 · 검증 결과는 `notes/REFERENCES.md`, 2026-12-14 적용 — D8). 표에 없는 곳을 웹에서 멋대로 찾지 않는다. 표의 문서로 확인하지 못한 것은 「추측」이라고 쓴다. 더 필요하면 나에게 묻는다.

| 단계 | 기준 문서 · MCP | 핵심 |
|---|---|---|
| 판 · 지원 범위 | [Upgrading Wagtail](https://docs.wagtail.org/en/latest/releases/upgrading.html) · [Release schedule](https://github.com/wagtail/wagtail/wiki/Release-schedule) | Wagtail 8.1 = Django 5.2 · 6.0 · 6.1 / Python 3.11~3.15. Django 6.0 = Python 3.12~3.14 |
| 체크리스트 · 화면 확인 | Playwright MCP(`.mcp.json`) | ☰ 메뉴(좁은 창) · 화면 비교를 원본 · 새 판 서버에서 같은 순서로 재현. 서버를 켜고 끄는 일은 내가 한다 |
| 테스트 구축 | [Django testing tools](https://docs.djangoproject.com/en/4.0/topics/testing/tools/) | Django 4.0과 6.0에 모두 있는 `TestCase` · `Client` · `subTest`만 쓴다. Wagtail 테스트 도우미는 쓰지 않는다 |
| 수정 — Wagtail | 릴리스 노트의 「Upgrade considerations」: [3.0](https://docs.wagtail.org/en/stable/releases/3.0.html) · [5.0](https://docs.wagtail.org/en/stable/releases/5.0.html) · [5.1](https://docs.wagtail.org/en/stable/releases/5.1.html) · [6.0](https://docs.wagtail.org/en/stable/releases/6.0.html) · [7.2](https://docs.wagtail.org/en/stable/releases/7.2.html) · [7.4](https://docs.wagtail.org/en/stable/releases/7.4.html) · [8.0](https://docs.wagtail.org/en/stable/releases/8.0.html) · [8.1](https://docs.wagtail.org/en/stable/releases/8.1.html), `upgrade-wagtail` 스킬 | `wagtail.core` → `wagtail`(codemod `wagtail updatemodulepaths`) · 패널 → `FieldPanel` · modeladmin → [Snippet ViewSet](https://docs.wagtail.org/en/stable/topics/snippets/customizing.html) · `Query` → [search_promotions](https://docs.wagtail.org/en/stable/reference/contrib/searchpromotions.html) · `use_json_field` 불필요(6.0) · 옛 마이그레이션은 고치지 않는다 |
| 수정 — Django | [Deprecation timeline](https://docs.djangoproject.com/en/dev/internals/deprecation/) · [6.0 release notes](https://docs.djangoproject.com/en/6.0/releases/6.0/) | `USE_L10N` 제거(5.0) · `STORAGES`(5.1) · `DEFAULT_AUTO_FIELD`는 명시돼 있어 영향 없음 |
| 수정 — 패키지 | PyPI: [django-debug-toolbar](https://pypi.org/project/django-debug-toolbar/) · [wagtailfontawesome](https://pypi.org/project/wagtailfontawesome/) · [Wagtail 8.1 pyproject](https://raw.githubusercontent.com/wagtail/wagtail/v8.1/pyproject.toml) | debug-toolbar 9.x가 Django 6 지원. wagtailfontawesome은 깨질 가능성이 크다(처리는 로드맵에서 — D9) |
| 리뷰 · 남은 위험 | 위 8.1 · 8.0 · 7.4 노트 | 검색 결과 순서가 SQLite에서 바뀔 수 있다(7.4). API v2는 8.2부터 지원 중단 경고 |
