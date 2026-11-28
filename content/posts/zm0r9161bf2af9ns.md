---
title: "FastJson"
slug: zm0r9161bf2af9ns
doc_id: 285645874
category: "工具"
path: "工具"
created: 2026-09-18 08:20
updated: 2026-09-18 11:50
words: 3203
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/zm0r9161bf2af9ns
---
# <font style="color:rgb(31, 35, 40);">FastjsonExpToolkit</font>
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1789732195877-5663adc8-bfa8-4aa4-80c2-1f4d2e65ee05.png)

## 项目地址
```java
https://github.com/1diot9/FastjsonExpToolkit
```

## 功能
### <font style="color:rgb(31, 35, 40);">探测</font>
+ **<font style="color:rgb(31, 35, 40);">识别 → 版本 → 期望类</font>**<font style="color:rgb(31, 35, 40);">：可按开关组合按序执行；识别非 Fastjson 时自动跳过后续两步</font>
+ **<font style="color:rgb(31, 35, 40);">依赖探测</font>**<font style="color:rgb(31, 35, 40);">：同页独立阶段，可单独发起；默认 Character 报错回显，可选 DNS Locale</font>
+ <font style="color:rgb(31, 35, 40);">共用目标 URL / Headers / 超时等；期望类可填贴近业务的</font><font style="color:rgb(31, 35, 40);"> </font>`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">base_body</font>`
+ <font style="color:rgb(31, 35, 40);">结果按 Tab 展示得分、证据、建议与原始 JSON</font>

### <font style="color:rgb(31, 35, 40);">证明 PoC</font>
<font style="color:rgb(31, 35, 40);">四个 Tab，均可「仅生成」或「POST 到目标」，并支持叠加 WAF 变换：</font>

| **<font style="color:rgb(31, 35, 40);">Tab</font>** | **<font style="color:rgb(31, 35, 40);">说明</font>** |
| --- | --- |
| <font style="color:rgb(31, 35, 40);">≤1.2.47 缓存绕过</font> | <font style="color:rgb(31, 35, 40);">JNDI / BCEL / C3P0 / MyBatis / H2 等；可选回显、内存马、getter 触发</font> |
| <font style="color:rgb(31, 35, 40);">≤1.2.68 AutoCloseable</font> | <font style="color:rgb(31, 35, 40);">写/截断文件、commons-io、读文件、JDBC 等</font> |
| <font style="color:rgb(31, 35, 40);">≤1.2.80 Exception</font> | <font style="color:rgb(31, 35, 40);">多步缓存链（需共享 ParserConfig）</font> |
| <font style="color:rgb(31, 35, 40);">CVE-2026-16723（1.2.68–1.2.83）</font> | <font style="color:rgb(31, 35, 40);">jar:http / fd-cache；回显或内存马；靶场用 1.2.83</font> |


### <font style="color:rgb(31, 35, 40);">WAF 绕过</font>
<font style="color:rgb(31, 35, 40);">对已有 Fastjson JSON payload 做本地变换：</font>

+ <font style="color:rgb(31, 35, 40);">模式：</font>`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">variants</font>`<font style="color:rgb(31, 35, 40);">（每种变换各出一份）/</font><font style="color:rgb(31, 35, 40);"> </font>`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">stack</font>`<font style="color:rgb(31, 35, 40);">（顺序叠加）</font>
+ <font style="color:rgb(31, 35, 40);">变换：unicode / hex /</font><font style="color:rgb(31, 35, 40);"> </font>`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">\u+</font>`<font style="color:rgb(31, 35, 40);">、多逗号、key</font><font style="color:rgb(31, 35, 40);"> </font>`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">_</font>`<font style="color:rgb(31, 35, 40);">/</font>`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">-</font>`<font style="color:rgb(31, 35, 40);">、填充、URL 编码等</font>

<font style="color:rgb(31, 35, 40);">PoC 页各生成 Tab 内也可勾选同一套技巧。</font>

### <font style="color:rgb(31, 35, 40);">靶场</font>
<font style="color:rgb(31, 35, 40);">识别本机 Docker / Compose，按需启动 </font>`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">lab/</font>`<font style="color:rgb(31, 35, 40);"> 下指纹、版本、gadget、CVE 等复现环境；可改主机端口</font>

<font style="color:rgb(31, 35, 40);"></font>

<font style="color:rgb(31, 35, 40);"></font>

# <font style="color:rgb(31, 35, 40);">FastjsonExploit</font>
## <font style="color:rgb(31, 35, 40);">项目地址</font>
```java
https://github.com/c0ny1/FastjsonExploit
```

## 功能
<font style="color:rgb(31, 35, 40);">FastjsonExploit是一个Fastjson漏洞快速漏洞利用框架，主要功能如下：</font>

1. <font style="color:rgb(31, 35, 40);">一键生成利用payload，并启动所有利用环境。</font>
2. <font style="color:rgb(31, 35, 40);">管理Fastjson各种payload（当然是立志整理所有啦，目前6个类，共11种利用及绕过）</font>
