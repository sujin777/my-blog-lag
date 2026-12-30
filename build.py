"""Zero-dependency static site generator & AI exporter for My Idea Lab."""

from __future__ import annotations

import csv
import html
import json
import re
import shutil
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
POSTS_DIR = ROOT / "posts"
DIST_DIR = ROOT / "dist"
DOCS_DIR = ROOT / "docs"
EXPORTS_DIR = ROOT / "exports"

SITE_TITLE = "AI 아이디어 연구소"
SITE_SUBTITLE = "AI 스킬 · 교육 · 영상 자료를 아이디어 산출 형식으로 기록·분석해 프로그램과 수익화로 연결하는 공개 아카이브"
STATUS_LABELS = {
    "idea": "초기 아이디어",
    "validating": "검증 중",
    "building": "구현 중",
    "shipped": "출시/수익화",
}
STATUS_ORDER = ["idea", "validating", "building", "shipped"]


def parse_scalar(value: str) -> Any:
    raw = value.strip()
    if not raw:
        return ""
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        items = []
        for part in inner.split(","):
            item = part.strip().strip('"').strip("'")
            if item:
                items.append(item)
        return items
    if (raw.startswith('"') and raw.endswith('"')) or (
        raw.startswith("'") and raw.endswith("'")
    ):
        return raw[1:-1]
    if re.fullmatch(r"-?\d+", raw):
        return int(raw)
    return raw


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    normalized = text.replace("\r\n", "\n").lstrip("\ufeff")
    if not normalized.startswith("---\n"):
        return {}, normalized
    end_idx = normalized.find("\n---\n", 4)
    if end_idx == -1:
        return {}, normalized
    raw_meta = normalized[4:end_idx]
    body = normalized[end_idx + 5 :].strip()
    meta: dict[str, Any] = {}
    for line in raw_meta.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        key, value = stripped.split(":", 1)
        meta[key.strip()] = parse_scalar(value)
    return meta, body


def render_inline(text: str) -> str:
    escaped = html.escape(text)
    # Inline code
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    # Links [label](url)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+)\)",
        r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>',
        escaped,
    )
    # Bold & italic
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    return escaped


def markdown_to_html(md: str) -> str:
    lines = md.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    in_code = False
    code_lang = ""
    code_buf: list[str] = []
    list_stack: list[str] = []  # "ul" or "ol"
    in_blockquote = False

    def close_lists() -> None:
        while list_stack:
            tag = list_stack.pop()
            out.append(f"</{tag}>")

    def close_blockquote() -> None:
        nonlocal in_blockquote
        if in_blockquote:
            out.append("</blockquote>")
            in_blockquote = False

    for line in lines:
        stripped = line.strip()

        if in_code:
            if stripped.startswith("```"):
                code_html = html.escape("\n".join(code_buf))
                cls = f' class="language-{html.escape(code_lang)}"' if code_lang else ""
                out.append(f"<pre><code{cls}>{code_html}</code></pre>")
                in_code = False
                code_lang = ""
                code_buf = []
            else:
                code_buf.append(line)
            continue

        if stripped.startswith("```"):
            close_lists()
            close_blockquote()
            in_code = True
            code_lang = stripped[3:].strip()
            code_buf = []
            continue

        if not stripped:
            close_lists()
            close_blockquote()
            continue

        heading_match = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading_match:
            close_lists()
            close_blockquote()
            level = len(heading_match.group(1))
            content = render_inline(heading_match.group(2))
            out.append(f"<h{level}>{content}</h{level}>")
            continue

        if stripped.startswith(">"):
            close_lists()
            if not in_blockquote:
                out.append("<blockquote>")
                in_blockquote = True
            out.append(f"<p>{render_inline(stripped[1:].strip())}</p>")
            continue

        # Checkboxes or unordered list items
        ul_match = re.match(r"^[-*]\s+(.*)$", stripped)
        if ul_match:
            close_blockquote()
            if not list_stack or list_stack[-1] != "ul":
                close_lists()
                out.append("<ul>")
                list_stack.append("ul")
            item_text = ul_match.group(1)
            chk_match = re.match(r"^\[([ xX])\]\s*(.*)$", item_text)
            if chk_match:
                checked = " checked" if chk_match.group(1).lower() == "x" else ""
                out.append(
                    f'<li class="task-item"><input type="checkbox" disabled{checked}> '
                    f"{render_inline(chk_match.group(2))}</li>"
                )
            else:
                out.append(f"<li>{render_inline(item_text)}</li>")
            continue

        ol_match = re.match(r"^\d+\.\s+(.*)$", stripped)
        if ol_match:
            close_blockquote()
            if not list_stack or list_stack[-1] != "ol":
                close_lists()
                out.append("<ol>")
                list_stack.append("ol")
            out.append(f"<li>{render_inline(ol_match.group(1))}</li>")
            continue

        if re.fullmatch(r"[-*_]{3,}", stripped):
            close_lists()
            close_blockquote()
            out.append("<hr>")
            continue

        close_lists()
        close_blockquote()
        out.append(f"<p>{render_inline(stripped)}</p>")

    if in_code:
        out.append(f"<pre><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
    close_lists()
    close_blockquote()
    return "\n".join(out)


def safe_slug(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9가-힣_-]+", "-", value.strip().lower()).strip("-")
    return slug or "misc"


def load_posts() -> list[dict[str, Any]]:
    posts: list[dict[str, Any]] = []
    if not POSTS_DIR.exists():
        return posts
    for path in sorted(POSTS_DIR.glob("*.md"), reverse=True):
        raw = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        tags = meta.get("tags", [])
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",") if t.strip()]
        status = str(meta.get("status", "idea")).strip().lower()
        if status not in STATUS_LABELS:
            status = "idea"
        score_raw = meta.get("idea_score", 3)
        try:
            score = max(1, min(5, int(score_raw)))
        except (TypeError, ValueError):
            score = 3
        post = {
            "slug": path.stem,
            "filename": path.name,
            "title": str(meta.get("title") or path.stem),
            "date": str(meta.get("date") or datetime.now().strftime("%Y-%m-%d")),
            "category": str(meta.get("category") or "기타"),
            "status": status,
            "status_label": STATUS_LABELS[status],
            "monetization": str(meta.get("monetization") or "미정"),
            "source_type": str(meta.get("source_type") or "메모"),
            "source_url": str(meta.get("source_url") or ""),
            "tags": tags,
            "summary": str(meta.get("summary") or ""),
            "idea_score": score,
            "body_md": body,
            "body_html": markdown_to_html(body),
            "url": f"posts/{path.stem}.html",
        }
        posts.append(post)
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


def build_css() -> str:
    return """\
:root {
  --bg: #f6f7f9;
  --surface: #ffffff;
  --surface-alt: #f0f2f6;
  --text: #15181e;
  --muted: #5a6270;
  --border: #dfe3eb;
  --accent: #2563eb;
  --accent-soft: #eff4ff;
  --score: #d97706;
  --status-idea: #4f46e5;
  --status-validating: #0284c7;
  --status-building: #ea580c;
  --status-shipped: #16a34a;
  --shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
}

[data-theme="dark"] {
  --bg: #0f131a;
  --surface: #171c26;
  --surface-alt: #1f2633;
  --text: #e8ecf4;
  --muted: #9aa4b5;
  --border: #2b3446;
  --accent: #60a5fa;
  --accent-soft: #1b2a44;
  --score: #fbbf24;
  --shadow: 0 2px 14px rgba(0, 0, 0, 0.35);
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
}

a {
  color: var(--accent);
  text-decoration: none;
}

a:hover {
  text-decoration: underline;
}

.container {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 20px;
}

.topbar {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 20;
}

.topbar-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  min-height: 60px;
}

.brand {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--text);
  display: flex;
  align-items: center;
  gap: 8px;
}

.brand-dot {
  width: 10px;
  height: 10px;
  border-radius: 999px;
  background: var(--accent);
  display: inline-block;
}

.top-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.btn {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.15s ease, border-color 0.15s ease;
}

.btn:hover {
  background: var(--surface-alt);
  text-decoration: none;
}

.hero {
  padding: 36px 0 20px;
}

.hero h1 {
  margin: 0 0 10px;
  font-size: clamp(1.7rem, 3vw, 2.3rem);
  letter-spacing: -0.02em;
}

.hero p {
  margin: 0;
  color: var(--muted);
  max-width: 720px;
  font-size: 1.02rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
  margin: 22px 0 26px;
}

.stat-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 14px 16px;
  box-shadow: var(--shadow);
}

.stat-label {
  font-size: 0.8rem;
  color: var(--muted);
  margin-bottom: 4px;
}

.stat-value {
  font-size: 1.45rem;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.toolbar {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 16px;
  margin-bottom: 22px;
  box-shadow: var(--shadow);
}

.search-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.search-input {
  flex: 1 1 260px;
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--surface-alt);
  color: var(--text);
  font-size: 0.95rem;
}

.search-input:focus {
  outline: 2px solid var(--accent);
  border-color: transparent;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 8px;
}

.filter-label {
  font-size: 0.8rem;
  color: var(--muted);
  margin-right: 4px;
}

.chip {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--muted);
  padding: 4px 11px;
  border-radius: 999px;
  font-size: 0.82rem;
  cursor: pointer;
}

.chip:hover {
  border-color: var(--accent);
  color: var(--text);
}

.chip.active {
  background: var(--accent);
  border-color: var(--accent);
  color: #ffffff;
  font-weight: 600;
}

.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
  gap: 16px;
  margin-bottom: 36px;
}

.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  box-shadow: var(--shadow);
  transition: transform 0.12s ease, border-color 0.15s ease;
}

.card:hover {
  transform: translateY(-2px);
  border-color: var(--accent);
}

.card-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  font-size: 0.78rem;
  color: var(--muted);
}

.badges {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  align-items: center;
}

.badge {
  display: inline-flex;
  align-items: center;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 0.74rem;
  font-weight: 600;
  background: var(--accent-soft);
  color: var(--accent);
}

.status-idea { background: rgba(79, 70, 229, 0.12); color: var(--status-idea); }
.status-validating { background: rgba(2, 132, 199, 0.12); color: var(--status-validating); }
.status-building { background: rgba(234, 88, 12, 0.12); color: var(--status-building); }
.status-shipped { background: rgba(22, 163, 74, 0.12); color: var(--status-shipped); }

.card h2 {
  margin: 0;
  font-size: 1.08rem;
  line-height: 1.4;
}

.card h2 a {
  color: var(--text);
}

.card h2 a:hover {
  color: var(--accent);
  text-decoration: none;
}

.card-summary {
  margin: 0;
  color: var(--muted);
  font-size: 0.9rem;
  flex: 1;
}

.card-foot {
  border-top: 1px solid var(--border);
  padding-top: 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  font-size: 0.8rem;
  color: var(--muted);
}

.score {
  color: var(--score);
  font-weight: 700;
  white-space: nowrap;
}

.tag-row {
  display: flex;
  gap: 5px;
  flex-wrap: wrap;
}

.tag {
  font-size: 0.74rem;
  color: var(--muted);
  background: var(--surface-alt);
  padding: 2px 7px;
  border-radius: 6px;
}

.sync-panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 18px 20px;
  margin-bottom: 40px;
  box-shadow: var(--shadow);
}

.sync-panel h3 {
  margin: 0 0 8px;
  font-size: 1rem;
}

.sync-panel p {
  margin: 0 0 12px;
  font-size: 0.9rem;
  color: var(--muted);
}

.sync-links {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.article-wrap {
  max-width: 780px;
  margin: 28px auto 60px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: clamp(22px, 4vw, 40px);
  box-shadow: var(--shadow);
}

.article-meta {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  align-items: center;
  margin-bottom: 12px;
  font-size: 0.84rem;
  color: var(--muted);
}

.article-wrap h1 {
  margin: 0 0 10px;
  font-size: clamp(1.5rem, 3vw, 2rem);
  line-height: 1.3;
}

.article-summary {
  margin: 0 0 18px;
  color: var(--muted);
  font-size: 1.02rem;
}

.info-box {
  background: var(--surface-alt);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 12px 16px;
  margin-bottom: 24px;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 8px 16px;
  font-size: 0.86rem;
}

.prose h2 {
  margin-top: 28px;
  padding-bottom: 6px;
  border-bottom: 1px solid var(--border);
  font-size: 1.25rem;
}

.prose h3 {
  margin-top: 20px;
  font-size: 1.05rem;
}

.prose ul, .prose ol {
  padding-left: 22px;
}

.prose li.task-item {
  list-style: none;
  margin-left: -18px;
}

.prose code {
  background: var(--surface-alt);
  border: 1px solid var(--border);
  border-radius: 5px;
  padding: 1px 5px;
  font-size: 0.88em;
}

.prose pre {
  background: #141923;
  color: #e6edf7;
  padding: 14px;
  border-radius: 10px;
  overflow-x: auto;
}

.prose pre code {
  background: transparent;
  border: none;
  padding: 0;
  color: inherit;
}

.prose blockquote {
  margin: 16px 0;
  padding: 8px 16px;
  border-left: 3px solid var(--accent);
  background: var(--accent-soft);
  border-radius: 0 8px 8px 0;
}

.post-nav {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin-top: 32px;
  padding-top: 18px;
  border-top: 1px solid var(--border);
  font-size: 0.9rem;
}

.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 40px 16px;
  color: var(--muted);
  background: var(--surface);
  border: 1px dashed var(--border);
  border-radius: 14px;
}

.footer {
  border-top: 1px solid var(--border);
  padding: 20px 0 36px;
  font-size: 0.82rem;
  color: var(--muted);
  text-align: center;
}
"""


THEME_SCRIPT = """
(function() {
  var saved = localStorage.getItem('idea-lab-theme');
  if (saved === 'dark' || saved === 'light') {
    document.documentElement.setAttribute('data-theme', saved);
  }
  window.toggleTheme = function() {
    var cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
    var next = cur === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('idea-lab-theme', next);
  };
})();
"""


def render_index(posts: list[dict[str, Any]]) -> str:
    categories = sorted({p["category"] for p in posts})
    status_counts = Counter(p["status"] for p in posts)
    avg_score = round(sum(p["idea_score"] for p in posts) / len(posts), 1) if posts else 0.0
    updated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    cat_chips = ['<button class="chip active" data-filter-cat="ALL">전체</button>']
    for cat in categories:
        esc = html.escape(cat)
        cat_chips.append(f'<button class="chip" data-filter-cat="{esc}">{esc}</button>')

    status_chips = ['<button class="chip active" data-filter-status="ALL">전체</button>']
    for st in STATUS_ORDER:
        label = STATUS_LABELS[st]
        cnt = status_counts.get(st, 0)
        status_chips.append(
            f'<button class="chip" data-filter-status="{st}">{label} ({cnt})</button>'
        )

    cards_html: list[str] = []
    for p in posts:
        stars = "★" * p["idea_score"] + "☆" * (5 - p["idea_score"])
        tags_html = "".join(f'<span class="tag">#{html.escape(t)}</span>' for t in p["tags"])
        search_blob = " ".join(
            [
                p["title"],
                p["summary"],
                p["category"],
                p["monetization"],
                p["source_type"],
                " ".join(p["tags"]),
                p["body_md"],
            ]
        ).lower()
        cards_html.append(
            f"""
            <article class="card"
              data-category="{html.escape(p['category'])}"
              data-status="{html.escape(p['status'])}"
              data-search="{html.escape(search_blob)}">
              <div class="card-meta">
                <span>{html.escape(p['date'])} · {html.escape(p['source_type'])}</span>
                <span class="score" title="아이디어 점수 {p['idea_score']}/5">{stars}</span>
              </div>
              <div class="badges">
                <span class="badge">{html.escape(p['category'])}</span>
                <span class="badge status-{html.escape(p['status'])}">{html.escape(p['status_label'])}</span>
              </div>
              <h2><a href="{html.escape(p['url'])}">{html.escape(p['title'])}</a></h2>
              <p class="card-summary">{html.escape(p['summary'])}</p>
              <div class="tag-row">{tags_html}</div>
              <div class="card-foot">
                <span>수익화: {html.escape(p['monetization'])}</span>
                <a href="{html.escape(p['url'])}">자세히 →</a>
              </div>
            </article>
            """
        )

    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(SITE_TITLE)}</title>
  <meta name="description" content="{html.escape(SITE_SUBTITLE)}">
  <link rel="stylesheet" href="assets/style.css">
  <script>{THEME_SCRIPT}</script>
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="index.html"><span class="brand-dot"></span>{html.escape(SITE_TITLE)}</a>
      <nav class="top-actions">
        <a class="btn" style="background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 600;" href="write.html">+ 새 기록 작성</a>
        <button class="btn" type="button" id="publishBtn" hidden>웹 배포 (Push)</button>
        <a class="btn" href="data/notebooklm_bundle.html">NotebookLM 번들</a>
        <a class="btn" href="data/records.csv" download>Colab CSV</a>
        <button class="btn" type="button" onclick="toggleTheme()">테마 전환</button>
      </nav>
    </div>
  </header>

  <main class="container">
    <section class="hero">
      <h1>{html.escape(SITE_TITLE)}</h1>
      <p>{html.escape(SITE_SUBTITLE)}</p>

      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">전체 기록</div>
          <div class="stat-value">{len(posts)}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">검증/구현/출시</div>
          <div class="stat-value">{status_counts.get('validating', 0) + status_counts.get('building', 0) + status_counts.get('shipped', 0)}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">평균 아이디어 점수</div>
          <div class="stat-value">{avg_score} / 5</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">카테고리</div>
          <div class="stat-value">{len(categories)}</div>
        </div>
      </div>
    </section>

    <section class="toolbar" aria-label="기록 검색 및 필터">
      <div class="search-row">
        <input id="searchInput" class="search-input" type="search" placeholder="제목, 태그, 수익화 모델, 본문 키워드로 검색...">
        <button id="resetBtn" class="btn" type="button">초기화</button>
      </div>
      <div class="filter-group">
        <span class="filter-label">카테고리:</span>
        {''.join(cat_chips)}
      </div>
      <div class="filter-group">
        <span class="filter-label">진행 상태:</span>
        {''.join(status_chips)}
      </div>
    </section>

    <section class="cards-grid" id="cardsGrid">
      {''.join(cards_html)}
      <div class="empty-state" id="emptyState" hidden>조건에 맞는 기록이 없습니다. 검색어나 필터를 초기화해 보세요.</div>
    </section>

    <section class="sync-panel">
      <h3>AI · 제미나이 노트북 연동 데이터</h3>
      <p>이 웹사이트는 <code>posts/*.md</code> 단일 원본에서 자동 빌드됩니다. 아래 파일을 NotebookLM과 Google Colab에 연결해 기록 전체를 분석하세요.</p>
      <div class="sync-links">
        <a class="btn" href="data/notebooklm_bundle.html">notebooklm_bundle 보기 (복사)</a>
        <a class="btn" href="data/notebooklm_bundle.md" download>notebooklm_bundle.md 다운로드</a>
        <a class="btn" href="data/records.json" target="_blank">records.json 열기</a>
        <a class="btn" href="data/records.csv" download>records.csv 다운로드</a>
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="container">
      마지막 빌드: {updated_at} · 로컬 Markdown + Git + NotebookLM + Google Colab + Claude / Antigravity 협업
    </div>
  </footer>

  <script>
  (function() {{
    var searchInput = document.getElementById('searchInput');
    var resetBtn = document.getElementById('resetBtn');
    var cards = Array.prototype.slice.call(document.querySelectorAll('.card'));
    var emptyState = document.getElementById('emptyState');
    var catBtns = Array.prototype.slice.call(document.querySelectorAll('[data-filter-cat]'));
    var statusBtns = Array.prototype.slice.call(document.querySelectorAll('[data-filter-status]'));
    var activeCat = 'ALL';
    var activeStatus = 'ALL';

    function applyFilters() {{
      var q = (searchInput.value || '').trim().toLowerCase();
      var visible = 0;
      cards.forEach(function(card) {{
        var catOk = activeCat === 'ALL' || card.getAttribute('data-category') === activeCat;
        var statusOk = activeStatus === 'ALL' || card.getAttribute('data-status') === activeStatus;
        var searchOk = !q || (card.getAttribute('data-search') || '').indexOf(q) !== -1;
        var show = catOk && statusOk && searchOk;
        card.hidden = !show;
        if (show) visible += 1;
      }});
      emptyState.hidden = visible > 0;
    }}

    catBtns.forEach(function(btn) {{
      btn.addEventListener('click', function() {{
        activeCat = btn.getAttribute('data-filter-cat');
        catBtns.forEach(function(b) {{ b.classList.toggle('active', b === btn); }});
        applyFilters();
      }});
    }});

    statusBtns.forEach(function(btn) {{
      btn.addEventListener('click', function() {{
        activeStatus = btn.getAttribute('data-filter-status');
        statusBtns.forEach(function(b) {{ b.classList.toggle('active', b === btn); }});
        applyFilters();
      }});
    }});

    searchInput.addEventListener('input', applyFilters);
    resetBtn.addEventListener('click', function() {{
      searchInput.value = '';
      activeCat = 'ALL';
      activeStatus = 'ALL';
      catBtns.forEach(function(b) {{ b.classList.toggle('active', b.getAttribute('data-filter-cat') === 'ALL'); }});
      statusBtns.forEach(function(b) {{ b.classList.toggle('active', b.getAttribute('data-filter-status') === 'ALL'); }});
      applyFilters();
    }});

    var publishBtn = document.getElementById('publishBtn');
    if (publishBtn) {{
      fetch('/api/health').then(function(r) {{ return r.ok ? r.json() : null; }}).then(function(d) {{
        if (d && d.ok) {{
          publishBtn.hidden = false;
        }}
      }}).catch(function() {{}});

      publishBtn.addEventListener('click', function() {{
        var msg = window.prompt('Git 커밋 메시지를 입력하세요 (취소하면 배포 중단):', '새 글 추가');
        if (msg === null) return;
        msg = msg.trim() || '새 글 추가';
        var origText = publishBtn.textContent;
        publishBtn.disabled = true;
        publishBtn.textContent = '배포 중...';
        fetch('/api/publish', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json; charset=utf-8' }},
          body: JSON.stringify({{ message: msg }})
        }}).then(function(r) {{
          return r.json().then(function(data) {{ return {{ ok: r.ok, data: data }}; }});
        }}).then(function(res) {{
          if (res.ok && res.data.ok) {{
            window.alert(res.data.message || 'GitHub 배포(Push) 완료! 약 1분 뒤 공개 사이트에 반영됩니다.');
          }} else {{
            window.alert('배포 실패: ' + ((res.data && res.data.error) || '알 수 없는 오류'));
          }}
        }}).catch(function(err) {{
          window.alert('배포 요청 오류: ' + err);
        }}).finally(function() {{
          publishBtn.disabled = false;
          publishBtn.textContent = origText;
        }});
      }});
    }}
  }})();
  </script>
</body>
</html>
"""


def render_post(
    post: dict[str, Any], prev_post: dict[str, Any] | None, next_post: dict[str, Any] | None
) -> str:
    stars = "★" * post["idea_score"] + "☆" * (5 - post["idea_score"])
    tags_html = "".join(f'<span class="tag">#{html.escape(t)}</span>' for t in post["tags"])
    source_html = (
        f'<a href="{html.escape(post["source_url"])}" target="_blank" rel="noopener noreferrer">{html.escape(post["source_url"])}</a>'
        if post["source_url"].startswith(("http://", "https://"))
        else html.escape(post["source_url"] or "없음")
    )
    prev_html = (
        f'<a href="{html.escape(prev_post["slug"])}.html">← {html.escape(prev_post["title"])}</a>'
        if prev_post
        else "<span></span>"
    )
    next_html = (
        f'<a href="{html.escape(next_post["slug"])}.html">{html.escape(next_post["title"])} →</a>'
        if next_post
        else "<span></span>"
    )
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(post['title'])} | {html.escape(SITE_TITLE)}</title>
  <meta name="description" content="{html.escape(post['summary'])}">
  <link rel="stylesheet" href="../assets/style.css">
  <script>{THEME_SCRIPT}</script>
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="../index.html"><span class="brand-dot"></span>{html.escape(SITE_TITLE)}</a>
      <nav class="top-actions">
        <a class="btn" href="../index.html">← 목록으로</a>
        <button class="btn" type="button" onclick="toggleTheme()">테마 전환</button>
      </nav>
    </div>
  </header>

  <main class="container">
    <article class="article-wrap">
      <div class="article-meta">
        <span class="badge">{html.escape(post['category'])}</span>
        <span class="badge status-{html.escape(post['status'])}">{html.escape(post['status_label'])}</span>
        <span>{html.escape(post['date'])}</span>
        <span class="score">{stars} ({post['idea_score']}/5)</span>
      </div>
      <h1>{html.escape(post['title'])}</h1>
      <p class="article-summary">{html.escape(post['summary'])}</p>

      <div class="info-box">
        <div><strong>자료 유형:</strong> {html.escape(post['source_type'])}</div>
        <div><strong>수익화 각도:</strong> {html.escape(post['monetization'])}</div>
        <div><strong>원본 출처:</strong> {source_html}</div>
        <div><strong>태그:</strong> <div class="tag-row">{tags_html}</div></div>
      </div>

      <div class="prose">
        {post['body_html']}
      </div>

      <nav class="post-nav" aria-label="이전/다음 글">
        {prev_html}
        {next_html}
      </nav>
    </article>
  </main>

  <footer class="footer">
    <div class="container">
      {html.escape(SITE_TITLE)} · 단일 원본 파일: <code>posts/{html.escape(post['filename'])}</code>
    </div>
  </footer>
</body>
</html>
"""


def write_exports(posts: list[dict[str, Any]]) -> None:
    if EXPORTS_DIR.exists():
        shutil.rmtree(EXPORTS_DIR)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Master NotebookLM bundle
    lines = [
        f"# {SITE_TITLE} — NotebookLM 통합 소스 번들",
        f"- 생성 시각: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 총 기록 수: {len(posts)}",
        "",
        "## 목차",
    ]
    for idx, p in enumerate(posts, 1):
        lines.append(
            f"{idx}. [{p['date']}] ({p['category']} / {p['status_label']} / 점수 {p['idea_score']}) {p['title']}"
        )
    lines.append("\n---\n")

    for p in posts:
        lines.extend(
            [
                f"## {p['title']}",
                f"- 날짜: {p['date']}",
                f"- 카테고리: {p['category']}",
                f"- 상태: {p['status']} ({p['status_label']})",
                f"- 아이디어 점수: {p['idea_score']}/5",
                f"- 수익화 각도: {p['monetization']}",
                f"- 자료 유형: {p['source_type']}",
                f"- 출처 URL: {p['source_url']}",
                f"- 태그: {', '.join(p['tags'])}",
                f"- 한 줄 요약: {p['summary']}",
                "",
                p["body_md"],
                "\n---\n",
            ]
        )
    (EXPORTS_DIR / "notebooklm_bundle.md").write_text("\n".join(lines), encoding="utf-8")

    # 2. Per-category NotebookLM bundles
    by_cat: dict[str, list[dict[str, Any]]] = {}
    for p in posts:
        by_cat.setdefault(p["category"], []).append(p)
    for cat, cat_posts in by_cat.items():
        cat_lines = [
            f"# {SITE_TITLE} — [{cat}] 카테고리 번들",
            f"- 생성 시각: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"- 기록 수: {len(cat_posts)}",
            "\n---\n",
        ]
        for p in cat_posts:
            cat_lines.extend(
                [
                    f"## {p['title']}",
                    f"- 날짜: {p['date']} | 상태: {p['status_label']} | 점수: {p['idea_score']}/5",
                    f"- 수익화: {p['monetization']} | 태그: {', '.join(p['tags'])}",
                    "",
                    p["body_md"],
                    "\n---\n",
                ]
            )
        (EXPORTS_DIR / f"category_{safe_slug(cat)}.md").write_text(
            "\n".join(cat_lines), encoding="utf-8"
        )

    # 3. JSON for Colab & tools
    records = [
        {
            "slug": p["slug"],
            "title": p["title"],
            "date": p["date"],
            "category": p["category"],
            "status": p["status"],
            "status_label": p["status_label"],
            "idea_score": p["idea_score"],
            "monetization": p["monetization"],
            "source_type": p["source_type"],
            "source_url": p["source_url"],
            "tags": p["tags"],
            "summary": p["summary"],
            "body_md": p["body_md"],
        }
        for p in posts
    ]
    (EXPORTS_DIR / "records.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 4. CSV (UTF-8 with BOM for Excel + Colab compatibility)
    csv_fields = [
        "date",
        "slug",
        "title",
        "category",
        "status",
        "idea_score",
        "monetization",
        "source_type",
        "source_url",
        "tags",
        "summary",
    ]
    with (EXPORTS_DIR / "records.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields)
        writer.writeheader()
        for r in records:
            row = {k: r[k] for k in csv_fields}
            row["tags"] = ", ".join(r["tags"])
            writer.writerow(row)


def render_bundle_viewer(bundle_md: str, post_count: int) -> str:
    escaped = html.escape(bundle_md)
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>NotebookLM 번들 | {html.escape(SITE_TITLE)}</title>
  <link rel="stylesheet" href="../assets/style.css">
  <script>{THEME_SCRIPT}</script>
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="../index.html"><span class="brand-dot"></span>{html.escape(SITE_TITLE)}</a>
      <nav class="top-actions">
        <button class="btn" type="button" id="copyBtn">전체 복사</button>
        <a class="btn" href="notebooklm_bundle.md" download>MD 다운로드</a>
        <a class="btn" href="../index.html">← 목록으로</a>
        <button class="btn" type="button" onclick="toggleTheme()">테마 전환</button>
      </nav>
    </div>
  </header>

  <main class="container">
    <article class="article-wrap" style="max-width: 920px;">
      <div class="article-meta">
        <span class="badge">NotebookLM 통합 소스</span>
        <span>총 {post_count}건</span>
      </div>
      <h1>notebooklm_bundle.md</h1>
      <p class="article-summary">아래 내용을 전체 복사하거나 <code>.md</code> 파일로 다운로드해 NotebookLM 소스에 추가하세요. (UTF-8 인코딩 적용)</p>
      <div class="prose">
        <pre id="bundleContent" style="white-space: pre-wrap; word-break: break-word;"><code>{escaped}</code></pre>
      </div>
    </article>
  </main>

  <script>
    (function() {{
      var btn = document.getElementById('copyBtn');
      var pre = document.getElementById('bundleContent');
      btn.addEventListener('click', function() {{
        navigator.clipboard.writeText(pre.textContent || '').then(function() {{
          var orig = btn.textContent;
          btn.textContent = '복사 완료!';
          setTimeout(function() {{ btn.textContent = orig; }}, 1600);
        }});
      }});
    }})();
  </script>
</body>
</html>
"""


def render_write_page() -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    default_body = """## 1. 원본 자료 요약
- 무엇에 관한 자료인가요?
- 핵심 주장이나 방법론 3가지:
  1.
  2.
  3.

## 2. 핵심 인사이트 (내 관점)
- 기존에 알던 것과 다른 점:
- 내 작업 환경에 바로 적용할 수 있는 포인트:

## 3. 프로그램 아이디어 산출
- **한 줄 제품 컨셉:**
- **해결하는 문제:**
- **대상 사용자:**
- **최소 기능(MVP):**
  - 기능 1:
  - 기능 2:
  - 기능 3:

## 4. 수익화 각도
- **예상 과금 모델:** (예: 무료 체험 + 월 구독 / 일회성 구매 / 템플릿 판매)
- **초기 검증 방법:**

## 5. 다음 실행 항목 (Next Action)
- [ ] 관련 자료 2개 추가 수집해 비교하기
- [ ] NotebookLM에 질문해 반례/경쟁 서비스 점검하기
- [ ] MVP 프로토타입 스펙 초안 작성하기"""
    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>새 기록 작성 | {html.escape(SITE_TITLE)}</title>
  <link rel="stylesheet" href="assets/style.css">
  <script>{THEME_SCRIPT}</script>
  <style>
    .form-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 14px; }}
    .field {{ display: flex; flex-direction: column; gap: 5px; margin-bottom: 12px; }}
    .field label {{ font-size: 0.85rem; font-weight: 600; color: var(--text); }}
    .field input, .field select, .field textarea {{
      width: 100%;
      padding: 10px 12px;
      border-radius: 9px;
      border: 1px solid var(--border);
      background: var(--surface-alt);
      color: var(--text);
      font-family: inherit;
      font-size: 0.94rem;
    }}
    .field textarea {{ font-family: ui-monospace, SFMono-Regular, Consolas, "Malgun Gothic", monospace; line-height: 1.55; }}
    .form-status {{ margin-top: 12px; padding: 10px 12px; border-radius: 9px; font-size: 0.9rem; display: none; }}
    .form-status.ok {{ display: block; background: rgba(22, 163, 74, 0.12); color: #16a34a; border: 1px solid rgba(22, 163, 74, 0.35); }}
    .form-status.err {{ display: block; background: rgba(220, 38, 38, 0.12); color: #dc2626; border: 1px solid rgba(220, 38, 38, 0.35); }}
    .mode-pill {{ font-size: 0.78rem; padding: 3px 9px; border-radius: 999px; background: var(--accent-soft); color: var(--accent); font-weight: 600; }}
    .btn-primary {{ background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 600; padding: 10px 18px; }}
    .btn-primary:hover {{ filter: brightness(0.95); background: var(--accent); }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="index.html"><span class="brand-dot"></span>{html.escape(SITE_TITLE)}</a>
      <nav class="top-actions">
        <a class="btn" href="index.html">← 목록으로</a>
        <button class="btn" type="button" onclick="toggleTheme()">테마 전환</button>
      </nav>
    </div>
  </header>

  <main class="container">
    <article class="article-wrap" style="max-width: 860px;">
      <div class="article-meta">
        <span class="badge">아이디어 산출 기록기</span>
        <span class="mode-pill" id="modeBadge">저장 모드 확인 중...</span>
      </div>
      <h1>새 기록 작성</h1>
      <p class="article-summary">로컬 실행(<code>Run.bat</code>) 중 저장하면 <code>posts/*.md</code> 파일 생성과 동시에 블로그·NotebookLM 번들·Colab CSV가 자동 갱신됩니다.</p>

      <form id="postForm">
        <div class="field">
          <label for="title">제목 *</label>
          <input id="title" name="title" type="text" required placeholder="예: 유튜브 AI 자동 요약 툴 아이디어">
        </div>

        <div class="form-grid">
          <div class="field">
            <label for="date">날짜</label>
            <input id="date" name="date" type="date" value="{today}">
          </div>
          <div class="field">
            <label for="category">카테고리</label>
            <input id="category" name="category" type="text" value="AI스킬" list="categoryList" placeholder="AI스킬 / 교육 / 영상자료">
            <datalist id="categoryList">
              <option value="AI스킬"></option>
              <option value="교육"></option>
              <option value="영상자료"></option>
              <option value="아이디어"></option>
            </datalist>
          </div>
          <div class="field">
            <label for="status">진행 상태</label>
            <select id="status" name="status">
              <option value="idea">초기 아이디어 (idea)</option>
              <option value="validating">검증 중 (validating)</option>
              <option value="building">구현 중 (building)</option>
              <option value="shipped">출시/수익화 (shipped)</option>
            </select>
          </div>
          <div class="field">
            <label for="idea_score">아이디어 점수 (1~5)</label>
            <select id="idea_score" name="idea_score">
              <option value="5">5 - 즉시 구현</option>
              <option value="4">4 - 높음</option>
              <option value="3" selected>3 - 보통</option>
              <option value="2">2 - 참고용</option>
              <option value="1">1 - 보관용</option>
            </select>
          </div>
        </div>

        <div class="form-grid">
          <div class="field">
            <label for="source_type">자료 유형</label>
            <input id="source_type" name="source_type" type="text" value="영상" placeholder="영상 / 스킬 / 교육 / 메모">
          </div>
          <div class="field">
            <label for="monetization">수익화 각도</label>
            <input id="monetization" name="monetization" type="text" placeholder="예: 월 구독 SaaS / 템플릿 판매">
          </div>
        </div>

        <div class="field">
          <label for="source_url">원본 출처 URL (선택)</label>
          <input id="source_url" name="source_url" type="url" placeholder="https://...">
        </div>

        <div class="field">
          <label for="tags">태그 (쉼표로 구분)</label>
          <input id="tags" name="tags" type="text" value="AI, 아이디어" placeholder="AI스킬, 자동화, NotebookLM">
        </div>

        <div class="field">
          <label for="summary">한 줄 요약 *</label>
          <input id="summary" name="summary" type="text" required placeholder="이 자료에서 얻은 핵심 인사이트와 만들고 싶은 프로그램 방향">
        </div>

        <div class="field">
          <label for="body">본문 (Markdown)</label>
          <textarea id="body" name="body" rows="20">{html.escape(default_body)}</textarea>
        </div>

        <div style="display: flex; gap: 10px; flex-wrap: wrap; align-items: center;">
          <button class="btn btn-primary" type="submit" id="saveBtn">저장하고 자동 빌드</button>
          <button class="btn" type="button" id="downloadBtn">.md 파일로 다운로드</button>
        </div>

        <div class="form-status" id="statusBox"></div>
      </form>
    </article>
  </main>

  <script>
    (function() {{
      var form = document.getElementById('postForm');
      var statusBox = document.getElementById('statusBox');
      var modeBadge = document.getElementById('modeBadge');
      var saveBtn = document.getElementById('saveBtn');
      var downloadBtn = document.getElementById('downloadBtn');
      var localApiAvailable = false;

      function showStatus(msg, ok) {{
        statusBox.textContent = msg;
        statusBox.className = 'form-status ' + (ok ? 'ok' : 'err');
      }}

      function collectPayload() {{
        return {{
          title: document.getElementById('title').value.trim(),
          date: document.getElementById('date').value || '{today}',
          category: document.getElementById('category').value.trim() || '기타',
          status: document.getElementById('status').value || 'idea',
          idea_score: parseInt(document.getElementById('idea_score').value, 10) || 3,
          source_type: document.getElementById('source_type').value.trim() || '메모',
          monetization: document.getElementById('monetization').value.trim() || '미정',
          source_url: document.getElementById('source_url').value.trim(),
          tags: document.getElementById('tags').value.split(',').map(function(t) {{ return t.trim(); }}).filter(Boolean),
          summary: document.getElementById('summary').value.trim(),
          body: document.getElementById('body').value
        }};
      }}

      function toMarkdown(p) {{
        var q = function(s) {{ return JSON.stringify(String(s || '')); }};
        var tagsJson = '[' + p.tags.map(q).join(', ') + ']';
        return [
          '---',
          'title: ' + q(p.title),
          'date: ' + q(p.date),
          'category: ' + q(p.category),
          'status: ' + q(p.status),
          'monetization: ' + q(p.monetization),
          'source_type: ' + q(p.source_type),
          'source_url: ' + q(p.source_url),
          'tags: ' + tagsJson,
          'summary: ' + q(p.summary),
          'idea_score: ' + p.idea_score,
          '---',
          '',
          p.body || ''
        ].join('\\n');
      }}

      function downloadMd(p) {{
        var md = toMarkdown(p);
        var slug = (p.title || 'note').toLowerCase().replace(/[^a-z0-9가-힣]+/g, '-').replace(/^-|-$/g, '').slice(0, 50) || 'note';
        var blob = new Blob([md], {{ type: 'text/markdown;charset=utf-8' }});
        var url = URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url;
        a.download = p.date + '-' + slug + '.md';
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
      }}

      fetch('/api/health').then(function(r) {{ return r.ok ? r.json() : null; }}).then(function(d) {{
        if (d && d.ok) {{
          localApiAvailable = true;
          modeBadge.textContent = '로컬 자동 저장 + 자동 빌드 ON';
        }} else {{
          modeBadge.textContent = '정적 모드 (.md 다운로드)';
          saveBtn.textContent = '.md 파일로 저장';
        }}
      }}).catch(function() {{
        modeBadge.textContent = '정적 모드 (.md 다운로드)';
        saveBtn.textContent = '.md 파일로 저장';
      }});

      downloadBtn.addEventListener('click', function() {{
        var p = collectPayload();
        if (!p.title) {{ showStatus('제목을 입력해 주세요.', false); return; }}
        downloadMd(p);
        showStatus('.md 파일을 다운로드했습니다. posts/ 폴더에 넣고 Run.bat(또는 python build.py)를 실행하세요.', true);
      }});

      form.addEventListener('submit', function(e) {{
        e.preventDefault();
        var p = collectPayload();
        if (!p.title || !p.summary) {{
          showStatus('제목과 한 줄 요약을 입력해 주세요.', false);
          return;
        }}
        if (!localApiAvailable) {{
          downloadMd(p);
          showStatus('현재 정적 사이트 모드라 .md 파일로 다운로드했습니다. posts/ 폴더에 넣어 주세요.', true);
          return;
        }}
        saveBtn.disabled = true;
        saveBtn.textContent = '저장 및 빌드 중...';
        fetch('/api/posts', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json; charset=utf-8' }},
          body: JSON.stringify(p)
        }}).then(function(r) {{
          return r.json().then(function(data) {{ return {{ ok: r.ok, data: data }}; }});
        }}).then(function(res) {{
          if (res.ok && res.data.ok) {{
            showStatus('저장 및 자동 빌드 완료! 글 페이지로 이동합니다...', true);
            setTimeout(function() {{ window.location.href = res.data.url; }}, 600);
          }} else {{
            showStatus('저장 실패: ' + ((res.data && res.data.error) || '알 수 없는 오류'), false);
            saveBtn.disabled = false;
            saveBtn.textContent = '저장하고 자동 빌드';
          }}
        }}).catch(function(err) {{
          showStatus('요청 오류: ' + err, false);
          saveBtn.disabled = false;
          saveBtn.textContent = '저장하고 자동 빌드';
        }});
      }});
    }})();
  </script>
</body>
</html>
"""


def build_site(posts: list[dict[str, Any]]) -> None:
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    (DIST_DIR / "assets").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "posts").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "data").mkdir(parents=True, exist_ok=True)

    (DIST_DIR / "assets" / "style.css").write_text(build_css(), encoding="utf-8")
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")
    (DIST_DIR / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    (DIST_DIR / "index.html").write_text(render_index(posts), encoding="utf-8")
    (DIST_DIR / "write.html").write_text(render_write_page(), encoding="utf-8")

    for idx, post in enumerate(posts):
        prev_post = posts[idx - 1] if idx > 0 else None
        next_post = posts[idx + 1] if idx < len(posts) - 1 else None
        (DIST_DIR / "posts" / f"{post['slug']}.html").write_text(
            render_post(post, prev_post, next_post), encoding="utf-8"
        )

    # Copy exports into dist/data/ so NotebookLM/Colab can ingest live URLs too
    for name in ("notebooklm_bundle.md", "records.json", "records.csv"):
        src = EXPORTS_DIR / name
        if src.exists():
            shutil.copy2(src, DIST_DIR / "data" / name)

    bundle_src = EXPORTS_DIR / "notebooklm_bundle.md"
    if bundle_src.exists():
        bundle_md = bundle_src.read_text(encoding="utf-8")
        (DIST_DIR / "data" / "notebooklm_bundle.html").write_text(
            render_bundle_viewer(bundle_md, len(posts)), encoding="utf-8"
        )

    # Mirror dist/ -> docs/ so GitHub Pages "Deploy from a branch (main /docs)" works instantly
    if DOCS_DIR.exists():
        shutil.rmtree(DOCS_DIR)
    shutil.copytree(DIST_DIR, DOCS_DIR)


def main() -> None:
    posts = load_posts()
    write_exports(posts)
    build_site(posts)
    print(f"[OK] Built {len(posts)} post(s) -> {DIST_DIR} and {DOCS_DIR}")
    print(f"[OK] Exported AI bundles -> {EXPORTS_DIR}")


if __name__ == "__main__":
    main()
