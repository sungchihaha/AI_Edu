"""기능마다 「유저가 하는 일 → 보이는 결과」를 값으로 꺼내는 곳.

기대값 기록(tests/tools/record_expected.py)과 테스트(tests/test_*.py)가 같은 함수를 쓴다.
기록은 원본(Wagtail 2.16 · .venv)에서 한 번만 하고, 테스트는 지금 판의 결과를 그 기록과 견준다.
함수 이름 끝의 주석은 기능 ID다(notes/FEATURE_CHECKLIST.md).
"""

from tests.support import (
    WEEK, frozen_now, image_names, json_of, line_after, lines_containing, links,
    script_srcs, sitemap_locs, text_lines,
)

# 화면 주소 규칙 — 상세 화면 링크만 고른다
BLOG_POST = r"/blog/(?!tags/)[^/]+/"
BREAD = r"/breads/[^/]+/"
LOCATION = r"/locations/[^/]+/"
RESULT = r"/(blog|breads|locations)/(?!tags/)[^/]+/"
MENU = r"/[^/]+/"

PUBLIC_PAGES = ["/", "/about/", "/search/", "/sitemap.xml", "/contact-us/", "/gallery/"]
BLOG_TAGS = ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"]
SEARCH_QUERIES = ["bread", "baking", "the", "a", "iceland", "reykjavik"]  # 뒤 둘은 매장이 걸린다(주소)
# (요일, 시, 분) — 여는 · 닫는 시각 정각과 1분 밖, 요일 코드가 다른 화 · 목
STATUS_TIMES = [
    ("MON", 8, 59), ("MON", 9, 0), ("MON", 12, 0), ("MON", 18, 0), ("MON", 18, 1),
    ("TUE", 12, 0), ("WED", 12, 0), ("THU", 12, 0), ("FRI", 12, 0), ("SAT", 12, 0), ("SUN", 12, 0),
]
STATUS_LOCATION = "/locations/akranes/"
API_URLS = [
    "/api/v2/pages/", "/api/v2/pages/?offset=20", "/api/v2/pages/60/",
    "/api/v2/images/", "/api/v2/images/?offset=20", "/api/v2/documents/",
]
CONTACT_URL = "/contact-us/"
CONTACT_VALID = {
    "subject": "Test subject", "your_name": "Test Name", "your_email": "test@example.com",
    "purpose": "Question", "body": "Test message",
}


# --- MENU ---------------------------------------------------------------

def menu_links(client):  # F-MENU-001
    return links(client.get("/"), MENU)


def status_of(client, url):  # F-MENU-001 · F-COMMON-001
    return client.get(url).status_code


def mobile_menu(client):  # F-MENU-002 — ☰ 단추 글과 페이지가 부르는 JS 파일 이름
    response = client.get("/")
    return {
        "toggle": "Toggle navigation" in text_lines(response),
        "scripts": [src.rsplit("/", 1)[-1] for src in script_srcs(response)],
    }


# --- COMMON -------------------------------------------------------------

def home_title(client):  # F-COMMON-001
    return lines_containing(text_lines(client.get("/")), "Welcome to the Wagtail Bakery")


def gallery_images(client):  # F-COMMON-002
    return image_names(client.get("/gallery/"))


def sitemap(client):  # F-COMMON-003
    return sitemap_locs(client.get("/sitemap.xml"))


# --- BLOG ---------------------------------------------------------------

def blog_posts(client):  # F-BLOG-001
    return links(client.get("/blog/"), BLOG_POST)


def blog_tag_posts(client, tag):  # F-BLOG-002
    return links(client.get(f"/blog/tags/{tag}/"), BLOG_POST)


def redirect_of(client, url):  # F-BLOG-002 · F-BLOG-003
    response = client.get(url)
    return [response.status_code, response.get("Location")]


def blog_missing_tag(client, url):  # F-BLOG-003 — 돌아간 화면의 안내 글
    response = client.get(url, follow=True)
    return lines_containing(text_lines(response), "There are no blog posts")


# --- BREAD --------------------------------------------------------------

def bread_list(client, query=""):  # F-BREAD-002 · F-BREAD-003
    return links(client.get(f"/breads/{query}"), BREAD)


def bread_detail(client, url):  # F-BREAD-001
    lines = text_lines(client.get(url))
    return {"origin": line_after(lines, "Origin"), "type": line_after(lines, "Type")}


# --- LOCATION -----------------------------------------------------------

def location_list(client):  # F-LOCATION-001
    return links(client.get("/locations/"), LOCATION)


def location_hours(client, url):  # F-LOCATION-002
    lines = text_lines(client.get(url))
    return [l for l in lines if l.split(":", 1)[0] in {"MON", "TUES", "WED", "THUR", "FRI", "SAT", "SUN"}]


def location_status(client, day, hour, minute):  # F-LOCATION-003
    with frozen_now(2026, 12, WEEK[day], hour, minute):
        lines = text_lines(client.get(STATUS_LOCATION))
    return lines_containing(lines, "currently")


# --- SEARCH -------------------------------------------------------------

def search_results(client, query):  # F-SEARCH-001 · F-SEARCH-003
    return links(client.get(f"/search/{query}"), RESULT)


def search_notice(client, query):  # F-SEARCH-002
    lines = text_lines(client.get(f"/search/{query}"))
    return lines_containing(lines, "search for anything") + lines_containing(lines, "No results")


# --- CONTACT ------------------------------------------------------------

def contact_form(client):  # F-CONTACT-001 — 칸 이름(라벨)과 목적 선택지
    lines = text_lines(client.get(CONTACT_URL))
    return {
        "labels": [l for l in lines if l in {"Subject", "Your Name", "Your Email", "Purpose", "Body"}],
        "purposes": [l for l in lines if l in {"Comment", "Question", "Feedback"}],
    }


def submission_count():  # F-CONTACT-002 · F-DATA-001
    from wagtail.contrib.forms.models import FormSubmission
    return FormSubmission.objects.count()


def contact_post(client, data):  # F-CONTACT-002 · F-CONTACT-003
    before = submission_count()
    response = client.post(CONTACT_URL, data)
    lines = text_lines(response)
    return {
        "status": response.status_code,
        "added": submission_count() - before,
        "thanks": lines_containing(lines, "Thanks"),
        "errors": [l for l in lines if "This field is required" in l or "Enter a valid" in l],
    }


def contact_invalid_cases():  # F-CONTACT-003 — 필수 칸을 하나씩 비우기 + 이메일 형식
    cases = {f"blank_{k}": {**CONTACT_VALID, k: ""} for k in CONTACT_VALID}
    cases["bad_email"] = {**CONTACT_VALID, "your_email": "not-an-email"}
    return cases


# --- API · DATA ---------------------------------------------------------

def api_json(client, url):  # F-API-001 · F-API-002
    return json_of(client.get(url))


def data_counts(client):  # F-DATA-001
    return {
        "pages": json_of(client.get("/api/v2/pages/"))["meta"]["total_count"],
        "images": json_of(client.get("/api/v2/images/"))["meta"]["total_count"],
        "submissions": submission_count(),
    }
