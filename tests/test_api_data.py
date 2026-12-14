"""외부 연동 API · 데이터 — F-API-001 · F-API-002 · F-DATA-001"""

from django.test import TestCase

from tests import probes as p
from tests.support import load_expected

API = load_expected("api")
DATA = load_expected("data")


class ApiTests(TestCase):
    def _check(self, prefix):
        for url, expected in API.items():
            if url.startswith(prefix):
                with self.subTest(url=url):
                    # Given: 원본 DB / When: API를 부른다 / Then: JSON 전체(항목 이름과 값)가 원본과 같다
                    self.assertEqual(p.api_json(self.client, url), expected)

    # 기능: /api/v2/pages/ 의 항목 이름과 값이 그대로다 · F-API-001 · T-API-001-FUNC-001
    def test_pages(self):
        self._check("/api/v2/pages/")

    # 기능: /api/v2/images/ · /api/v2/documents/ 의 응답이 그대로다 · F-API-002 · T-API-002-FUNC-001
    def test_images_and_documents(self):
        self._check("/api/v2/images/")
        self._check("/api/v2/documents/")


class DataTests(TestCase):
    # 기능: 페이지 30 · 이미지 37개가 그대로다 · F-DATA-001 · T-DATA-001-FUNC-001
    def test_counts(self):
        self.assertEqual(p.data_counts(self.client), DATA)
