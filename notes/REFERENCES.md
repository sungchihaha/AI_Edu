# 참조 문서 · MCP 추천 — 단계마다 무엇을 기준으로 삼나

**결론:** 기준 문서는 Wagtail 공식 문서(지원 표 · 릴리스 노트 3.0 / 5.0 / 5.1 / 6.0 / 7.2 / 7.4 / 8.0 / 8.1)와 Django deprecation timeline이면 충분하다. MCP는 **Playwright 하나만 권한다**(☰ 메뉴 · 화면 비교를 사람 대신 재현). 적용 여부는 내가 읽고 정한다.

조사일 2026-12-14. 「확인함」은 아래 URL에서 직접 읽은 것, 「확인 못함」은 아직 추측이다.

## 1. 추측 줄 검증 결과 (`notes/gap.md` · `notes/problems.md`)

| 줄 | 판정 | 공식 문서가 말하는 것 | URL |
|---|---|---|---|
| 목표 판 | 확인함 | Wagtail 8.1(2026-11-02, 지금 8.1.1) = Django 5.2 · 6.0 · 6.1 / Python 3.11~3.15. 보안 지원 2027-05-04까지. 그 사이 LTS: 4.1 · 5.2 · 6.3 · 7.0 · 7.4 | [upgrading](https://docs.wagtail.org/en/latest/releases/upgrading.html) · [Release-schedule](https://github.com/wagtail/wagtail/wiki/Release-schedule) |
| Django 6.0 | 확인함 | Python 3.12 · 3.13 · 3.14 지원. 3.10 · 3.11의 마지막은 Django 5.2 | [6.0 release notes](https://docs.djangoproject.com/en/6.0/releases/6.0/) |
| G7 · P2 `wagtail.core` | 확인함 | 3.0에서 `wagtail`로 이름이 바뀌고 5.0에서 옛 이름이 없어졌다. codemod `wagtail updatemodulepaths`(`--list` · `--diff`로 먼저 본다) | [3.0](https://docs.wagtail.org/en/stable/releases/3.0.html) · [5.0](https://docs.wagtail.org/en/stable/releases/5.0.html) |
| G8 · P3 패널 | 확인함 | `edit_handlers` → `panels`(3.0), `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel` → `FieldPanel`(3.0 대체, 5.0 제거) | 위 3.0 · 5.0 |
| G9 · P4 StreamField | 확인함(일부) | `use_json_field`는 3.0 도입, 5.0 필수(5.0 전 마이그레이션은 예외), 6.0부터 불필요. **기존 텍스트 데이터가 어떻게 바뀌는지는 문서에 없다 → 올리기 전후 API 응답 비교로 확인해야 한다** | 위 3.0 · 5.0 · [6.0](https://docs.wagtail.org/en/stable/releases/6.0.html) |
| G10 · P5 modeladmin | 확인함 | 5.1 지원 중단, 6.0 제거. 권장 대체는 snippets — `SnippetViewSet` · `SnippetViewSetGroup`을 `register_snippet`으로 등록(D2와 맞다) | [5.1](https://docs.wagtail.org/en/stable/releases/5.1.html) · [snippets customizing](https://docs.wagtail.org/en/stable/topics/snippets/customizing.html) |
| G12 · P6 검색 `Query` | 확인함 | 5.0에서 `wagtail.contrib.search_promotions`로 옮겨지고 6.0에서 `wagtail.search`에서 빠졌다. 그 앱을 `INSTALLED_APPS`에 두고 import를 바꾼다. DB 백엔드는 그대로이나 7.2부터 내부가 Modelsearch이고 7.4에서 **SQLite 검색 결과 순위가 생겼다 → 검색 결과 순서가 원본과 다를 수 있다** | [search promotions](https://docs.wagtail.org/en/stable/reference/contrib/searchpromotions.html) · [7.2](https://docs.wagtail.org/en/stable/releases/7.2.html) · [7.4](https://docs.wagtail.org/en/stable/releases/7.4.html) |
| G13 · P7 `USE_L10N` | 확인함 | Django 5.0에서 제거. 함께: `USE_TZ` 기본 True, pytz 제거. 5.1에서 `DEFAULT_FILE_STORAGE` · `STATICFILES_STORAGE` → `STORAGES`. 6.0에서 `DEFAULT_AUTO_FIELD` 기본이 BigAutoField(이 저장소는 `AutoField`를 명시해 영향 없음) | [deprecation timeline](https://docs.djangoproject.com/en/dev/internals/deprecation/) |
| G4 · G20 wagtailfontawesome | **확인함 — 깨진다고 보는 것이 맞다** | 마지막 판 1.2.1(2020). 소스가 `pkg_resources`(Python 3.12 venv엔 setuptools가 기본으로 없다)와 `wagtail.core`를 쓴다. 8.1에서의 실제 동작은 확인 못함 | [PyPI](https://pypi.org/project/wagtailfontawesome/) · [Python 3.12 What's New](https://docs.python.org/3/whatsnew/3.12.html) |
| G5 debug-toolbar | 확인함 | 9.0.0(2026-12-07)이 Django 5.2 · 6.0 · 6.1 지원 | [PyPI](https://pypi.org/project/django-debug-toolbar/) |
| G1 Pillow | 확인함(일부) | Wagtail 8.1은 `Pillow>=9.1.0`. Python 3.12 휠은 Pillow 10.0부터로 보인다 | [8.1 pyproject](https://raw.githubusercontent.com/wagtail/wagtail/v8.1/pyproject.toml) |
| API v2 | 확인함 | 8.1에서 「변경 없이 지원」. **8.2부터 지원 중단 경고, 9.0에서 제거 예정**(별도 패키지로). 2.16~8.1 사이 응답 구조 변경 언급은 못 찾음 → 응답 비교로 확인 | [8.1](https://docs.wagtail.org/en/stable/releases/8.1.html) · [8.0](https://docs.wagtail.org/en/stable/releases/8.0.html) |

## 2. 단계별 참고 문서 · MCP

**체크리스트 설계 (`FEATURE_CHECKLIST.md`):** 위 1절의 API v2 · 검색 줄, Playwright MCP
- API v2 · 검색 순서는 새 판에서 바뀔 수 있다고 문서가 말하는 곳이다. 체크리스트에 응답 항목과 순서를 기능으로 따로 적어야 한다.
- Playwright로 ☰ 메뉴 · 영업 상태 문구 같은 ？ 줄을 사람 없이 재현해 ✔로 바꿀 수 있다.

**테스트 구축 기준 · 실제 테스트:** [Django testing tools](https://docs.djangoproject.com/en/4.0/topics/testing/tools/) · [Wagtail testing](https://docs.wagtail.org/en/stable/advanced_topics/testing.html)
- 원본은 Django 4.0에서 테스트를 만들고 6.0에서도 같은 코드로 돌아야 한다. 두 판에 모두 있는 `TestCase` · `Client` · `subTest`만 쓰는 기준이 여기서 나온다.
- Wagtail 테스트 도우미(`WagtailPageTestCase` 등)는 판마다 다르니 쓰지 않는 쪽이 안전하다(추측 — 판별 차이는 확인 안 함).

**기능–코드–테스트 매핑:** 별도 문서 불필요
- 근거는 이 저장소의 코드다. 외부 문서가 결정하는 것이 없다.

**하네스 · 검증 기준 (`CONTRACT.md`):** [upgrading](https://docs.wagtail.org/en/latest/releases/upgrading.html) · [Claude Code permissions](https://docs.claude.com/en/docs/claude-code/iam)
- 완료 조건의 판 번호와 「한 번에 올릴 수 있나」는 지원 표가 정한다(2.16 → 8.1은 Python · Django가 겹치지 않아 새 가상환경 필요).
- 권한 규칙이 무엇을 막고 못 막는지는 Claude Code 권한 문서가 기준이다.

**단계별 수정 워크플로우 (`ROADMAP.md` · 수정):** 릴리스 노트 3.0 · 5.0 · 5.1 · 6.0 · 7.2 · 7.4 · 8.0 · 8.1의 「Upgrade considerations」, Django deprecation timeline, `upgrade-wagtail` 스킬
- 한 번에 올려도 고칠 목록은 판별 「Upgrade considerations」의 합이다. 이 여덟 판이 이 저장소 코드에 걸리는 판이다(나머지 판은 걸리는 줄이 없을 것 — 추측).
- `upgrade-wagtail` 스킬이 같은 노트를 판마다 점검하는 절차를 준다.

**코드 리뷰:** 위 릴리스 노트 + [Wagtail 8.1 지원 중단 목록](https://docs.wagtail.org/en/stable/releases/8.1.html)
- 「고친 방법이 공식 권장과 같나」와 「새 지원 중단 경고를 남겼나」를 보는 기준이다. 특히 API v2는 8.2에서 경고가 나니 리뷰에서 남은 위험으로 적는다.

## 3. MCP 후보

| MCP | 권함 | 까닭 | 설치 (사용자가 적용을 지시하면) |
|---|---|---|---|
| Playwright | 권함 | ☰ 메뉴(좁은 창) · 화면 비교를 원본 · 새 판 서버에서 같은 순서로 재현한다. 「화면이 원본과 같다」 확인에 쓴다 | `claude mcp add playwright npx @playwright/mcp@latest` ([repo](https://github.com/microsoft/playwright-mcp)) |
| Context7 | 보류 | 최신 문서 조회는 되지만 API 키가 필요하고, 위 URL 목록으로 이미 충분하다. 탐색할수록 판단이 흔들린다 | [repo](https://github.com/upstash/context7) |
| Wagtail · Django 전용 | 권하지 않음 | 공식 MCP가 없다. PyPI `wagtail-mcp`는 스스로 「실험용 시제품」이라고 한다 | — |
| Claude in Chrome(이미 연결됨) | 대안 | 설치 없이 브라우저 확인이 된다. 다만 내 브라우저 탭을 쓴다 | — |

## 4. 계획에 영향을 주는 새 사실

1. **wagtailfontawesome은 남길 수 없을 가능성이 크다** — D3(JS는 둔다)와 별개로, 아이콘을 어떻게 지킬지(글꼴 CSS를 직접 두기 · 패키지 제거)를 정해야 한다.
2. **검색 결과 순서가 바뀔 수 있다** — 7.4의 SQLite 순위. 원본 순서를 기대값으로 고정하면 올린 뒤 실패할 수 있다(그때 「원본을 재현할지, 기대값을 바꿀지」는 내가 정한다).
3. **`search_promotions` 앱 등록과 마이그레이션이 필요하다** — 실제 DB 올리기 단계에 들어간다.
4. **API v2는 8.1까지만 조용하다** — 완료 조건에는 걸리지 않지만 남은 위험이다.
