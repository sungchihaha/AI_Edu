"""빵 · 매장 — F-BREAD-001~003 · F-LOCATION-001~003"""

from django.test import TestCase

from tests import probes as p
from tests.support import load_expected

BREAD = load_expected("bread")
LOCATION = load_expected("location")

# 영업 상태 줄 가운데 원본 버그로 늘 「closed」인 요일 코드(TUE ≠ TUES, THU ≠ THUR)
REG_DAYS = ("TUE", "THU")


class BreadTests(TestCase):
    # 기능: 빵마다 원산지와 종류가 보인다 · F-BREAD-001 · T-BREAD-001-FUNC-001
    def test_origin_and_type(self):
        for url, expected in BREAD["detail"].items():  # Given: 빵 상세 열한 개
            with self.subTest(url=url):
                self.assertEqual(p.bread_detail(self.client, url), expected)  # When · Then

    # 기능: 빵 목록 순서가 그대로다 · F-BREAD-002 · T-BREAD-002-FUNC-001
    def test_list_order(self):
        # Given: 원본 DB / When: /breads/ / Then: 글 · 링크 · 순서가 원본과 같다
        self.assertEqual(p.bread_list(self.client), BREAD["list"])

    # 기능: 빵 목록은 12개씩 쪽으로 나뉜다 — 1쪽 · 넘친 쪽 · 잘못된 쪽 · F-BREAD-003 · T-BREAD-003-FUNC-001
    def test_pagination(self):
        for query, expected in BREAD["pages"].items():
            with self.subTest(query=query):
                self.assertEqual(p.bread_list(self.client, query), expected)


class LocationTests(TestCase):
    # 기능: 매장 목록 순서가 그대로다 · F-LOCATION-001 · T-LOCATION-001-FUNC-001
    def test_list_order(self):
        self.assertEqual(p.location_list(self.client), LOCATION["list"])

    # 기능: 매장 상세에 요일별 영업시간이 보인다 · F-LOCATION-002 · T-LOCATION-002-FUNC-001
    def test_opening_hours(self):
        for url, expected in LOCATION["hours"].items():  # Given: 매장 여섯 개
            with self.subTest(url=url):
                self.assertEqual(p.location_hours(self.client, url), expected)  # When · Then

    def _check_status(self, rows):
        for key, expected in rows:
            day, hm = key.split()
            hour, minute = (int(x) for x in hm.split(":"))
            with self.subTest(at=key):
                # Given: 시각을 고정 / When: Akranes 상세를 연다 / Then: 원본과 같은 문구
                self.assertEqual(p.location_status(self.client, day, hour, minute), expected)

    # 기능: 매장 상세의 영업 상태 문구가 시각에 따라 바뀐다 — 여는 · 닫는 시각 정각과 1분 밖 · F-LOCATION-003 · T-LOCATION-003-FUNC-001
    def test_open_status_by_time(self):
        self._check_status((k, v) for k, v in LOCATION["status"].items() if not k.startswith(REG_DAYS))

    # 기능: 매장 상세의 영업 상태 문구가 시각에 따라 바뀐다 — 원본 버그: 화 · 목은 영업시간 안에도 closed · F-LOCATION-003 · T-LOCATION-003-REG-001
    def test_tuesday_thursday_always_closed(self):
        self._check_status((k, v) for k, v in LOCATION["status"].items() if k.startswith(REG_DAYS))
