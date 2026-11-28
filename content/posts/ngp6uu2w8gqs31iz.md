---
title: "路径限制绕过"
slug: ngp6uu2w8gqs31iz
doc_id: 268073061
category: "漏洞研究"
path: "漏洞研究 / 文件上传"
created: 2026-05-01 03:27
updated: 2026-05-01 03:37
words: 844
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/ngp6uu2w8gqs31iz
---
# 解析绕过
现在有一个正则，限制了api访问的路径

```plain
auth-pattern: "^/api/v2/preview/[A-Za-z]+.*?/download$"
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777606291308-219ebc09-bb8a-4848-a88f-148f8c7ac22b.png)

我们需要访问upload这个api

如果目标配置了filter，且filter中存在逻辑漏洞，那么我们就可以利用Filter和Controller对路径解析处理的不同去绕过正则

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777606438673-848e515a-42e7-4149-a752-81f5613aaeff.png)

```plain
private String buildAuthCandidate(HttpServletRequest request) {
      String query = request.getQueryString();
      return query != null && !query.isEmpty() ? request.getRequestURI() + "?" + query : request.getRequestURI();
   }

```

此处会将我们的URL和查询参数拼接到一块

所以我们可以构造一个这样的访问路径

```plain
/api/v2/preview/admin/sync/upload?path=1anything/download
```

路径的尾部是download，正则中.*?会全部匹配admin/sync/upload?path=1anything这一串，正好绕过了正则

之后请求进入Controller，而Springboot的Controller会忽略请求中的查询参数，最终我们的请求就变成了/api/v2/preview/admin/sync/upload，从而绕过了正则限制访问敏感api
