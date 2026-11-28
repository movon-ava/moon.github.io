---
title: "内存马基础"
slug: ze0mt50leoxt6ge4
doc_id: 262767560
category: "运行时安全"
path: "运行时安全 / 内存马"
created: 2026-03-25 01:53
updated: 2026-07-09 09:41
words: 1154
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/ze0mt50leoxt6ge4
---
<font style="color:rgb(80, 80, 92);">由于现在各种防护措施越来越多，文件shell就如c0ny1师傅所说的大部分已经气数已尽，内存马因其隐蔽性等优点从而越来越盛行。</font>

<font style="color:rgb(80, 80, 92);">其实内存马由来已久，早在17年n1nty师傅的</font>[<font style="color:rgb(80, 80, 92);">《Tomcat源码调试笔记-看不见的shell》</font>](https://mp.weixin.qq.com/s/x4pxmeqC1DvRi9AdxZ-0Lw)<font style="color:rgb(80, 80, 92);">中已初见端倪，但一直不温不火。后经过rebeyong师傅使用</font>[<font style="color:rgb(80, 80, 92);">agent技术</font>](https://www.cnblogs.com/rebeyond/p/9686213.html)<font style="color:rgb(80, 80, 92);">加持后，拓展了内存马的使用场景，然终停留在奇技淫巧上。在各类hw洗礼之后，文件shell明显气数已尽。内存马以救命稻草的身份重回大众视野。特别是今年在shiro的回显研究之后，引发了无数安全研究员对内存webshell的研究，其中涌现出了LandGrey师傅构造的</font>[<font style="color:rgb(80, 80, 92);">Spring controller内存马</font>](https://landgrey.me/blog/12/)<font style="color:rgb(80, 80, 92);">。至此内存马开枝散叶发展出了三大类型：</font>

1. <font style="color:rgb(80, 80, 92);">servlet-api类</font>
    - <font style="color:rgb(80, 80, 92);">filter型</font>
    - <font style="color:rgb(80, 80, 92);">servlet型</font>
2. <font style="color:rgb(80, 80, 92);">spring类</font>
    - <font style="color:rgb(80, 80, 92);">拦截器</font>
    - <font style="color:rgb(80, 80, 92);">controller型</font>
3. <font style="color:rgb(80, 80, 92);">Java Instrumentation类</font>
    - <font style="color:rgb(80, 80, 92);">agent型</font>
