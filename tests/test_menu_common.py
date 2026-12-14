"""메뉴 · 공용 화면 — F-MENU-001 · F-MENU-002 · F-COMMON-001~003"""

from django.test import TestCase

from tests import probes as p
from tests.support import load_expected

MENU = load_expected("menu")
COMMON = load_expected("common")


class MenuTests(TestCase):
    # 기능: 위 메뉴로 모든 화면에 간다 — 글자 · 주소 · 순서 · F-MENU-001 · T-MENU-001-FUNC-001
    def test_menu_links_in_order(self):
        # Given: 원본 DB 스냅샷 / When: 홈을 연다
        seen = p.menu_links(self.client)
        # Then: 메뉴 여섯 개가 원본과 같은 글자 · 주소 · 순서다
        self.assertEqual(seen, MENU["links"])

    # 기능: 위 메뉴로 모든 화면에 간다 — 링크마다 열림 · F-MENU-001 · T-MENU-001-FUNC-002
    def test_menu_targets_open(self):
        for url, status in MENU["status"].items():  # Given: 메뉴 주소 + 없는 주소 /about-us/
            with self.subTest(url=url):
                self.assertEqual(p.status_of(self.client, url), status)  # When · Then

    # 기능: 좁은 창에서 ☰로 메뉴가 열린다 — 단추와 JS가 있다(동작은 사람이 본다) · F-MENU-002 · T-MENU-002-FUNC-001
    def test_mobile_menu_parts(self):
        # Given · When: 홈을 연다
        seen = p.mobile_menu(self.client)
        # Then: ☰ 단추 글과 페이지가 부르는 JS 파일이 원본과 같다
        self.assertEqual(seen, MENU["mobile"])


class CommonTests(TestCase):
    # 기능: 공용 화면이 열린다 · F-COMMON-001 · T-COMMON-001-FUNC-001
    def test_public_pages_open(self):
        for url, status in COMMON["status"].items():
            with self.subTest(url=url):
                self.assertEqual(p.status_of(self.client, url), status)

    # 기능: 공용 화면이 열린다 — 홈 제목 · F-COMMON-001 · T-COMMON-001-FUNC-002
    def test_home_title(self):
        self.assertEqual(p.home_title(self.client), COMMON["home_title"])

    # 기능: 갤러리에 그림 목록이 보인다 · F-COMMON-002 · T-COMMON-002-FUNC-001
    def test_gallery_images(self):
        # Given: 원본 DB의 그림 / When: /gallery/ / Then: 그림 순서가 원본과 같다
        self.assertEqual(p.gallery_images(self.client), COMMON["gallery"])

    # 기능: 사이트맵이 공개 주소를 나열한다 · F-COMMON-003 · T-COMMON-003-FUNC-001
    def test_sitemap(self):
        self.assertEqual(p.sitemap(self.client), COMMON["sitemap"])
