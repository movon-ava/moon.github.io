#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""零依赖静态博客生成器：content/ + theme/ -> dist/

    python build.py

只需要 Python 3.9+，不需要任何第三方包，所以 GitHub Actions 里开箱即用。
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
POSTS_SRC = CONTENT / "posts"
THEME = ROOT / "theme"
DIST = ROOT / "dist"

CST = timezone(timedelta(hours=8))
SITE = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))

FAVICON = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E"
    "%3Cstop offset='0' stop-color='%233aa9f0'/%3E"
    "%3Cstop offset='1' stop-color='%23ff7fb0'/%3E%3C/linearGradient%3E%3C/defs%3E"
    "%3Crect width='32' height='32' rx='9' fill='url(%23g)'/%3E"
    "%3Cpath d='M9.2 14 7.4 7.2l6.4 3.6zM22.8 14l1.8-6.8-6.4 3.6z' fill='%23121a33'/%3E"
    "%3Cpath d='M16 10.6c-4.8 0-7.9 3.2-7.9 7.3 0 4 3.5 6.7 7.9 6.7s7.9-2.7 7.9-6.7c0-4.1-3.1-7.3-7.9-7.3z' fill='%23121a33'/%3E"
    "%3Ccircle cx='13.1' cy='17.6' r='2.2' fill='%23fff'/%3E"
    "%3Ccircle cx='18.9' cy='17.6' r='2.2' fill='%23fff'/%3E"
    "%3Ccircle cx='13.1' cy='18.1' r='1.1' fill='%23121a33'/%3E"
    "%3Ccircle cx='18.9' cy='18.1' r='1.1' fill='%23121a33'/%3E"
    "%3Cpath d='M16 20.6l.9 1.1-.9 1.1-.9-1.1z' fill='%23ff9cc0'/%3E"
    "%3C/svg%3E"
)

# ──────────────────────────────────────────────────────────────
#  Markdown
# ──────────────────────────────────────────────────────────────


def slugify(text: str, used: dict[str, int]) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[^\w\u4e00-\u9fff\- ]+", "", text).strip().lower()
    text = re.sub(r"\s+", "-", text) or "section"
    if text in used:
        used[text] += 1
        return f"{text}-{used[text]}"
    used[text] = 0
    return text


class Markdown:
    """够用的小型 Markdown 渲染器：标题 / 列表 / 表格 / 代码块 / 引用 / 图片。"""

    BLOCK_START = re.compile(
        r"^(#{1,6}\s|```|~~~|\s*>|\s*([-*+]\s|\d{1,9}[.)]\s)|\s*\|)"
    )

    def __init__(self) -> None:
        self.toc: list[tuple[int, str, str]] = []
        self._used: dict[str, int] = {}

    # ---------- 公共入口 ----------
    def render(self, source: str) -> str:
        lines = source.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        return "\n".join(self._blocks(lines))

    # ---------- 块级 ----------
    def _blocks(self, lines: list[str]) -> list[str]:
        out: list[str] = []
        i, n = 0, len(lines)
        while i < n:
            line = lines[i]
            if not line.strip():
                i += 1
                continue

            # 代码围栏
            fence = re.match(r"^\s{0,3}(`{3,}|~{3,})\s*([^\s`]*)\s*$", line)
            if fence:
                marker, lang = fence.group(1), fence.group(2)
                i += 1
                buf: list[str] = []
                while i < n and not lines[i].strip().startswith(marker[0] * len(marker)):
                    buf.append(lines[i])
                    i += 1
                i += 1
                out.append(self._code("\n".join(buf), lang))
                continue

            # 标题
            head = re.match(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$", line)
            if head:
                out.append(self._heading(len(head.group(1)), head.group(2)))
                i += 1
                continue

            # 分隔线
            if re.match(r"^\s{0,3}((\*\s*){3,}|(-\s*){3,}|(_\s*){3,})$", line):
                out.append('<hr class="rule">')
                i += 1
                continue

            # 引用
            if line.lstrip().startswith(">"):
                buf = []
                while i < n and (lines[i].lstrip().startswith(">")):
                    buf.append(re.sub(r"^\s{0,3}>\s?", "", lines[i]))
                    i += 1
                out.append("<blockquote>" + "\n".join(self._blocks(buf)) + "</blockquote>")
                continue

            # 表格
            if "|" in line and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$", lines[i + 1]):
                table, i = self._table(lines, i)
                out.append(table)
                continue

            # 列表
            if re.match(r"^\s{0,4}([-*+]|\d{1,9}[.)])\s+", line):
                block, i = self._list_block(lines, i)
                out.append(block)
                continue

            # 原始 HTML 块
            if re.match(r"^\s{0,3}</?[a-zA-Z][\w:-]*(\s|/?>)", line) or line.lstrip().startswith("<!--"):
                buf = []
                while i < n and lines[i].strip():
                    buf.append(lines[i])
                    i += 1
                out.append("\n".join(buf))
                continue

            # 段落
            buf = []
            while i < n and lines[i].strip() and not (
                re.match(r"^\s{0,3}(#{1,6}\s|```|~~~)", lines[i])
                or lines[i].lstrip().startswith(">")
                or re.match(r"^\s{0,4}([-*+]|\d{1,9}[.)])\s+", lines[i])
            ):
                buf.append(lines[i])
                i += 1
            out.append("<p>" + self.inline("\n".join(buf)) + "</p>")
        return out

    def _code(self, code: str, lang: str) -> str:
        lang = (lang or "text").strip() or "text"
        label = {"plain": "text", "plaintext": "text"}.get(lang, lang)
        escaped = html.escape(code.rstrip("\n"))
        return (
            f'<figure class="code-block" data-lang="{html.escape(label)}">'
            '<figcaption><span class="code-lang">'
            f"{html.escape(label)}</span>"
            '<button class="code-copy" type="button" aria-label="复制代码">复制</button>'
            "</figcaption>"
            f'<pre><code class="language-{html.escape(label)}">{escaped}</code></pre>'
            "</figure>"
        )

    def _heading(self, level: int, text: str) -> str:
        inner = self.inline(text)
        plain = re.sub(r"<[^>]+>", "", inner)
        hid = slugify(plain, self._used)
        if level in (2, 3):
            self.toc.append((level, plain.strip(), hid))
        return (
            f'<h{level} id="{hid}">{inner}'
            f'<a class="anchor" href="#{hid}" aria-hidden="true">#</a></h{level}>'
        )

    def _table(self, lines: list[str], i: int) -> tuple[str, int]:
        def cells(row: str) -> list[str]:
            row = row.strip()
            if row.startswith("|"):
                row = row[1:]
            if row.endswith("|"):
                row = row[:-1]
            return [c.strip() for c in row.split("|")]

        header = cells(lines[i])
        aligns = []
        for cell in cells(lines[i + 1]):
            left, right = cell.startswith(":"), cell.endswith(":")
            aligns.append("center" if left and right else "right" if right else "left")
        i += 2
        rows = []
        while i < len(lines) and "|" in lines[i] and lines[i].strip():
            rows.append(cells(lines[i]))
            i += 1

        def style(idx: int) -> str:
            align = aligns[idx] if idx < len(aligns) else "left"
            return "" if align == "left" else f' style="text-align:{align}"'

        out = ['<div class="table-wrap"><table><thead><tr>']
        for idx, cell in enumerate(header):
            out.append(f"<th{style(idx)}>{self.inline(cell)}</th>")
        out.append("</tr></thead><tbody>")
        for row in rows:
            out.append("<tr>")
            for idx in range(len(header)):
                cell = row[idx] if idx < len(row) else ""
                out.append(f"<td{style(idx)}>{self.inline(cell)}</td>")
            out.append("</tr>")
        out.append("</tbody></table></div>")
        return "".join(out), i

    def _list_block(self, lines: list[str], i: int) -> tuple[str, int]:
        items: list[dict] = []
        while i < len(lines):
            line = lines[i]
            m = re.match(r"^(\s{0,6})([-*+]|\d{1,9}[.)])\s+(.*)$", line)
            if m:
                items.append(
                    {
                        "indent": len(m.group(1)),
                        "ordered": m.group(2)[0].isdigit(),
                        "lines": [m.group(3)],
                    }
                )
                i += 1
                continue
            if not line.strip():
                # 空行后若仍是列表项则继续，否则结束
                if i + 1 < len(lines) and re.match(r"^\s{0,6}([-*+]|\d{1,9}[.)])\s+", lines[i + 1]):
                    i += 1
                    continue
                break
            if items and (line.startswith("  ") or not self.BLOCK_START.match(line)):
                items[-1]["lines"].append(line.strip())
                i += 1
                continue
            break
        return self._build_list(items), i

    def _build_list(self, items: list[dict]) -> str:
        def build(start: int, indent: int) -> tuple[str, int]:
            ordered = items[start]["ordered"]
            tag = "ol" if ordered else "ul"
            out = [f"<{tag}>"]
            k = start
            while k < len(items) and items[k]["indent"] >= indent:
                if items[k]["indent"] > indent:
                    k += 1
                    continue
                item = items[k]
                k += 1
                child_idx = k
                children: list[dict] = []
                while k < len(items) and items[k]["indent"] > indent:
                    children.append(items[k])
                    k += 1
                text = "\n".join(item["lines"])
                task = re.match(r"^\[( |x|X)\]\s+(.*)$", text)
                prefix = ""
                body = text
                if task:
                    checked = " checked" if task.group(1).lower() == "x" else ""
                    prefix = f'<input type="checkbox" disabled{checked}> '
                    body = task.group(2)
                content = self.inline(body)
                if children:
                    content += self._build_list(children)
                out.append(f"<li>{prefix}{content}</li>")
                del child_idx
            out.append(f"</{tag}>")
            return "".join(out), k

        if not items:
            return ""
        html_out, _ = build(0, items[0]["indent"])
        return html_out

    # ---------- 行内 ----------
    def inline(self, text: str) -> str:
        stash: list[str] = []

        def put(fragment: str) -> str:
            stash.append(fragment)
            return f"\x00{len(stash) - 1}\x00"

        text = re.sub(
            r"\\([\\`*_{}\[\]()#+\-.!~|>])",
            lambda m: put(html.escape(m.group(1))),
            text,
        )
        text = re.sub(
            r"`([^`\n]+)`",
            lambda m: put("<code>" + html.escape(m.group(1)) + "</code>"),
            text,
        )

        def image(m: re.Match) -> str:
            alt, src, title = m.group(1), m.group(2), m.group(3)
            if src.startswith("//"):
                src = "https:" + src
            src = html.escape(src, quote=True)
            extra = f' title="{html.escape(title, quote=True)}"' if title else ""
            return put(
                f'<img src="{src}" alt="{html.escape(alt, quote=True)}"{extra} '
                'loading="lazy" decoding="async" referrerpolicy="no-referrer">'
            )

        text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"([^\"]*)\")?\)", image, text)

        def link(m: re.Match) -> str:
            label, href, title = m.group(1), m.group(2), m.group(3)
            if href.startswith("//"):
                href = "https:" + href
            label_html = html.escape(label, quote=False)
            label_html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", label_html)
            attrs = f' href="{html.escape(href, quote=True)}"'
            if title:
                attrs += f' title="{html.escape(title, quote=True)}"'
            if href.startswith(("http://", "https://")):
                attrs += ' target="_blank" rel="noopener noreferrer"'
            return put(f"<a{attrs}>{label_html}</a>")

        text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)(?:\s+\"([^\"]*)\")?\)", link, text)

        def autolink(m: re.Match) -> str:
            url = m.group(1)
            tail = ""
            while url and url[-1] in ".,;:!?'\")]":
                tail = url[-1] + tail
                url = url[:-1]
            return (
                put(
                    f'<a href="{html.escape(url, quote=True)}" target="_blank" '
                    f'rel="noopener noreferrer">{html.escape(url)}</a>'
                )
                + tail
            )

        text = re.sub(r"(?<![\w\"'=/>])(https?://[^\s<>\"'\x00]+)", autolink, text)

        text = html.escape(text, quote=False)
        text = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", text, flags=re.S)
        text = re.sub(r"~~(?=\S)(.+?)(?<=\S)~~", r"<del>\1</del>", text, flags=re.S)
        text = re.sub(r"(?<![_\w])__(?=\S)(.+?)(?<=\S)__(?![_\w])", r"<strong>\1</strong>", text, flags=re.S)
        text = re.sub(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", text, flags=re.S)

        for tag in ("sub", "sup", "kbd", "mark", "u", "b", "i", "br"):
            text = text.replace(f"&lt;{tag}&gt;", f"<{tag}>")
            text = text.replace(f"&lt;/{tag}&gt;", f"</{tag}>")
            text = text.replace(f"&lt;{tag}/&gt;", f"<{tag}>")

        text = text.replace("\n", "<br>\n")
        for idx, fragment in enumerate(stash):
            text = text.replace(f"\x00{idx}\x00", fragment)
        return text


def plain_text(source: str) -> str:
    text = re.sub(r"```.*?```", " ", source, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[#>*`_~|]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# ──────────────────────────────────────────────────────────────
#  内容装载
# ──────────────────────────────────────────────────────────────


def split_front(text: str) -> tuple[dict, str]:
    text = text.replace("\r\n", "\n")
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    head, body = text[3:end], text[end + 4 :]
    meta: dict[str, str] = {}
    for line in head.split("\n"):
        if ":" not in line:
            continue
        key, _, raw = line.partition(":")
        raw = raw.strip()
        if raw.startswith('"') and raw.endswith('"'):
            try:
                raw = json.loads(raw)
            except json.JSONDecodeError:
                raw = raw[1:-1]
        meta[key.strip()] = raw
    return meta, body.lstrip("\n")


def parse_dt(value: str) -> datetime | None:
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(value.strip(), fmt).replace(tzinfo=timezone.utc).astimezone(CST)
        except (ValueError, AttributeError):
            continue
    return None


def load_posts() -> list[dict]:
    posts: list[dict] = []
    for path in sorted(POSTS_SRC.glob("*.md")):
        meta, body = split_front(path.read_text(encoding="utf-8"))
        if not body.strip():
            continue
        md = Markdown()
        body_html = md.render(body)
        text = plain_text(body)
        updated = parse_dt(meta.get("updated", "")) or parse_dt(meta.get("created", ""))
        words = int(meta.get("words") or 0) or len(text)
        excerpt = text[:170].strip()
        posts.append(
            {
                "slug": meta.get("slug") or path.stem,
                "title": meta.get("title") or path.stem,
                "category": meta.get("category") or "总览",
                "path": meta.get("path") or "总览",
                "updated": updated,
                "created": parse_dt(meta.get("created", "")),
                "words": words,
                "yuque": meta.get("yuque", ""),
                "html": body_html,
                "toc": md.toc,
                "excerpt": excerpt + ("…" if len(text) > 170 else ""),
                "text": text[:3000],
            }
        )
    posts.sort(key=lambda p: (p["updated"] or datetime.min.replace(tzinfo=CST)), reverse=True)
    return posts


# ──────────────────────────────────────────────────────────────
#  模板
# ──────────────────────────────────────────────────────────────

THEME_HEAD = (
    "<script>try{var de=document.documentElement;de.classList.add(\"js\");"
    "if(/[?&]motion=off/.test(location.search))de.classList.add(\"no-motion\");"
    "var q=(location.search.match(/[?&]theme=(dark|light)/)||[])[1];"
    "var t=q||localStorage.getItem('dsh-theme');"
    "if(t!=='dark'&&t!=='light'){t=window.matchMedia('(prefers-color-scheme: dark)').matches"
    "?'dark':'light';}document.documentElement.dataset.theme=t;}catch(e){}</script>"
)

ICON_SEARCH = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/>'
    '<path d="M16 16l4 4"/></svg>'
)
ICON_SUN = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/>'
    '<path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.4 5.4l1.6 1.6'
    'M17 17l1.6 1.6M18.6 5.4L17 7M7 17l-1.6 1.6"/></svg>'
)
ICON_MOON = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M20 14.5A8.2 8.2 0 0 1 9.5 4a8.4 8.4 0 1 0 10.5 10.5z"/></svg>'
)
LOGO = (
    '<svg viewBox="0 0 32 32" width="26" height="26" aria-hidden="true">'
    '<defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#3aa9f0"/><stop offset="1" stop-color="#ff7fb0"/>'
    "</linearGradient></defs>"
    '<path d="M9.2 14 7.4 7.2l6.4 3.6zM22.8 14l1.8-6.8-6.4 3.6z" fill="url(#lg)"/>'
    '<path d="M16 10.6c-4.8 0-7.9 3.2-7.9 7.3 0 4 3.5 6.7 7.9 6.7s7.9-2.7 7.9-6.7c0-4.1-3.1-7.3-7.9-7.3z" fill="url(#lg)"/>'
    '<circle cx="13.1" cy="17.6" r="2.2" fill="#fff"/><circle cx="18.9" cy="17.6" r="2.2" fill="#fff"/>'
    '<circle cx="13.1" cy="18.1" r="1.1" fill="#161d33"/><circle cx="18.9" cy="18.1" r="1.1" fill="#161d33"/>'
    '<path d="M16 20.6l.9 1.1-.9 1.1-.9-1.1z" fill="#fff"/></svg>'
)

# 罗小黑风格的原创小黑猫插画（纯手写 SVG，无外部素材）
CAT_HERO = """<div class="hero-cat" aria-hidden="true">
  <svg class="cat" viewBox="0 0 220 244">
    <defs>
      <linearGradient id="fur" x1="0" y1="0" x2="0.85" y2="1">
        <stop offset="0" stop-color="#2b3155"/><stop offset="1" stop-color="#11142a"/>
      </linearGradient>
      <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
        <stop offset="0" stop-color="#8fd4ff" stop-opacity="0.5"/>
        <stop offset="0.62" stop-color="#ffb6d4" stop-opacity="0.26"/>
        <stop offset="1" stop-color="#ffb6d4" stop-opacity="0"/>
      </radialGradient>
    </defs>
    <circle cx="110" cy="138" r="104" fill="url(#halo)"/>
    <ellipse cx="110" cy="228" rx="58" ry="9" fill="rgba(50,60,110,.16)"/>
    <g class="cat-tail">
      <path d="M164 198c27-3 40-24 33-43-5-15-23-18-31-6" fill="none"
            stroke="url(#fur)" stroke-width="13" stroke-linecap="round"/>
    </g>
    <path d="M110 116c-31 0-53 27-53 60 0 27 23 40 53 40s53-13 53-40c0-33-22-60-53-60z" fill="url(#fur)"/>
    <ellipse cx="84" cy="208" rx="16" ry="9" fill="#1a1f39"/>
    <ellipse cx="136" cy="208" rx="16" ry="9" fill="#1a1f39"/>
    <path d="M110 44c-27 0-46 20-46 45 0 24 20 38 46 38s46-14 46-38c0-25-19-45-46-45z" fill="url(#fur)"/>
    <path d="M71 63 60 26l35 15z" fill="url(#fur)"/>
    <path d="M149 63 160 26l-35 15z" fill="url(#fur)"/>
    <path d="M74 59 68 36l22 9z" fill="#ff9cc0"/>
    <path d="M146 59 152 36l-22 9z" fill="#ff9cc0"/>
    <g class="cat-eyes">
      <ellipse cx="91" cy="80" rx="12.5" ry="13.5" fill="#fff"/>
      <ellipse cx="129" cy="80" rx="12.5" ry="13.5" fill="#fff"/>
      <ellipse cx="91" cy="82" rx="7.6" ry="8.6" fill="#1b2038"/>
      <ellipse cx="129" cy="82" rx="7.6" ry="8.6" fill="#1b2038"/>
      <circle cx="94" cy="77" r="2.8" fill="#dff4ff"/>
      <circle cx="132" cy="77" r="2.8" fill="#dff4ff"/>
    </g>
    <circle cx="68" cy="97" r="7.5" fill="#ff8fc0" opacity=".5"/>
    <circle cx="152" cy="97" r="7.5" fill="#ff8fc0" opacity=".5"/>
    <path d="M110 96l5 4.2-5 4.2-5-4.2z" fill="#ff7fb0"/>
    <path d="M110 104c0 5-6.5 6-8.5 1.6M110 104c0 5 6.5 6 8.5 1.6"
          fill="none" stroke="#41476b" stroke-width="2" stroke-linecap="round"/>
    <path d="M63 92H48M65 101l-14 4M157 92h15M155 101l14 4"
          fill="none" stroke="#4a5074" stroke-width="2" stroke-linecap="round"/>
    <g class="cat-sparkles">
      <path class="sp s1" d="M186 60l2.4 7 7 2.4-7 2.4-2.4 7-2.4-7-7-2.4 7-2.4z" fill="#8fd4ff"/>
      <path class="sp s2" d="M34 118l2 5.8 5.8 2-5.8 2-2 5.8-2-5.8-5.8-2 5.8-2z" fill="#ff9cc0"/>
      <path class="sp s3" d="M172 178l1.6 4.6 4.6 1.6-4.6 1.6-1.6 4.6-1.6-4.6-4.6-1.6 4.6-1.6z" fill="#ffc2da"/>
    </g>
  </svg>
  <span class="cat-bubble" id="catBubble">喵～</span>
</div>"""

FOOTER_CAT = """<div class="footer-cat" aria-hidden="true">
  <svg viewBox="0 0 132 104">
    <defs>
      <linearGradient id="fcf" x1="0" y1="0" x2="0.8" y2="1">
        <stop offset="0" stop-color="#2b3155"/><stop offset="1" stop-color="#12162c"/>
      </linearGradient>
    </defs>
    <path d="M36 46 27 14l26 12z" fill="url(#fcf)"/>
    <path d="M96 46 105 14 79 26z" fill="url(#fcf)"/>
    <path d="M38 43 33 22l18 9z" fill="#ff9cc0"/>
    <path d="M94 43 99 22 81 31z" fill="#ff9cc0"/>
    <path d="M66 26c-24 0-41 17-41 38 0 21 18 34 41 34s41-13 41-34c0-21-17-38-41-38z" fill="url(#fcf)"/>
    <g class="fc-eyes">
      <ellipse cx="49" cy="60" rx="10.5" ry="11.5" fill="#fff"/>
      <ellipse cx="83" cy="60" rx="10.5" ry="11.5" fill="#fff"/>
      <ellipse cx="49" cy="62" rx="6.4" ry="7.4" fill="#1b2038"/>
      <ellipse cx="83" cy="62" rx="6.4" ry="7.4" fill="#1b2038"/>
      <circle cx="51.6" cy="57.4" r="2.3" fill="#dff4ff"/>
      <circle cx="85.6" cy="57.4" r="2.3" fill="#dff4ff"/>
    </g>
    <circle cx="31" cy="76" r="6" fill="#ff8fc0" opacity=".45"/>
    <circle cx="101" cy="76" r="6" fill="#ff8fc0" opacity=".45"/>
    <path d="M66 74l4.2 3.6-4.2 3.6-4.2-3.6z" fill="#ff7fb0"/>
    <path d="M28 68H16M30 76l-11 3M104 68h12M102 76l11 3" fill="none" stroke="#4a5074" stroke-width="2" stroke-linecap="round"/>
    <ellipse cx="50" cy="97" rx="12" ry="6" fill="#1a1f39"/>
    <ellipse cx="82" cy="97" rx="12" ry="6" fill="#1a1f39"/>
  </svg>
</div>"""

PAW = (
    '<svg class="paw" viewBox="0 0 24 24" aria-hidden="true">'
    '<ellipse cx="12" cy="15.6" rx="5.6" ry="4.8" fill="currentColor"/>'
    '<ellipse cx="6" cy="9.4" rx="2.5" ry="3" fill="currentColor"/>'
    '<ellipse cx="10.4" cy="6.4" rx="2.4" ry="2.9" fill="currentColor"/>'
    '<ellipse cx="15.6" cy="6.4" rx="2.4" ry="2.9" fill="currentColor"/>'
    '<ellipse cx="20" cy="9.4" rx="2.5" ry="3" fill="currentColor"/></svg>'
)


def paws(cls: str = "", n: int = 4) -> str:
    return (
        f'<div class="paws {cls}" aria-hidden="true">'
        + "".join(PAW for _ in range(n))
        + "</div>"
    )


def nav(root: str, active: str) -> str:
    items = [("index.html", "首页", "home"), ("notes/index.html", "全部笔记", "notes"), ("about.html", "关于", "about")]
    chunks = []
    for href, label, key in items:
        cls = ' class="active"' if key == active else ""
        chunks.append(f'<a href="{root}{href}"{cls}>{label}</a>')
    links = "".join(chunks)
    return f"""<header class="nav" id="siteNav">
  <a class="brand" href="{root}index.html" aria-label="回到首页">
    <span class="brand-mark">{LOGO}</span>
    <span class="brand-text"><b>{SITE['title']}</b><i>{SITE['subtitle']}</i></span>
  </a>
  <nav class="nav-links">{links}</nav>
  <div class="nav-actions">
    <button class="icon-btn" id="searchBtn" type="button" aria-label="搜索" title="搜索 (Ctrl / ⌘ + K)">{ICON_SEARCH}</button>
    <button class="icon-btn" id="themeBtn" type="button" aria-label="切换深浅色" title="切换深浅色">
      <span class="icon-sun">{ICON_SUN}</span><span class="icon-moon">{ICON_MOON}</span>
    </button>
  </div>
</header>"""


WAVES = """<div class="waves" aria-hidden="true">
  <svg viewBox="0 0 1440 180" preserveAspectRatio="none">
    <path class="w w1" d="M0,96 C180,150 340,52 520,74 C700,96 860,160 1040,140 C1220,120 1330,70 1440,84 L1440,180 L0,180 Z"/>
    <path class="w w2" d="M0,120 C200,80 360,150 560,132 C760,114 900,60 1100,80 C1260,96 1360,140 1440,128 L1440,180 L0,180 Z"/>
    <path class="w w3" d="M0,148 C220,120 380,168 580,156 C780,144 960,110 1160,124 C1300,134 1380,158 1440,152 L1440,180 L0,180 Z"/>
  </svg>
</div>"""


def search_modal() -> str:
    return f"""<div class="search-modal" id="searchModal" hidden>
  <div class="sm-backdrop" data-search-close></div>
  <div class="sm-panel" role="dialog" aria-modal="true" aria-label="站内搜索">
    <div class="sm-input-row">
      <span class="sm-icon">{ICON_SEARCH}</span>
      <input id="searchInput" type="text" placeholder="搜索标题、分类或正文…" autocomplete="off" spellcheck="false">
      <kbd>Esc</kbd>
    </div>
    <div class="sm-results" id="searchResults"></div>
    <div class="sm-foot"><span><kbd>↑</kbd><kbd>↓</kbd> 选择</span><span><kbd>Enter</kbd> 打开</span><span id="searchHint">全文检索</span></div>
  </div>
</div>"""


def shell(title: str, description: str, root: str, body: str, active: str, body_class: str = "", path: str = "") -> str:
    full_title = title if title == SITE["title"] else f"{title} · {SITE['title']}"
    site_json = json.dumps({"title": SITE["title"]}, ensure_ascii=False)
    canon = SITE["url"].rstrip("/") + "/" + path.lstrip("/")
    return f"""<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{html.escape(SITE['title'])}">
<meta property="og:url" content="{html.escape(canon)}">
<link rel="canonical" href="{html.escape(canon)}">
<meta name="theme-color" content="#f4f7ff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0d1128" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{FAVICON}">
{THEME_HEAD}
<link rel="stylesheet" href="{root}assets/style.css">
<script>window.__ROOT__={json.dumps(root)};window.__SITE__={site_json};</script>
</head>
<body class="{body_class}">
<div class="scroll-progress" id="scrollProgress"></div>
{nav(root, active)}
<main class="site-main">
{body}
</main>
{footer(root)}
<button class="to-top" id="toTop" type="button" aria-label="回到顶部">↑</button>
{search_modal()}
<script src="{root}assets/app.js" defer></script>
</body>
</html>"""


def footer(root: str) -> str:
    year = datetime.now(CST).year
    return f"""<footer class="footer">
  <div class="footer-wave" aria-hidden="true">
    <svg viewBox="0 0 1440 60" preserveAspectRatio="none"><path d="M0,32 C240,4 420,56 700,34 C960,14 1180,54 1440,26 L1440,60 L0,60 Z"/></svg>
  </div>
  <div class="footer-inner">
    <div class="footer-brand">
      <span class="brand-mark">{LOGO}</span>
      <div><b>{SITE['title']}</b><p>{SITE['description']}</p></div>
    </div>
    <div class="footer-links">
      <a href="{root}notes/index.html">全部笔记</a>
      <a href="{root}about.html">关于本站</a>
      <a href="{SITE['yuque']}" target="_blank" rel="noopener noreferrer">语雀原站 ↗</a>
      <a href="{root}feed.xml">RSS</a>
    </div>
    <p class="footer-meta">© {year} {html.escape(SITE['author'])} · 由 <code>build.py</code> 生成 · 笔记同步自语雀</p>
  </div>
  {FOOTER_CAT}
</footer>"""


def human_words(n: int) -> str:
    if n >= 10000:
        return f"{n / 10000:.1f} 万字"
    return f"{n} 字"


def fmt_date(dt: datetime | None) -> str:
    return dt.strftime("%Y-%m-%d") if dt else "—"


def post_card(post: dict, root: str, reveal: str = "reveal") -> str:
    return f"""<a class="post-card {reveal}" href="{root}notes/{post['slug']}.html">
  <div class="pc-top"><span class="chip">{html.escape(post['category'])}</span><time>{fmt_date(post['updated'])}</time></div>
  <h3>{html.escape(post['title'])}</h3>
  <p>{html.escape(post['excerpt'])}</p>
  <div class="pc-foot"><span>{human_words(post['words'])}</span><span class="arrow">阅读 →</span></div>
</a>"""


# ──────────────────────────────────────────────────────────────
#  页面
# ──────────────────────────────────────────────────────────────


def build_index(posts: list[dict]) -> str:
    cats: dict[str, int] = {}
    for post in posts:
        cats[post["category"]] = cats.get(post["category"], 0) + 1
    ordered = sorted(cats.items(), key=lambda kv: (-kv[1], kv[0]))
    total_words = sum(p["words"] for p in posts)
    hero = SITE["hero"]

    cat_cards = "".join(
        f"""<a class="cat-card reveal" href="notes/index.html?cat={html.escape(name, quote=True)}">
  <span class="cat-index">{i:02d}</span>
  <span class="cat-name">{html.escape(name)}</span>
  <span class="cat-count">{count} 篇</span>
</a>"""
        for i, (name, count) in enumerate(ordered[:9], 1)
    )

    latest = "".join(post_card(p, "") for p in posts[:9])

    line2 = hero.get("line2", "")
    line2_html = f'<br><span class="grad">{html.escape(line2)}</span>' if line2 else ""
    sub = hero.get("sub", "")
    sub_html = f'<p class="hero-sub">{html.escape(sub)}</p>' if sub else ""
    title_html = (
        f'<span class="grad">{html.escape(hero["line1"])}</span>{line2_html}'
        if line2
        else f'<span class="grad">{html.escape(hero["line1"])}</span>'
    )

    body = f"""<section class="hero">
  <div class="hero-bg" aria-hidden="true">
    <span class="blob b1"></span><span class="blob b2"></span><span class="blob b3"></span>
    <div class="bubbles"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
  </div>
  <div class="hero-inner">
    <p class="hero-kicker"><span class="dot"></span>{html.escape(hero['kicker'])}</p>
    <h1 class="hero-title">{title_html}</h1>
    {sub_html}
    <div class="hero-stats">
      <div><b>{len(posts)}</b><span>篇笔记</span></div>
      <div><b>{len(cats)}</b><span>个分类</span></div>
      <div><b>{total_words / 10000:.1f}万</b><span>字沉淀</span></div>
    </div>
    <div class="hero-actions">
      <a class="btn primary" href="notes/index.html">开始阅读<span>→</span></a>
      <a class="btn ghost" href="{SITE['yuque']}" target="_blank" rel="noopener noreferrer">语雀原站 ↗</a>
    </div>
  </div>
  {CAT_HERO}
  {paws("paws-hero", 4)}
  {WAVES}
</section>

<section class="section">
  <div class="section-head">
    <h2><span class="num">01</span>分类</h2>
    <p>从反序列化到代码审计，按主题归档</p>
  </div>
  <div class="cat-grid">{cat_cards}</div>
</section>

<section class="section">
  <div class="section-head">
    <h2><span class="num">02</span>最近更新</h2>
    <a class="more" href="notes/index.html">全部 {len(posts)} 篇 →</a>
  </div>
  <div class="post-grid">{latest}</div>
</section>"""
    return shell(SITE["title"], SITE["description"], "", body, "home", "page-home")


def build_notes(posts: list[dict]) -> str:
    cats: dict[str, int] = {}
    for post in posts:
        cats[post["category"]] = cats.get(post["category"], 0) + 1
    chips = ['<button class="chip active" data-filter="*">全部 <em>%d</em></button>' % len(posts)]
    for name, count in sorted(cats.items(), key=lambda kv: (-kv[1], kv[0])):
        chips.append(
            f'<button class="chip" data-filter="{html.escape(name, quote=True)}">'
            f"{html.escape(name)} <em>{count}</em></button>"
        )

    rows = []
    for post in posts:
        rows.append(
            f"""<a class="note-row" href="{post['slug']}.html" data-cat="{html.escape(post['category'], quote=True)}" data-title="{html.escape(post['title'].lower(), quote=True)}">
  <span class="nr-date">{post['updated'].strftime('%m-%d') if post['updated'] else '—'}</span>
  <span class="nr-main">
    <span class="nr-title">{html.escape(post['title'])}</span>
    <span class="nr-cat">{html.escape(post['path'])}</span>
  </span>
  <span class="nr-words">{human_words(post['words'])}</span>
</a>"""
        )

    body = f"""<section class="page-head">
  <p class="eyebrow">archive</p>
  <h1>全部笔记</h1>
  <p class="lede">共 <b>{len(posts)}</b> 篇 · 同步自语雀知识库 · 按更新时间排序</p>
  {paws("paws-page", 3)}
</section>

<section class="archive">
  <div class="filters">
    <div class="search-inline">
      <span class="sm-icon">{ICON_SEARCH}</span>
      <input id="noteSearch" type="search" placeholder="筛选标题或分类…" autocomplete="off">
      <span class="result-count" id="noteCount">{len(posts)} 篇</span>
    </div>
    <div class="chips">{''.join(chips)}</div>
  </div>
  <div class="note-list" id="noteList">
    {''.join(rows)}
  </div>
  <p class="empty-hint" id="noteEmpty" hidden>没有匹配的笔记，换个关键词试试。</p>
</section>"""
    return shell("全部笔记", f"{SITE['title']} 的全部笔记归档，共 {len(posts)} 篇。", "../", body, "notes", path="notes/index.html")


def build_post(post: dict, posts: list[dict]) -> str:
    idx = next(i for i, p in enumerate(posts) if p["slug"] == post["slug"])
    newer = posts[idx - 1] if idx > 0 else None
    older = posts[idx + 1] if idx + 1 < len(posts) else None

    toc_items = "".join(
        f'<li class="toc-l{level}"><a href="#{hid}">{html.escape(text)}</a></li>'
        for level, text, hid in post["toc"][:60]
    )
    toc_block = (
        f'<aside class="toc-wrap"><div class="toc" id="toc">'
        f'<p class="toc-title">本页目录</p><ul>{toc_items}</ul>'
        f'<a class="toc-top" href="#top">↑ 回到顶部</a></div></aside>'
        if toc_items
        else ""
    )

    pager = ['<div class="pager">']
    if newer:
        pager.append(
            f'<a class="pager-item prev" href="{newer["slug"]}.html">'
            f'<span>← 更新一篇</span><b>{html.escape(newer["title"])}</b></a>'
        )
    if older:
        pager.append(
            f'<a class="pager-item next" href="{older["slug"]}.html">'
            f'<span>更早一篇 →</span><b>{html.escape(older["title"])}</b></a>'
        )
    pager.append("</div>")

    reading = max(1, round(post["words"] / 450))

    body = f"""<article class="article" id="top">
  <div class="article-head">
    <nav class="crumbs" aria-label="面包屑">
      <a href="../index.html">首页</a><span>/</span>
      <a href="index.html?cat={html.escape(post['category'], quote=True)}">{html.escape(post['category'])}</a>
      <span>/</span><span class="crumb-current">{html.escape(post['path'])}</span>
    </nav>
    <h1>{html.escape(post['title'])}</h1>
    <div class="article-meta">
      <span>{fmt_date(post['updated'])}</span><span class="dot">·</span>
      <span>{human_words(post['words'])}</span><span class="dot">·</span>
      <span>约 {reading} 分钟</span>
      <a class="source" href="{post['yuque']}" target="_blank" rel="noopener noreferrer">语雀原文 ↗</a>
    </div>
  </div>
  <div class="article-body" id="articleBody">
{post['html']}
  </div>
  {''.join(pager)}
</article>
{toc_block}"""
    return shell(post["title"], post["excerpt"], "../", body, "notes", "page-post", path=f"notes/{post['slug']}.html")


def build_about(posts: list[dict]) -> str:
    cats: dict[str, int] = {}
    for post in posts:
        cats[post["category"]] = cats.get(post["category"], 0) + 1
    cat_tags = "".join(
        f'<span class="tag">{html.escape(k)} · {v}</span>'
        for k, v in sorted(cats.items(), key=lambda kv: -kv[1])
    )
    body = f"""<section class="page-head">
  <p class="eyebrow">about</p>
  <h1>关于这座小站</h1>
  <p class="lede">水蓝 × 樱粉 · 纯静态 · 由笔记生成</p>
</section>

<section class="about">
  <div class="about-card reveal">
    <div class="about-mark">{LOGO}</div>
    <h2>你好，我是 {html.escape(SITE['author'])}</h2>
    <p>这里存放我在 Java 安全方向的读书与打靶笔记：反序列化利用链、组件漏洞、代码审计、内存马与 RASP，以及 Web 安全的基础积累。</p>
    <p>所有内容先在语雀里写，然后由 <code>tools/fetch_yuque.py</code> 拉回本地 Markdown，再由 <code>build.py</code> 渲染成这个站点，最后推送到 GitHub Pages。</p>
    <div class="about-links">
      <a class="btn primary" href="{SITE['yuque']}" target="_blank" rel="noopener noreferrer">语雀知识库 ↗</a>
      <a class="btn ghost" href="notes/index.html">浏览 {len(posts)} 篇笔记</a>
    </div>
  </div>

  <div class="about-facts">
    <div class="fact reveal"><span>笔记总数</span><b>{len(posts)}</b></div>
    <div class="fact reveal"><span>分类</span><b>{len(cats)}</b></div>
    <div class="fact reveal"><span>总字数</span><b>{sum(p['words'] for p in posts) / 10000:.1f} 万</b></div>
    <div class="fact reveal"><span>构建方式</span><b>Python 零依赖</b></div>
  </div>

  <div class="about-card reveal">
    <h2>主题分布</h2>
    <div class="tags">{cat_tags}</div>
  </div>
</section>"""
    return shell("关于本站", "关于本站与作者，以及笔记的写作与发布流程。", "../", body, "about", path="about.html")


def build_404() -> str:
    body = f"""<section class="notfound">
  <p class="nf-code">404</p>
  <h1>这一页被小黑瞬移走了</h1>
  <p>链接可能已经漂走，回首页重新找找吧。</p>
  <div class="cat-stand">{CAT_HERO}</div>
  <a class="btn primary" href="">回到首页</a>
</section>"""
    return shell("页面不存在", "页面不存在", "", body, "")


def build_feed(posts: list[dict]) -> str:
    items = []
    for post in posts[:25]:
        link = f"{SITE['url']}/notes/{post['slug']}.html"
        date = (post["updated"] or datetime.now(CST)).strftime("%a, %d %b %Y %H:%M:%S +0800")
        items.append(
            f"""<item>
  <title>{html.escape(post['title'])}</title>
  <link>{link}</link>
  <guid isPermaLink="true">{link}</guid>
  <pubDate>{date}</pubDate>
  <category>{html.escape(post['category'])}</category>
  <description>{html.escape(post['excerpt'])}</description>
</item>"""
        )
    return f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0"><channel>
  <title>{html.escape(SITE['title'])}</title>
  <link>{SITE['url']}</link>
  <description>{html.escape(SITE['description'])}</description>
  <language>zh-CN</language>
  <lastBuildDate>{datetime.now(CST).strftime('%a, %d %b %Y %H:%M:%S +0800')}</lastBuildDate>
{''.join(items)}
</channel></rss>"""


def build_sitemap(posts: list[dict]) -> str:
    urls = [f"{SITE['url']}/", f"{SITE['url']}/notes/", f"{SITE['url']}/about.html"]
    urls += [f"{SITE['url']}/notes/{p['slug']}.html" for p in posts]
    entries = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"{entries}</urlset>"
    )


# ──────────────────────────────────────────────────────────────
#  主流程
# ──────────────────────────────────────────────────────────────


def main() -> None:
    posts = load_posts()
    if not posts:
        raise SystemExit("content/posts/ 里没有可用的 Markdown，先跑 tools/fetch_yuque.py。")

    if DIST.exists():
        shutil.rmtree(DIST, ignore_errors=True)
        if DIST.exists():
            # Windows: dist 可能被本地 http 预览服务占用，逐个删掉即可
            for child in DIST.iterdir():
                if child.is_dir():
                    shutil.rmtree(child, ignore_errors=True)
                else:
                    try:
                        child.unlink()
                    except OSError:
                        pass
    (DIST / "notes").mkdir(parents=True)
    shutil.copytree(THEME, DIST / "assets")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")

    (DIST / "index.html").write_text(build_index(posts), encoding="utf-8")
    (DIST / "notes" / "index.html").write_text(build_notes(posts), encoding="utf-8")
    for post in posts:
        (DIST / "notes" / f"{post['slug']}.html").write_text(build_post(post, posts), encoding="utf-8")
    (DIST / "about.html").write_text(build_about(posts), encoding="utf-8")
    (DIST / "404.html").write_text(build_404(), encoding="utf-8")
    (DIST / "feed.xml").write_text(build_feed(posts), encoding="utf-8")
    (DIST / "sitemap.xml").write_text(build_sitemap(posts), encoding="utf-8")

    search = [
        {
            "t": p["title"],
            "c": p["category"],
            "u": f"notes/{p['slug']}.html",
            "d": fmt_date(p["updated"]),
            "e": p["excerpt"],
            "x": p["text"],
        }
        for p in posts
    ]
    (DIST / "assets" / "search.json").write_text(
        json.dumps(search, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )

    total = sum(p["words"] for p in posts)
    print(f"✓ 生成 {len(posts)} 篇笔记 · {len(set(p['category'] for p in posts))} 个分类 · {total} 字")
    print(f"✓ 输出目录: {DIST}")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    main()