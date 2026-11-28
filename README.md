# 月笔记 · water notes

把语雀知识库 [javaSec](https://www.yuque.com/jiangyueshi-xoot8/eptvim) 转成一个纯静态、水色系（aqua / watercolor）的个人博客，直接发布在 GitHub Pages 上。

- **零依赖**：只用 Python 3 标准库，不需要 Node、npm、Jekyll、Hugo。
- **内容来自语雀**：`tools/fetch_yuque.py` 抓取公开笔记的 Markdown 原文，`build.py` 渲染成 HTML。
- **水色系 UI**：三层水波渐变背景 + 玻璃拟态卡片 + 上浮气泡 + 动态水位线；支持亮/暗色、移动端、打印。
- **自带功能**：分类归档、标签筛选、站内搜索（⌘/Ctrl + K）、文章目录滚动高亮、代码块复制、阅读进度条、RSS、sitemap、404 页。

---

## 目录结构

```
blog/
├─ build.py                 # 静态站点生成器（Markdown → HTML）
├─ theme/                   # 主题源码，构建时复制到 dist/assets
│  ├─ style.css             # 水色系样式（约 1900 行）
│  └─ app.js                # 主题切换 / 搜索 / 目录高亮 / 复制 / 动效
├─ content/
│  ├─ site.json             # 站点文案与元信息（标题、作者、首页标语）
│  ├─ yuque.json            # 语雀目录快照（分类树 + 跳过列表）
│  └─ posts/*.md            # 84 篇笔记，front matter 里带分类路径
├─ tools/
│  └─ fetch_yuque.py        # 语雀抓取器（带本地缓存）
├─ .github/workflows/pages.yml  # 推送到 main 后自动构建 + 发布
└─ dist/                    # 构建产物（已 gitignore）
```

## 本地预览

```bash
# 1. 生成站点
python build.py            # Windows: 先 set PYTHONUTF8=1 再运行

# 2. 起一个本地服务（不要直接双击 html，搜索功能要用 fetch）
cd dist && python -m http.server 8000
# 打开 http://127.0.0.1:8000
```

构建成功会打印：

```
✓ 生成 84 篇笔记 · 13 个分类 · 884112 字
✓ 输出目录: .../blog/dist
```

## 同步语雀笔记

```bash
python tools/fetch_yuque.py            # 增量：命中 tools/.yuque-cache 就不再请求
python tools/fetch_yuque.py --force    # 全量重抓
python tools/fetch_yuque.py <namespace>/<book_slug>   # 换成别的知识库
```

- 只用公开接口：`/api/docs/{slug}?book_id=...&mode=markdown`，拿到的是 Markdown 原文。
- 私有 / 加密文档会返回 401/404，脚本会自动跳过，并把 slug 记到 `content/yuque.json` 的 `skipped` 里。
- 抓完会重写 `content/posts/*.md`，front matter 形如：

```yaml
---
title: "web安全"
slug: 3462cf7781bac1cfac12668cdfaa788c
category: 渗透
path: [渗透, 渗透]
created: 2026-11-27
updated: 2026-11-27
words: 174969
yuque: https://www.yuque.com/...
---
```

想手写文章也行：在 `content/posts/` 里新建 `.md`，文件名即 URL slug，`category` 决定归档分类。

## 发布到 GitHub Pages

1. 在 GitHub 新建仓库，仓库名建议就用 **`<你的用户名>.github.io`**（例如 `jiangyueshi-xoot8.github.io`），这样站点直接挂在 `https://jiangyueshi-xoot8.github.io/`。
2. 把本目录（`blog/` 里的全部文件）推到该仓库的 `main` 分支。
3. 仓库 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**。
4. 之后的每次 `git push` 都会触发 `.github/workflows/pages.yml`：抓语雀 → 构建 → 发布。
   工作流里还留了一个每天 04:00 的定时任务，语雀有新笔记时会自动更新站点。

> 站点内部链接全部是**相对路径**，所以放到子路径仓库（例如 `https://name.github.io/blog/`）也能正常访问；只需把 `content/site.json` 里的 `url` 改成实际地址，RSS / sitemap 才是对的。

## 定制

`content/site.json`：

```json
{
  "title": "月笔记",
  "subtitle": "javaSec · security notes",
  "description": "站点描述（会写进 meta / RSS）",
  "author": "moon",
  "url": "https://jiangyueshi-xoot8.github.io",
  "github": "https://github.com/jiangyueshi-xoot8",
  "yuque": "https://www.yuque.com/jiangyueshi-xoot8/eptvim",
  "hero": {
    "kicker": "water · notes",
    "line1": "把漏洞，",
    "line2": "读成一片水色。",
    "sub": "反序列化 · 利用链 · 代码审计 · 内存马 · RASP"
  }
}
```

改完重新 `python build.py` 即可。

配色集中在 `theme/style.css` 顶部的 `:root` / `[data-theme="dark"]`：`--aqua`、`--bg`、`--card-a/b/c`、`--ink`、`--line` 等，改这几行就能整体换色。

### URL 参数

| 参数 | 作用 |
| --- | --- |
| `?theme=dark` / `?theme=light` | 强制某一配色（也会写进 localStorage） |
| `?motion=off` | 关闭全部动效（截图、投影、低配设备友好） |
| `?cat=渗透` | 打开归档页并预选某个分类 |

## 快捷键

- `⌘/Ctrl + K` 或点右上角放大镜：站内搜索（标题 / 分类 / 摘要 + 每篇正文前 3000 字，索引约 260 KB）
- `↑ ↓` 选择结果，`Enter` 打开，`Esc` 关闭

## 说明

- 站点内容版权归原作者（moon）所有，语雀是源站，每篇文章页右上角都留了「语雀原文」入口。
- 生成器对 Markdown 做了容错：标题锚点、表格、嵌套列表、任务列表、图片、裸 URL 自动链接、`<sub>`/`<kbd>` 等内联 HTML 白名单都在支持范围内。

---

主题：水色系 · 生成器：`build.py`（Python 标准库）· 内容：语雀 javaSec