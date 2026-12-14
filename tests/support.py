"""기능 중심 테스트의 공통 도우미 — 유저가 보는 글 · 순서 · 링크만 꺼낸다.

테스트(tests/test_*.py)와 기대값 기록(tests/tools/record_expected.py)이 같은 함수로 값을 꺼낸다.
HTML의 세부(클래스 · 속성)에 기대지 않고, 보이는 글과 링크 주소만 본다.
"""

import json
import re
from datetime import datetime as _datetime
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

EXPECTED_DIR = Path(__file__).resolve().parent / "expected"

BLOCK_TAGS = {
    "address", "article", "aside", "blockquote", "br", "dd", "div", "dl", "dt", "footer",
    "form", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "li", "main", "nav", "ol",
    "option", "p", "section", "table", "td", "th", "time", "tr", "ul", "label", "button",
}
SKIP_TAGS = {"script", "style", "noscript", "template"}


class _Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines, self._buf = [], []
        self.links, self._link = [], None
        self.images, self.scripts = [], []
        self._skip = 0

    def _flush(self):
        text = " ".join("".join(self._buf).split())
        if text:
            self.lines.append(text)
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP_TAGS:
            self._skip += 1
            if tag == "script" and a.get("src"):
                self.scripts.append(a["src"])
            return
        if tag in BLOCK_TAGS:
            self._flush()
        if tag == "a":
            self._link = [a.get("href") or "", []]
        elif tag == "img" and a.get("src"):
            self.images.append(a["src"])

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self._skip = max(0, self._skip - 1)
            return
        if tag in BLOCK_TAGS:
            self._flush()
        if tag == "a" and self._link is not None:
            href, parts = self._link
            self.links.append((" ".join("".join(parts).split()), href))
            self._link = None

    def handle_data(self, data):
        if self._skip:
            return
        self._buf.append(data)
        if self._link is not None:
            self._link[1].append(data)

    def close(self):
        super().close()
        self._flush()


def parse(html):
    page = _Page()
    page.feed(html)
    page.close()
    return page


def html_of(response):
    return response.content.decode(response.charset or "utf-8")


def text_lines(response):
    """화면에 보이는 글을 블록 단위 줄 목록으로."""
    return parse(html_of(response)).lines


def links(response, pattern):
    """보이는 글이 있는 링크 중 주소가 pattern(정규식)에 맞는 것 — (글, 주소), 순서대로, 같은 주소는 한 번."""
    seen, out = set(), []
    for text, href in parse(html_of(response)).links:
        if text and re.fullmatch(pattern, href) and href not in seen:
            seen.add(href)
            out.append([text, href])
    return out


def line_after(lines, label):
    """label과 같은 줄 바로 다음 줄(예: 'Origin' 다음의 값). 없으면 None."""
    for i, line in enumerate(lines):
        if line == label and i + 1 < len(lines):
            return lines[i + 1]
    return None


def lines_containing(lines, needle):
    return [line for line in lines if needle in line]


def image_names(response):
    """보이는 그림의 원본 이름(파일 이름의 첫 '.' 앞) 목록, 순서대로."""
    return [src.rsplit("/", 1)[-1].split(".", 1)[0] for src in parse(html_of(response)).images
            if "/media/" in src]


def script_srcs(response):
    return parse(html_of(response)).scripts


def sitemap_locs(response):
    return re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", html_of(response))


def json_of(response):
    return json.loads(html_of(response))


def load_expected(name):
    with open(EXPECTED_DIR / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def frozen_now(year, month, day, hour, minute):
    """서버의 현재 시각(datetime.now)을 고정한다 — 매장 영업 상태(locations.models)용."""
    fixed = _datetime(year, month, day, hour, minute)

    class _Fixed(_datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed

    return mock.patch("bakerydemo.locations.models.datetime", _Fixed)


# 시각 고정에 쓰는 날짜: 2026-12-14(월) 기준 한 주
WEEK = {"MON": 14, "TUE": 15, "WED": 16, "THU": 17, "FRI": 18, "SAT": 19, "SUN": 20}
