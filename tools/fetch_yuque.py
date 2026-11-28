#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""语雀公开知识库 -> Markdown 抓取工具（仅标准库，无需 pip）

用法：
    python tools/fetch_yuque.py                     # 抓取默认知识库 jiangyueshi-xoot8/eptvim
    python tools/fetch_yuque.py 用户名/知识库slug    # 抓取指定知识库
    python tools/fetch_yuque.py --force             # 忽略缓存，全部重新抓取

产物：
    content/posts/<doc_slug>.md   每篇笔记（带 front matter）
    content/yuque.json            知识库元信息

说明：只读取「公开」知识库的公开文档；缓存放在 tools/.yuque-cache/，可以随时删除。
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://www.yuque.com"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "content" / "posts"
CACHE_DIR = ROOT / "tools" / ".yuque-cache"

DEFAULT_BOOK = "jiangyueshi-xoot8/eptvim"


def log(msg: str) -> None:
    print(msg, flush=True)


def fetch(url: str, referer: str | None = None, tries: int = 4) -> str:
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": UA,
                    "Accept": "application/json, text/html, */*",
                    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                    "X-Requested-With": "XMLHttpRequest",
                    "Referer": referer or BASE + "/",
                },
            )
            with urllib.request.urlopen(req, timeout=45) as resp:
                return resp.read().decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001
            last = exc
            if attempt < tries - 1:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"请求失败: {url}\n{last}")


def fetch_book(namespace: str, book_slug: str) -> dict:
    """页面里带 window.appData，含整本书的目录树。"""
    page_url = f"{BASE}/{namespace}/{book_slug}"
    html_text = fetch(page_url)
    match = re.search(r'decodeURIComponent\("([^"]+)"\)', html_text)
    if not match:
        raise SystemExit("未在语雀页面中找到 appData，页面结构可能已变化。")
    app = json.loads(urllib.parse.unquote(match.group(1)))
    book = app.get("book") or {}
    if not book.get("toc"):
        raise SystemExit("知识库目录为空或未公开。")
    book["_page_url"] = page_url
    book["_owner"] = (app.get("group") or {}).get("name") or namespace
    book["_owner_avatar"] = (app.get("group") or {}).get("avatar_url") or ""
    book["_namespace"] = namespace
    return book


def walk_toc(toc: list[dict]) -> list[dict]:
    """按 level 维护标题栈，得到每篇文档所属的分类路径。"""
    entries: list[dict] = []
    stack: list[tuple[int, str]] = []
    for item in toc:
        level = int(item.get("level") or 0)
        while stack and stack[-1][0] >= level:
            stack.pop()
        if item.get("type") != "DOC":
            stack.append((level, item.get("title") or "未命名"))
            continue
        entries.append(
            {
                "slug": item.get("url") or "",
                "title": item.get("title") or "无标题文档",
                "doc_id": item.get("doc_id") or item.get("id"),
                "path": [title for _, title in stack],
            }
        )
    return entries


def clean_body(sourcecode: str, title: str) -> str:
    body = sourcecode.replace("\r\n", "\n").replace("\r", "\n")
    body = body.lstrip("\ufeff").strip("\n")
    # 去掉与标题重复的首行 H1
    lines = body.split("\n")
    if lines:
        head = lines[0].strip()
        if head.startswith("# ") and head[2:].strip() == title.strip():
            lines = lines[1:]
            while lines and not lines[0].strip():
                lines = lines[1:]
    return "\n".join(lines).strip("\n") + "\n"


def iso(dt: str | None) -> str:
    if not dt:
        return ""
    return dt.replace("T", " ").replace("Z", "")[:16]


def yaml_str(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    force = "--force" in sys.argv
    book_ref = args[0] if args else DEFAULT_BOOK
    if "/" not in book_ref:
        raise SystemExit("知识库参数格式应为 用户名/知识库slug，例如 jiangyueshi-xoot8/eptvim")
    namespace, book_slug = book_ref.split("/", 1)

    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    log(f"→ 读取知识库目录 {BASE}/{namespace}/{book_slug}")
    book = fetch_book(namespace, book_slug)
    entries = walk_toc(book["toc"])
    entries = [e for e in entries if e["slug"]]
    log(f"  目录共 {len(entries)} 篇文档，book_id={book.get('id')}")

    index: list[dict] = []
    skipped: list[dict] = []
    for i, entry in enumerate(entries, 1):
        slug = entry["slug"]
        cache = CACHE_DIR / f"{slug}.json"
        data = None
        if cache.exists() and not force:
            try:
                data = json.loads(cache.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                data = None
        if data is None:
            doc_url = (
                f"{BASE}/api/docs/{slug}?book_id={book.get('id')}"
                "&merge_dynamic_data=false&mode=markdown"
            )
            try:
                raw = fetch(doc_url, referer=f"{BASE}/{namespace}/{book_slug}/{slug}")
            except Exception as exc:  # noqa: BLE001
                skipped.append({"slug": slug, "title": entry["title"], "reason": str(exc)})
                log(f"[{i:>2}/{len(entries)}] 跳过（无公开权限）{entry['title']}")
                continue
            payload = json.loads(raw)
            data = payload.get("data") or {}
            cache.write_text(
                json.dumps(data, ensure_ascii=False), encoding="utf-8"
            )
            time.sleep(0.3)

        title = (data.get("title") or entry["title"]).strip()
        sourcecode = data.get("sourcecode") or ""
        body = clean_body(sourcecode, title) if sourcecode.strip() else "> 这篇笔记目前还没有正文。\n"
        path = entry["path"]
        category = path[0] if path else "总览"
        words = data.get("word_count") or len(re.sub(r"[\s#*`>\-|]", "", body))
        doc_url = f"{BASE}/{namespace}/{book_slug}/{slug}"

        front = [
            "---",
            f"title: {yaml_str(title)}",
            f"slug: {slug}",
            f"doc_id: {entry.get('doc_id') or ''}",
            f"category: {yaml_str(category)}",
            f"path: {yaml_str(' / '.join(path) if path else '总览')}",
            f"created: {iso(data.get('created_at'))}",
            f"updated: {iso(data.get('content_updated_at') or data.get('published_at'))}",
            f"words: {words}",
            f"yuque: {doc_url}",
            "---",
            "",
        ]
        (POSTS_DIR / f"{slug}.md").write_text("\n".join(front) + body, encoding="utf-8")
        index.append({"slug": slug, "title": title, "category": category})

        log(f"[{i:>2}/{len(entries)}] {title}  ({words} 字)")

    meta = {
        "name": book.get("name") or book_slug,
        "description": book.get("description") or "",
        "owner": book.get("_owner"),
        "avatar": book.get("_owner_avatar"),
        "url": book.get("_page_url"),
        "namespace": namespace,
        "book_slug": book_slug,
        "book_id": book.get("id"),
        "doc_count": len(index),
        "skipped": skipped,
        "synced_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    (ROOT / "content" / "yuque.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    log(f"✓ 完成：{len(index)} 篇 -> content/posts/，跳过 {len(skipped)} 篇私有文档")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    main()