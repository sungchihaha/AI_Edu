"""블로그 — F-BLOG-001~003"""

from django.test import TestCase

from tests import probes as p
from tests.support import load_expected

BLOG = load_expected("blog")


class BlogTests(TestCase):
    # 기능: 블로그 글 목록 순서가 그대로다 · F-BLOG-001 · T-BLOG-001-FUNC-001
    def test_post_order(self):
        # Given: 원본 DB 스냅샷 / When: /blog/ 를 연다
        seen = p.blog_posts(self.client)
        # Then: 글 여섯 개의 글 · 링크 · 순서가 원본과 같다
        self.assertEqual(seen, BLOG["posts"])

    # 기능: 블로그 글 목록 순서가 그대로다 — 글마다 상세가 열린다 · F-BLOG-001 · T-BLOG-001-FUNC-002
    def test_post_detail_opens(self):
        for url, status in BLOG["post_status"].items():
            with self.subTest(url=url):
                self.assertEqual(p.status_of(self.client, url), status)

    # 기능: 태그를 누르면 그 태그의 글만 남는다 · F-BLOG-002 · T-BLOG-002-FUNC-001
    def test_tag_filters_posts(self):
        for tag, expected in BLOG["tags"].items():  # Given: 목록에 보이는 태그 여덟 개
            with self.subTest(tag=tag):
                self.assertEqual(p.blog_tag_posts(self.client, tag), expected)  # When · Then

    # 기능: 태그를 누르면 그 태그의 글만 남는다 — 끝 / 없는 태그 링크가 / 있는 주소로 간다 · F-BLOG-002 · T-BLOG-002-FUNC-002
    def test_tag_link_without_slash_redirects(self):
        for tag, expected in BLOG["tag_no_slash"].items():
            with self.subTest(tag=tag):
                self.assertEqual(p.redirect_of(self.client, f"/blog/tags/{tag}"), expected)

    # 기능: 없는 태그를 열면 블로그로 돌아가 안내가 뜬다 · F-BLOG-003 · T-BLOG-003-FUNC-001
    def test_missing_tag_goes_back_with_notice(self):
        for url, expected in BLOG["missing_tag"].items():  # Given: 없는 태그 · 태그 없음
            with self.subTest(url=url):
                # When: 그 주소를 연다 / Then: 같은 곳으로 돌아가고 같은 안내가 뜬다
                self.assertEqual(p.redirect_of(self.client, url), expected["redirect"])
                self.assertEqual(p.blog_missing_tag(self.client, url), expected["notice"])
