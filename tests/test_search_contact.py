"""검색 · 문의 — F-SEARCH-001~003 · F-CONTACT-001~003"""

from django.test import TestCase

from tests import probes as p
from tests.support import load_expected

SEARCH = load_expected("search")
CONTACT = load_expected("contact")


class SearchTests(TestCase):
    # 기능: 검색하면 맞는 글 · 빵 · 매장이 나온다 · F-SEARCH-001 · T-SEARCH-001-FUNC-001
    def test_results(self):
        for query, expected in SEARCH["results"].items():  # Given: 검색어 넷
            with self.subTest(q=query):
                self.assertEqual(p.search_results(self.client, f"?q={query}"), expected)  # When · Then

    # 기능: 검색어가 없거나 맞는 것이 없으면 안내가 뜬다 · F-SEARCH-002 · T-SEARCH-002-FUNC-001
    def test_notice(self):
        for query, expected in SEARCH["notice"].items():
            with self.subTest(query=query or "(없음)"):
                self.assertEqual(p.search_notice(self.client, query), expected)

    # 기능: 검색 결과는 10개씩 쪽으로 나뉜다 — 넘친 쪽 · 잘못된 쪽 · F-SEARCH-003 · T-SEARCH-003-FUNC-001
    def test_pagination(self):
        for query, expected in SEARCH["pages"].items():
            with self.subTest(query=query):
                self.assertEqual(p.search_results(self.client, query), expected)


class ContactTests(TestCase):
    # 기능: 문의 폼에 입력 칸과 목적 선택지가 보인다 · F-CONTACT-001 · T-CONTACT-001-FUNC-001
    def test_form_fields(self):
        self.assertEqual(p.contact_form(self.client), CONTACT["form"])

    # 기능: 문의를 보내면 감사 화면이 뜨고 문의 1건이 저장된다 · F-CONTACT-002 · T-CONTACT-002-INT-001
    def test_submit_saves_and_thanks(self):
        # Given: 모든 칸을 채운 값 / When: 보낸다
        seen = p.contact_post(self.client, p.CONTACT_VALID)
        # Then: 감사 문구가 뜨고 제출이 1건 늘어난다
        self.assertEqual(seen, CONTACT["valid"])

    # 기능: 필수 칸을 비우면 저장되지 않고 폼이 다시 뜬다 · F-CONTACT-003 · T-CONTACT-003-FUNC-001
    def test_invalid_not_saved(self):
        cases = p.contact_invalid_cases()
        for name, expected in CONTACT["invalid"].items():  # Given: 칸 하나씩 비우기 · 이메일 형식 틀림
            with self.subTest(case=name):
                seen = p.contact_post(self.client, cases[name])  # When
                self.assertEqual((seen["status"], seen["added"], seen["thanks"]),
                                 (expected["status"], expected["added"], expected["thanks"]))  # Then

    # 기능: 필수 칸을 비우면 저장되지 않고 폼이 다시 뜬다 — 원본 버그: 오류 문구는 제목 칸만 보인다 · F-CONTACT-003 · T-CONTACT-003-REG-001
    def test_only_subject_error_shown(self):
        cases = p.contact_invalid_cases()
        for name, expected in CONTACT["invalid"].items():
            with self.subTest(case=name):
                self.assertEqual(p.contact_post(self.client, cases[name])["errors"], expected["errors"])
