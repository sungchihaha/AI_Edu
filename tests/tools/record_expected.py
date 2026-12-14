"""원본(Wagtail 2.16 · .venv)의 실제 출력을 tests/expected/*.json에 한 번 기록한다.

- 기준점 커밋 전 한 번만 돌린다(notes/decisions.md D12). 기준점 뒤로는 돌리지 않는다.
- Wagtail 2.16이 아니면 아무것도 쓰지 않고 실패한다 — 새 판의 출력이 기대값이 되는 것을 막는다.
- 파일 이름이 test로 시작하지 않아 평소 테스트에는 끼지 않는다. 라벨로만 부른다:
  .\.venv\Scripts\python.exe manage.py test tests.tools.record_expected --testrunner tests.runner.SnapshotRunner
"""

import json

import wagtail
from django.test import TestCase

from tests import probes as p
from tests.support import EXPECTED_DIR


def _write(name, data):
    EXPECTED_DIR.mkdir(exist_ok=True)
    with open(EXPECTED_DIR / f"{name}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


class RecordExpected(TestCase):
    def test_record(self):
        self.assertEqual(wagtail.__version__[:4], "2.16", "기대값은 원본(Wagtail 2.16)에서만 기록한다")
        c = self.client

        _write("menu", {
            "links": p.menu_links(c),
            "status": {url: p.status_of(c, url) for _, url in p.menu_links(c)} | {"/about-us/": p.status_of(c, "/about-us/")},
            "mobile": p.mobile_menu(c),
        })
        _write("common", {
            "status": {url: p.status_of(c, url) for url in p.PUBLIC_PAGES},
            "home_title": p.home_title(c),
            "gallery": p.gallery_images(c),
            "sitemap": p.sitemap(c),
        })
        posts = p.blog_posts(c)
        _write("blog", {
            "posts": posts,
            "post_status": {url: p.status_of(c, url) for _, url in posts},
            "tags": {tag: p.blog_tag_posts(c, tag) for tag in p.BLOG_TAGS},
            "tag_no_slash": {tag: p.redirect_of(c, f"/blog/tags/{tag}") for tag in p.BLOG_TAGS},
            "missing_tag": {
                url: {"redirect": p.redirect_of(c, url), "notice": p.blog_missing_tag(c, url)}
                for url in ["/blog/tags/nonexist/", "/blog/tags/"]
            },
        })
        breads = p.bread_list(c)
        _write("bread", {
            "list": breads,
            "pages": {q: p.bread_list(c, q) for q in ["?page=1", "?page=2", "?page=abc"]},
            "detail": {url: p.bread_detail(c, url) for _, url in breads},
        })
        locations = p.location_list(c)
        _write("location", {
            "list": locations,
            "hours": {url: p.location_hours(c, url) for _, url in locations},
            "status": {f"{d} {h:02d}:{m:02d}": p.location_status(c, d, h, m) for d, h, m in p.STATUS_TIMES},
        })
        _write("search", {
            "results": {q: p.search_results(c, f"?q={q}") for q in p.SEARCH_QUERIES},
            "pages": {q: p.search_results(c, q) for q in ["?q=a&page=2", "?q=a&page=x"]},
            "notice": {q: p.search_notice(c, q) for q in ["", "?q=zzz"]},
        })
        _write("api", {url: p.api_json(c, url) for url in p.API_URLS})
        _write("data", p.data_counts(c))
        # 문의 제출은 데이터 수를 바꾸므로 마지막에 한다(이 테스트의 트랜잭션은 끝나면 되돌려진다)
        _write("contact", {
            "form": p.contact_form(c),
            "valid": p.contact_post(c, p.CONTACT_VALID),
            "invalid": {name: p.contact_post(c, data) for name, data in p.contact_invalid_cases().items()},
        })
