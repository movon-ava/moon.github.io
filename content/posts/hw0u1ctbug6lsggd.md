---
title: "2026 MoeCTF 巧乐兹"
slug: hw0u1ctbug6lsggd
doc_id: 285476463
category: "WP"
path: "WP / 2026"
created: 2026-09-17 01:57
updated: 2026-09-17 02:17
words: 1166
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/hw0u1ctbug6lsggd
---
看题目提示可以确定是一个FastJson，跑得快是FastJson的标语![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1789610340726-99089a47-acdc-41d6-9c0e-0c2041893e7f.png)

# 分析
分析下源码，先看FastJson的配置

配置了FastJsonHttpMessageConverter，所以我们可以通过JSON请求去传入我们的恶意payload

并且还配置了addAccept，这意味着所有com.example.demo下的所有类都可以通过@type去实例化

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1789610440367-49dbb0ce-a1cd-4940-970c-32db49abb663.png)

接下来去寻找sink点

MetricDTO类中的setValueByCommand方法可以进行命令执行，并且还是setter方法

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1789610632189-4e7503b2-b15a-4053-a9eb-593d3216c414.png)

接下来寻找触发点

ApiController中有个PUT方法路由，接受一个NoteDTO，不过FastJson在处理JSON的时候，如果遇到@type会根据白名单优先实例化指定的类

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1789610744267-0d3f6e5f-15bb-4d59-93ca-24740f344cb9.png)

命令执行结束后，输出被保存在Logger中，可以通过/api/v1/log读取出来

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1789610942370-dcc82fdd-55db-4b66-b469-bf7194fa9bbc.png)

# 利用
我们通过/api/v1/notes传入我们的恶意JSON，并指定PUT方法和Content-Type

设置key是为了能正常实例化

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1789611384910-3eebb5f0-2a54-4003-bf3e-f47b87f24ff5.png)

访问/api/v1/log获取flag

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1789611405053-c397b31f-1aa0-43df-8372-14ee58d69423.png)
