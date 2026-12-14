"""기능 · 테스트 ID 검사 — 형식 위반 · 중복 · 누락 · 끊어진 참조를 찾는다.

규칙은 CLAUDE.md 「ID 규칙」이다. 표준 라이브러리만 쓰므로 .venv(3.10)와 .venv312 어느 쪽으로도 돈다.

읽는 곳
  notes/FEATURE_CHECKLIST.md  기능을 정의한다 — 줄 맨 앞(목록 기호 뒤 또는 표의 첫 칸)의 F-ID
  tests/**/*.py               테스트를 정의한다 — `# 기능: … · F-… · T-…` 주석
  notes/FEATURE_MAP.md        매핑 — 표의 줄마다 F-ID와 T-ID

검사
  [형식]  F-{DOMAIN}-{NNN} · T-{DOMAIN}-{NNN}-{TYPE}-{NNN}, 승인된 DOMAIN · TYPE
  [중복]  같은 기능 ID가 체크리스트에서 두 번 정의됨, 같은 테스트 ID가 테스트 주석에 두 번
  [누락]  테스트가 없는 기능, 매핑에 없는 기능 · 테스트
  [참조]  테스트 · 매핑이 가리키는 기능 ID가 체크리스트에 없음, 매핑의 테스트 ID가 테스트에 없음,
          테스트 ID의 앞 DOMAIN-NNN이 함께 적힌 기능 ID와 다름

종료 코드: 문제가 없으면 0, 있으면 1. 아직 없는 파일은 「건너뜀」으로 알린다.
"""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKLIST = ROOT / "notes" / "FEATURE_CHECKLIST.md"
MAP = ROOT / "notes" / "FEATURE_MAP.md"
TESTS = ROOT / "tests"

DOMAINS = {"MENU", "BLOG", "BREAD", "LOCATION", "SEARCH", "CONTACT", "API", "DATA", "COMMON"}
TYPES = {"FUNC", "REG", "INT", "PERF"}

ANY_F = re.compile(r"\bF-[A-Za-z]+-\d+\b")
ANY_T = re.compile(r"\bT-[A-Za-z]+-\d+-[A-Za-z]+-\d+\b")
F_OK = re.compile(r"^F-([A-Z]+)-(\d{3})$")
T_OK = re.compile(r"^T-([A-Z]+)-(\d{3})-([A-Z]+)-(\d{3})$")
DEFINE_LINE = re.compile(r"^\s*(?:[-*]\s+(?:[✔？?☐☑★]\s*)*|\|\s*)(F-[A-Za-z]+-\d+)\b")


def format_problems(ids, kind):
    out = []
    for i in sorted(ids):
        m = (F_OK if kind == "F" else T_OK).match(i)
        if not m:
            out.append(f"{i}: 형식 위반(대문자 영문 · 세 자리 숫자)")
            continue
        if m.group(1) not in DOMAINS:
            out.append(f"{i}: 승인되지 않은 DOMAIN {m.group(1)}")
        if kind == "T" and m.group(3) not in TYPES:
            out.append(f"{i}: 승인되지 않은 TYPE {m.group(3)}")
    return out


def feature_of(test_id):
    m = T_OK.match(test_id)
    return f"F-{m.group(1)}-{m.group(2)}" if m else None


def main():
    problems = defaultdict(list)
    skipped = []

    # 기능 정의
    defined = []
    if CHECKLIST.exists():
        for line in CHECKLIST.read_text(encoding="utf-8").splitlines():
            m = DEFINE_LINE.match(line)
            if m:
                defined.append(m.group(1))
    else:
        skipped.append("notes/FEATURE_CHECKLIST.md")
    features = set(defined)
    for i, n in Counter(defined).items():
        if n > 1:
            problems["중복"].append(f"{i}: 체크리스트에서 {n}번 정의됨")

    # 테스트 주석
    test_defs = []  # (test_id, feature_ids, file:line)
    if TESTS.exists():
        for path in sorted(TESTS.rglob("*.py")):
            for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if line.strip().startswith("#") and ANY_T.search(line):
                    where = f"{path.relative_to(ROOT).as_posix()}:{no}"
                    for t in ANY_T.findall(line):
                        test_defs.append((t, ANY_F.findall(line), where))
    else:
        skipped.append("tests/")
    tests = {t for t, _, _ in test_defs}
    for i, n in Counter(t for t, _, _ in test_defs).items():
        if n > 1:
            problems["중복"].append(f"{i}: 테스트 주석에 {n}번")

    # 매핑
    map_pairs = []  # (feature_ids, test_ids, line)
    if MAP.exists():
        for no, line in enumerate(MAP.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("|") and (ANY_F.search(line) or ANY_T.search(line)):
                map_pairs.append((ANY_F.findall(line), ANY_T.findall(line), no))
    else:
        skipped.append("notes/FEATURE_MAP.md")

    # 형식
    all_f = features | {f for _, fs, _ in test_defs for f in fs} | {f for fs, _, _ in map_pairs for f in fs}
    all_t = tests | {t for _, ts, _ in map_pairs for t in ts}
    problems["형식"] += format_problems(all_f, "F") + format_problems(all_t, "T")

    # 참조 · 누락
    tested = set()
    for t, fs, where in test_defs:
        if not fs:
            problems["누락"].append(f"{t} ({where}): 주석에 기능 ID가 없다")
        for f in fs:
            tested.add(f)
            if features and f not in features:
                problems["참조"].append(f"{t} ({where}): 기능 {f}가 체크리스트에 없다")
        if feature_of(t) and fs and feature_of(t) not in fs:
            problems["참조"].append(f"{t} ({where}): 테스트 ID의 기능 {feature_of(t)}가 함께 적힌 {', '.join(fs)}와 다르다")
    if test_defs:
        for f in sorted(features - tested):
            problems["누락"].append(f"{f}: 테스트가 없다")

    mapped_f, mapped_t = set(), set()
    for fs, ts, no in map_pairs:
        mapped_f.update(fs)
        mapped_t.update(ts)
        for f in fs:
            if features and f not in features:
                problems["참조"].append(f"FEATURE_MAP.md:{no}: 기능 {f}가 체크리스트에 없다")
        for t in ts:
            if test_defs and t not in tests:
                problems["참조"].append(f"FEATURE_MAP.md:{no}: 테스트 {t}가 테스트 코드에 없다")
    if map_pairs:
        for f in sorted(features - mapped_f):
            problems["누락"].append(f"{f}: 매핑에 없다")
        for t in sorted(tests - mapped_t):
            problems["누락"].append(f"{t}: 매핑에 없다")

    print(f"[ID] 기능 {len(features)}개 · 테스트 {len(tests)}개 · 매핑 줄 {len(map_pairs)}개")
    if skipped:
        print(f"[ID] 건너뜀(아직 없음): {', '.join(skipped)}")
    bad = 0
    for kind in ("형식", "중복", "누락", "참조"):
        for msg in problems[kind]:
            print(f"[{kind}] {msg}")
            bad += 1
    if bad:
        print(f"[ID] 실패 — 문제 {bad}건")
        return 1
    print("[ID] 통과")
    return 0


if __name__ == "__main__":
    sys.exit(main())
