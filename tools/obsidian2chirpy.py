#!/usr/bin/env python3
"""옵시디언 노트를 Chirpy 블로그 글(_posts)로 변환한다.

사용법 (블로그 저장소 루트에서):
    python3 tools/obsidian2chirpy.py            # 변환
    python3 tools/obsidian2chirpy.py --check    # 쓰지 않고 결과만 출력

무엇을 올릴지는 tools/publish.json 에 적힌 노트만 정한다(허용 목록 방식).
볼트 안의 노트는 읽기만 하고 절대 수정하지 않는다.
macOS 기본 python3(3.9)에서 돌도록 표준 라이브러리만 쓴다.
"""
import json
import os
import re
import shutil
import sys
from datetime import datetime
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "tools", "publish.json")
POSTS_DIR = os.path.join(ROOT, "_posts")
THUMB_DIR = os.path.join(ROOT, "assets", "img", "thumbs")
IMG_DIR = os.path.join(ROOT, "assets", "img", "posts")
MARKER = "generated_by: obsidian2chirpy"

# 옵시디언 콜아웃 종류 -> Chirpy prompt 색상. None 이면 상자 없이 제목만 붙인다.
CALLOUT_PROMPT = {
    "abstract": "info", "summary": "info", "tldr": "info",
    "info": "info", "note": "info", "todo": "info",
    "question": "tip", "help": "tip", "faq": "tip",
    "tip": "tip", "hint": "tip", "important": "tip",
    "success": "tip", "check": "tip", "done": "tip",
    "warning": "warning", "caution": "warning", "attention": "warning",
    "danger": "danger", "error": "danger", "bug": "danger",
    "failure": "danger", "fail": "danger", "missing": "danger",
    "example": None, "quote": None, "cite": None,
}
CALLOUT_DEFAULT_TITLE = {
    "abstract": "요약", "info": "정보", "note": "노트", "question": "질문",
    "tip": "팁", "warning": "주의", "danger": "위험", "bug": "버그",
    "example": "예시", "quote": "인용",
}

# 이 제목의 콜아웃은 블로그에서 뺀다 (옵시디언 노트에는 남긴다).
SKIP_CALLOUT_TITLES = {"헷갈렸던 것", "면접 답변"}
# 이 '## 소제목' 과 바로 아래에 이어지는 콜아웃들도 함께 뺀다.
SKIP_SECTION_TITLES = {"면접 답변"}

CALLOUT_START = re.compile(r"^>\s*\[!(\w+)\]([+-]?)\s*(.*)$")
WIKILINK = re.compile(r"(!?)\[\[([^\]|#]+)(#[^\]|]*)?(\|[^\]]*)?\]\]")
NUM_PREFIX = re.compile(r"^[\d][\d.\-]*\.?\s*")


# ---------------------------------------------------------------- 파싱 도우미
def split_front_matter(text):
    """'---' 로 감싼 front matter 와 본문을 나눈다."""
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return lines[1:i], "\n".join(lines[i + 1:])
    return [], text


def parse_front_matter(lines):
    """tags/aliases 처럼 단순한 YAML 만 다룬다. [a, b] 형식과 '- a' 목록 형식 모두 지원."""
    data, key = {}, None
    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            continue
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val.startswith("[") and val.endswith("]"):
                data[key] = [v.strip().strip("'\"") for v in val[1:-1].split(",") if v.strip()]
            elif val:
                data[key] = val.strip("'\"")
            else:
                data[key] = []
            continue
        m = re.match(r"^\s*-\s+(.*)$", line)
        if m and key is not None and isinstance(data.get(key), list):
            data[key].append(m.group(1).strip().strip("'\""))
    return data


def normalize(text):
    # 아이폰에서 만든 노트의 NBSP(줄바꿈 없는 공백)와 공백만 있는 줄을 정리한다.
    text = text.replace("\r\n", "\n").replace(" ", " ")
    return "\n".join("" if not l.strip() else l.rstrip() for l in text.split("\n"))


def strip_md(s):
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = re.sub(r"\*\*([^*]*)\*\*", r"\1", s)
    s = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", s)
    return s.strip()


def kramdown_id(heading):
    """kramdown 자동 id 규칙(ASCII 제목만): 영문 소문자, 공백은 '-'."""
    s = heading.strip().lower()
    s = re.sub(r"[^a-z0-9 \-_]", "", s)
    s = re.sub(r"^[^a-z]+", "", s)
    return s.replace(" ", "-")


# ---------------------------------------------------------------- 변환 단계
def in_code_mask(lines):
    """줄마다 코드 블록 안인지 표시한다. 코드 안의 [[ ]] 나 > 는 건드리지 않기 위해서다."""
    mask, fence = [], None
    for line in lines:
        s = line.lstrip("> ").lstrip() if line.startswith(">") else line.lstrip()
        if fence is None and re.match(r"^(```|~~~)", s):
            fence = s[:3]
            mask.append(True)
        elif fence is not None:
            mask.append(True)
            if s.startswith(fence):
                fence = None
        else:
            mask.append(False)
    return mask


def drop_sections(body):
    lines = body.split("\n")
    mask = in_code_mask(lines)
    out, i = [], 0
    while i < len(lines):
        m = None if mask[i] else re.match(r"^##\s+(.+?)\s*$", lines[i])
        if m and m.group(1) in SKIP_SECTION_TITLES:
            i += 1
            while i < len(lines) and (not lines[i].strip() or lines[i].startswith(">")):
                i += 1
            if out and out[-1].strip():
                out.append("")
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def convert_callouts(body):
    lines = body.split("\n")
    out, i = [], 0
    while i < len(lines):
        m = CALLOUT_START.match(lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        kind, fold, title = m.group(1).lower(), m.group(2), m.group(3).strip()
        title = title or CALLOUT_DEFAULT_TITLE.get(kind, kind.capitalize())
        content = []
        i += 1
        while i < len(lines) and lines[i].startswith(">"):
            content.append(re.sub(r"^> ?", "", lines[i]))
            i += 1
        while content and not content[-1].strip():
            content.pop()

        if title in SKIP_CALLOUT_TITLES:
            # 공부 기록용 칸은 블로그에 올리지 않는다. 앞뒤 빈 줄도 정리한다.
            while out and not out[-1].strip():
                out.pop()
            out.append("")
            continue

        if out and out[-1].strip():
            out.append("")
        if fold:
            # 접힘 콜아웃: 면접 전에 스스로 떠올려 보도록 기본은 닫아 둔다('+' 는 열어 둠).
            prompt = CALLOUT_PROMPT.get(kind) or "info"
            open_attr = " open" if fold == "+" else ""
            out.append('<details class="callout callout-%s" markdown="1"%s>' % (prompt, open_attr))
            out.append("<summary>%s</summary>" % escape(title))
            out.append("")
            out.extend(content)
            out.append("")
            out.append("</details>")
        elif CALLOUT_PROMPT.get(kind, "info") is None:
            # 예시/코드: 상자에 넣으면 코드가 좁아지므로 제목만 굵게 붙인다.
            out.append("**%s**" % title)
            out.append("")
            out.extend(content)
        else:
            out.append("> **%s**" % title)
            out.append(">")
            out.extend(("> " + c) if c else ">" for c in content)
            out.append("{: .prompt-%s }" % CALLOUT_PROMPT.get(kind, "info"))
        out.append("")
    return "\n".join(out)


class LinkIndex:
    """위키링크 대상 -> 블로그 URL. 올리는 노트만 연결하고, 나머지는 글자로 남긴다."""

    def __init__(self):
        self.targets = {}

    def add(self, keys, url, headings):
        for k in keys:
            if k:
                self.targets.setdefault(k.strip().lower(), url)
        for h in headings:
            hid = kramdown_id(h)
            if hid:
                self.targets.setdefault(h.strip().lower(), url + "#" + hid)

    def resolve(self, name):
        name = name.strip()
        for cand in (name, NUM_PREFIX.sub("", name)):
            url = self.targets.get(cand.lower())
            if url:
                return url
        return None


def convert_links(body, index, note_dir, vault, slug, images, missing):
    lines = body.split("\n")
    mask = in_code_mask(lines)

    def repl(m):
        embed, target, anchor, alias = m.groups()
        target = target.strip()
        label = alias[1:].strip() if alias else target
        if embed:  # ![[이미지.png]]
            src = find_file(vault, note_dir, target)
            if src and re.search(r"\.(png|jpe?g|gif|svg|webp)$", target, re.I):
                name = os.path.basename(src)
                images.append((src, os.path.join(IMG_DIR, slug, name)))
                return "![%s](/assets/img/posts/%s/%s)" % (os.path.splitext(name)[0], slug, name)
            missing.append(target)
            return label
        url = index.resolve(target)
        if anchor and url and "#" not in url:
            hid = kramdown_id(anchor[1:])
            url = url + ("#" + hid if hid else "")
        if url:
            return "[%s](%s)" % (label if alias else NUM_PREFIX.sub("", target), url)
        missing.append(target)
        return label if alias else NUM_PREFIX.sub("", target)

    out = []
    for line, code in zip(lines, mask):
        out.append(line if code else WIKILINK.sub(repl, line))
    return "\n".join(out)


def find_file(vault, note_dir, name):
    direct = os.path.join(note_dir, name)
    if os.path.isfile(direct):
        return direct
    for dirpath, _, files in os.walk(vault):
        if ".obsidian" in dirpath:
            continue
        if os.path.basename(name) in files:
            return os.path.join(dirpath, os.path.basename(name))
    return None


def clean_obsidian(body):
    lines = body.split("\n")
    mask = in_code_mask(lines)
    text = "\n".join(
        l if c else re.sub(r"==([^=]+)==", r"<mark>\1</mark>", l) for l, c in zip(lines, mask)
    )
    return re.sub(r"%%.*?%%", "", text, flags=re.S)  # 옵시디언 주석 제거


# ---------------------------------------------------------------- 썸네일
def wrap(text, width):
    lines, cur = [], ""
    for word in text.split(" "):
        test = (cur + " " + word).strip()
        if len(test) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines[:3]


def make_thumbnail(path, title, categories):
    """1200x630(1.91:1) 카드 이미지. 홈 화면 목록과 링크 공유 미리보기에 쓰인다."""
    label = " · ".join(categories)
    rows = wrap(title, 14)
    # 홈 카드는 이미지 가운데를 잘라 보여 주므로 글자를 가운데 정렬한다.
    y0 = 345 - (len(rows) - 1) * 44
    tspans = "".join(
        '<text x="600" y="%d" class="t">%s</text>' % (y0 + i * 88, escape(r)) for i, r in enumerate(rows)
    )
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#14261d"/><stop offset="1" stop-color="#0b1510"/></linearGradient></defs>
<style>.t{text-anchor:middle;font:700 68px Pretendard,'Apple SD Gothic Neo','Noto Sans KR',sans-serif;fill:#f2f5f3}
.c{text-anchor:middle;font:500 34px Pretendard,'Apple SD Gothic Neo','Noto Sans KR',sans-serif;fill:#7fc89a}
.f{text-anchor:middle;font:500 28px Pretendard,'Apple SD Gothic Neo','Noto Sans KR',sans-serif;fill:#8a9a90}</style>
<rect width="1200" height="630" fill="url(#g)"/>
<rect x="568" y="76" width="64" height="6" rx="3" fill="#7fc89a"/>
<text x="600" y="140" class="c">%s</text>%s
<text x="600" y="560" class="f">Reverie Craft Lab</text>
</svg>
""" % (escape(label), tspans)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)


# ---------------------------------------------------------------- 본체
def yaml_list(items):
    return "[" + ", ".join(json.dumps(x, ensure_ascii=False) for x in items) + "]"


def categories_for(note, rules, override):
    if override:
        return override
    for rule in rules:
        if note.startswith(rule["folder"].rstrip("/") + "/"):
            return rule["categories"]
    sys.exit("카테고리 규칙이 없는 노트입니다: %s (publish.json 의 categories 에 폴더를 추가하세요)" % note)


def main():
    check = "--check" in sys.argv
    with open(CONFIG, encoding="utf-8") as f:
        cfg = json.load(f)
    vault = os.path.expanduser(os.environ.get("OBSIDIAN_VAULT") or cfg["vault"])
    if not os.path.isdir(vault):
        sys.exit("볼트 폴더가 없습니다: %s" % vault)

    entries = [e for e in cfg["posts"] if e.get("publish", True)]
    notes, index = [], LinkIndex()

    # 1단계: 모든 노트를 읽어 링크 대상(파일명, 제목, 별칭, 영문 소제목)을 먼저 모은다.
    for e in entries:
        path = os.path.join(vault, e["note"])
        if not os.path.isfile(path):
            sys.exit("노트를 찾을 수 없습니다: %s" % e["note"])
        with open(path, encoding="utf-8") as f:
            fm_lines, body = split_front_matter(normalize(f.read()))
        fm = parse_front_matter(fm_lines)
        h1 = re.search(r"^#\s+(.+)$", body, re.M)
        h1_title = h1.group(1).strip() if h1 else None
        stem = os.path.splitext(os.path.basename(e["note"]))[0]
        url = "/posts/%s/" % e["slug"]
        headings = re.findall(r"^##\s+([A-Za-z][\w /\-]*)$", body, re.M)
        index.add([stem, NUM_PREFIX.sub("", stem), h1_title] + fm.get("aliases", []), url, headings)
        notes.append((e, path, fm, body, h1_title))

    if not check:
        os.makedirs(POSTS_DIR, exist_ok=True)
        os.makedirs(THUMB_DIR, exist_ok=True)
        # 이 스크립트가 만든 글만 지우고 다시 만든다. 직접 쓴 글은 남는다.
        for name in os.listdir(POSTS_DIR):
            p = os.path.join(POSTS_DIR, name)
            with open(p, encoding="utf-8") as f:
                if MARKER in f.read(2000):
                    os.remove(p)

    # 2단계: 본문 변환 후 _posts 에 쓴다.
    for e, path, fm, body, h1_title in notes:
        slug = e["slug"]
        title = e.get("title") or h1_title or os.path.splitext(os.path.basename(path))[0]
        cats = categories_for(e["note"], cfg["categories"], e.get("categories"))
        date = datetime.strptime(e["date"], "%Y-%m-%d %H:%M")

        if h1_title:  # 제목은 Chirpy 가 그리므로 본문의 첫 '# 제목' 은 뺀다.
            body = re.sub(r"^#\s+.+\n?", "", body, count=1, flags=re.M)
        desc = e.get("description")
        if not desc:
            m = re.search(r"^>\s*\[!(?:abstract|summary|tldr)\][^\n]*\n((?:>.*\n?)+)", body, re.M)
            if m:
                first = [re.sub(r"^> ?", "", l) for l in m.group(1).split("\n") if l.strip(">").strip()]
                desc = strip_md(" ".join(first))[:150]

        images, missing = [], []
        body = clean_obsidian(body)
        body = convert_links(body, index, os.path.dirname(path), vault, slug, images, missing)
        body = drop_sections(body)
        body = convert_callouts(body)
        body = re.sub(r"\n{3,}", "\n\n", body).strip() + "\n"

        tags = [t.lower() for t in fm.get("tags", [])]
        thumb = "/assets/img/thumbs/%s.svg" % slug
        front = [
            "---",
            "title: %s" % json.dumps(title, ensure_ascii=False),
            "date: %s +0900" % date.strftime("%Y-%m-%d %H:%M:%S"),
            "categories: %s" % yaml_list(cats),
            "tags: %s" % yaml_list(tags),
        ]
        if desc:
            front.append("description: %s" % json.dumps(desc, ensure_ascii=False))
        front.append("image:\n  path: %s\n  alt: %s" % (thumb, json.dumps(title, ensure_ascii=False)))
        if "```mermaid" in body:
            front.append("mermaid: true")
        front += ["render_with_liquid: false", MARKER, "---", ""]

        out_name = "%s-%s.md" % (date.strftime("%Y-%m-%d"), slug)
        print("%s  <-  %s" % (out_name, e["note"]))
        if missing:
            print("    연결 안 된 위키링크(글자로 남김): %s" % ", ".join(sorted(set(missing))))
        if check:
            continue
        with open(os.path.join(POSTS_DIR, out_name), "w", encoding="utf-8") as f:
            f.write("\n".join(front) + "\n" + body)
        make_thumbnail(os.path.join(THUMB_DIR, slug + ".svg"), title, cats)
        for src, dst in images:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)

    skipped = [e["note"] for e in cfg["posts"] if not e.get("publish", True)]
    if skipped:
        print("\n발행 보류(publish: false): %s" % ", ".join(skipped))


if __name__ == "__main__":
    main()
