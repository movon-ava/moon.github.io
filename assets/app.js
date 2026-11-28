/* 月笔记 · 交互脚本（无依赖） */
(function () {
  "use strict";

  var ROOT = window.__ROOT__ || "";
  var doc = document;
  var html = doc.documentElement;

  /* ---------- 主题 ---------- */
  var KEY = "dsh-theme";
  function applyTheme(mode) {
    html.dataset.theme = mode;
    try { localStorage.setItem(KEY, mode); } catch (e) {}
    var meta = doc.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", mode === "dark" ? "#04161d" : "#eaf9fc");
  }
  var themeBtn = doc.getElementById("themeBtn");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = html.dataset.theme === "dark" ? "light" : "dark";
      applyTheme(next);
    });
  }
  html.dataset.theme = html.dataset.theme || "light";

  /* ---------- 导航 / 进度条 / 回顶 ---------- */
  var nav = doc.getElementById("siteNav");
  var bar = doc.getElementById("scrollProgress");
  var toTop = doc.getElementById("toTop");
  var ticking = false;

  function onScroll() {
    var y = window.scrollY || doc.documentElement.scrollTop;
    if (nav) nav.classList.toggle("scrolled", y > 12);
    if (toTop) toTop.classList.toggle("show", y > 600);
    if (bar) {
      var max = doc.documentElement.scrollHeight - window.innerHeight;
      bar.style.width = (max > 0 ? Math.min(100, (y / max) * 100) : 0) + "%";
    }
    ticking = false;
  }
  window.addEventListener("scroll", function () {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(onScroll);
    }
  }, { passive: true });
  onScroll();

  if (toTop) {
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  /* ---------- 入场动画 ---------- */
  var reveals = doc.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && reveals.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -12% 0px", threshold: 0.06 });
    reveals.forEach(function (el, i) {
      el.style.transitionDelay = Math.min(i % 4, 3) * 35 + "ms";
      io.observe(el);
    });
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }
  // 兜底：动画/观察器失效时也要能看到内容
  setTimeout(function () {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }, 900);

  /* ---------- 复制代码 ---------- */
  doc.addEventListener("click", function (event) {
    var btn = event.target.closest(".code-copy");
    if (!btn) return;
    var block = btn.closest(".code-block");
    var code = block && block.querySelector("code");
    if (!code) return;
    var text = code.textContent;
    var done = function () {
      btn.textContent = "已复制";
      btn.classList.add("done");
      setTimeout(function () {
        btn.textContent = "复制";
        btn.classList.remove("done");
      }, 1600);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { fallback(text, done); });
    } else {
      fallback(text, done);
    }
  });

  function fallback(text, done) {
    var area = doc.createElement("textarea");
    area.value = text;
    area.style.position = "fixed";
    area.style.opacity = "0";
    doc.body.appendChild(area);
    area.select();
    try { doc.execCommand("copy"); done(); } catch (e) {}
    doc.body.removeChild(area);
  }

  /* ---------- 目录高亮 ---------- */
  var toc = doc.getElementById("toc");
  var body = doc.getElementById("articleBody");
  if (toc && body && "IntersectionObserver" in window) {
    var links = Array.prototype.slice.call(toc.querySelectorAll("a[href^='#']"));
    var map = {};
    links.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var heads = body.querySelectorAll("h2[id], h3[id]");
    var current = null;
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var link = map[entry.target.id];
        if (!link || link === current) return;
        if (current) current.classList.remove("active");
        current = link;
        current.classList.add("active");
        if (current.offsetTop < toc.scrollTop || current.offsetTop > toc.scrollTop + toc.clientHeight - 40) {
          toc.scrollTop = Math.max(0, current.offsetTop - toc.clientHeight / 3);
        }
      });
    }, { rootMargin: "-72px 0px -68% 0px", threshold: 0 });
    heads.forEach(function (h) { spy.observe(h); });
  }

  /* ---------- 归档页筛选 ---------- */
  var list = doc.getElementById("noteList");
  if (list) {
    var rows = Array.prototype.slice.call(list.querySelectorAll(".note-row"));
    var chips = Array.prototype.slice.call(doc.querySelectorAll(".chips .chip"));
    var search = doc.getElementById("noteSearch");
    var countEl = doc.getElementById("noteCount");
    var emptyEl = doc.getElementById("noteEmpty");
    var activeCat = "*";
    var params = new URLSearchParams(window.location.search);
    var preset = params.get("cat");
    if (preset) {
      chips.forEach(function (c) {
        if (c.dataset.filter === preset) {
          chips.forEach(function (x) { x.classList.remove("active"); });
          c.classList.add("active");
          activeCat = preset;
        }
      });
    }

    function apply() {
      var q = (search && search.value || "").trim().toLowerCase();
      var shown = 0;
      rows.forEach(function (row) {
        var okCat = activeCat === "*" || row.dataset.cat === activeCat;
        var okText = !q || (row.dataset.title || "").indexOf(q) >= 0 || (row.dataset.cat || "").toLowerCase().indexOf(q) >= 0;
        var show = okCat && okText;
        row.style.display = show ? "" : "none";
        if (show) shown++;
      });
      if (countEl) countEl.textContent = shown + " 篇";
      if (emptyEl) emptyEl.hidden = shown > 0;
    }

    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        chips.forEach(function (c) { c.classList.remove("active"); });
        chip.classList.add("active");
        activeCat = chip.dataset.filter || "*";
        apply();
      });
    });
    if (search) {
      var timer = null;
      search.addEventListener("input", function () {
        clearTimeout(timer);
        timer = setTimeout(apply, 90);
      });
    }
    apply();
  }

  /* ---------- 站内搜索 ---------- */
  var modal = doc.getElementById("searchModal");
  var input = doc.getElementById("searchInput");
  var results = doc.getElementById("searchResults");
  var searchBtn = doc.getElementById("searchBtn");
  var cache = null;
  var items = [];
  var cursor = 0;

  function openSearch() {
    if (!modal) return;
    modal.hidden = false;
    doc.body.style.overflow = "hidden";
    if (input) {
      input.value = "";
      setTimeout(function () { input.focus(); }, 20);
    }
    loadIndex();
    render("");
  }

  function closeSearch() {
    if (!modal) return;
    modal.hidden = true;
    doc.body.style.overflow = "";
  }

  function loadIndex() {
    if (cache || !results) return;
    fetch(ROOT + "assets/search.json")
      .then(function (res) { return res.json(); })
      .then(function (data) {
        cache = data;
        items = data;
      })
      .catch(function () {
        if (results) results.innerHTML = '<p class="sm-empty">索引加载失败，请刷新重试。</p>';
      });
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  function mark(text, q) {
    var safe = escapeHtml(text);
    if (!q) return safe;
    var idx = safe.toLowerCase().indexOf(q.toLowerCase());
    if (idx < 0) return safe;
    return safe.slice(0, idx) + "<mark>" + safe.slice(idx, idx + q.length) + "</mark>" + safe.slice(idx + q.length);
  }

  function render(q) {
    if (!results) return;
    if (!cache) {
      results.innerHTML = '<p class="sm-empty">正在读取索引…</p>';
      return;
    }
    var query = q.trim().toLowerCase();
    var matched = cache.filter(function (item) {
      if (!query) return true;
      return (item.t + " " + item.c + " " + item.e + " " + item.x).toLowerCase().indexOf(query) >= 0;
    }).sort(function (a, b) {
      function score(item) {
        var s = 0;
        if (item.t.toLowerCase().indexOf(query) >= 0) s += 10;
        if (item.c.toLowerCase().indexOf(query) >= 0) s += 4;
        if (item.e.toLowerCase().indexOf(query) >= 0) s += 2;
        return s;
      }
      return score(b) - score(a);
    });

    if (!matched.length) {
      results.innerHTML = '<p class="sm-empty">没有找到「' + escapeHtml(q) + '」相关的笔记。</p>';
      return;
    }
    cursor = 0;
    results.innerHTML = matched.slice(0, 30).map(function (item, i) {
      return '<a class="sm-item' + (i === 0 ? " active" : "") + '" href="' + ROOT + item.u + '">' +
        '<span class="sm-title">' + mark(item.t, q) + "</span>" +
        '<span class="sm-meta">' + escapeHtml(item.c) + " · " + escapeHtml(item.d) + "</span>" +
        "</a>";
    }).join("");
  }

  function moveCursor(step) {
    if (!results) return;
    var nodes = results.querySelectorAll(".sm-item");
    if (!nodes.length) return;
    cursor = (cursor + step + nodes.length) % nodes.length;
    nodes.forEach(function (n) { n.classList.remove("active"); });
    nodes[cursor].classList.add("active");
    nodes[cursor].scrollIntoView({ block: "nearest" });
  }

  if (searchBtn) searchBtn.addEventListener("click", openSearch);
  if (modal) {
    modal.addEventListener("click", function (event) {
      if (event.target.hasAttribute("data-search-close")) closeSearch();
    });
  }
  if (input) {
    var debounce = null;
    input.addEventListener("input", function () {
      clearTimeout(debounce);
      var value = input.value;
      debounce = setTimeout(function () { render(value); }, 70);
    });
    input.addEventListener("keydown", function (event) {
      if (event.key === "ArrowDown") { event.preventDefault(); moveCursor(1); }
      if (event.key === "ArrowUp") { event.preventDefault(); moveCursor(-1); }
      if (event.key === "Enter") {
        var active = results && results.querySelector(".sm-item.active");
        if (active) window.location.href = active.getAttribute("href");
      }
    });
  }

  doc.addEventListener("keydown", function (event) {
    var key = event.key.toLowerCase();
    if ((event.metaKey || event.ctrlKey) && key === "k") {
      event.preventDefault();
      if (modal && !modal.hidden) closeSearch(); else openSearch();
    }
    if (key === "escape" && modal && !modal.hidden) closeSearch();
  });
})();
/* ---------- 罗小黑：小黑猫的互动 ---------- */
(function () {
  var cat = document.querySelector(".hero-cat");
  if (!cat) return;
  var bubble = document.getElementById("catBubble");
  var lines = [
    "喵～",
    "瞬移！",
    "这里的水色好看吗",
    "看代码累了就歇会儿",
    "喵喵喵？",
    "抓到一只野生读者",
    "别怕，我只是路过",
    "点我干嘛，我又不会讲利用链"
  ];
  var index = -1;
  var timer = null;

  function speak() {
    if (!bubble) return;
    var next = index;
    while (next === index && lines.length > 1) {
      next = Math.floor(Math.random() * lines.length);
    }
    index = next;
    bubble.textContent = lines[index];
    cat.classList.add("talk");
    clearTimeout(timer);
    timer = setTimeout(function () { cat.classList.remove("talk"); }, 2200);
  }

  cat.addEventListener("click", function () {
    cat.classList.remove("hop");
    void cat.offsetWidth;
    cat.classList.add("hop");
    speak();
    setTimeout(function () { cat.classList.remove("hop"); }, 640);
  });

  cat.addEventListener("mouseenter", speak);
  cat.addEventListener("keydown", function (event) {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      cat.click();
    }
  });

  if (!cat.hasAttribute("tabindex")) cat.setAttribute("tabindex", "0");
  cat.setAttribute("role", "button");
  cat.setAttribute("aria-label", "和小黑打个招呼");
})();