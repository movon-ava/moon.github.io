---
title: "对外服务整理"
slug: fgaydbdgi6bww7nb
doc_id: 281644231
category: "代码审计"
path: "代码审计 / 开源项目审计 / JEECG"
created: 2026-08-17 04:43
updated: 2026-08-17 05:03
words: 2123
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/fgaydbdgi6bww7nb
---
# 0x01 前言
```plain
在正式代码审计之前,我们要先确定一下这套源代码对外的服务有那些,这样子代码审计时,才不会漏审
这个对外服务是网络接口层的整理
```

# 0x02 系统环境
```plain
系统: MAC
JDK: 1.8.0_271
Tomcat版本: apache-tomcat-9.0.48
IDEA版本: IntelliJ IDEA 2020.1.4 (Ultimate Edition)
```

# 0x03 对外服务整理
```plain
我电脑是MAC,Windows用户可以访问如下文章,进行学习
文章路径: Java安全慢游记->Java 代码审计基础->对外服务整理的思路
访问链接: https://www.yuque.com/pmiaowu/gpy1q8/emxxhrtl5587lcx8
```



```plain
第一步:
对比WEB服务器启动之前与启动之后的区别
命令: lsof -i -P | grep LISTEN | grep -E '\*:|127.0.0.1|0.0.0.0|localhost'
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676895857357-fda437bc-b0e4-43fd-98fc-62eda6d1407a.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676895992770-f7dc319e-e946-4118-b936-54ab4e5e3030.png)

```plain
第二步:
查看端口占用方式
命令: lsof -i:[端口号]

其中52387与52388端口不用理
1099是JMX端口
8088是web服务端口

也就是说,这套源码对外的服务只有一个8088端口
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676896147368-a4b9fc14-a9e6-428c-9cd0-a7d73a609081.png)

```plain
第三步:
查看该PID所在目录
命令: lsof -p [PID] | grep cwd
实战命令: lsof -p 70809 | grep cwd

表示最终这个WEB服务是通过Tomcat运行的
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676896646974-87627cae-116e-4996-9249-0809bd0d322c.png)

```plain
第四步:
查看该PID进程的详细信息
命令: ps -ef|grep [PID]
实战命令: ps -ef|grep 70809

通过这个命令可以获得该PID进程,启动时的详细参数
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676896564643-b4c7d264-f26a-456d-8c39-96d771317ccb.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676896893663-498ecc5a-1f51-48a8-9eb2-ffe07a462a3b.png)

```plain
第五步:
查找该PID进程的服务地址

比如下图,先找到了Tomcat目录私有信息的位置
然后在通过这个目录的“./conf/server.xml”获取到了应用部署路径与对外服务端口
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676885521412-2290b3d5-226a-4db4-a2e6-558458440633.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676886358317-cb4c791b-ec18-45ce-add0-9d1cfec0a77a.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676888356661-613a93b4-369a-43bc-9a95-cae5986bba4c.png)

```plain
最终拼接一下得出信息:
应用部署路径拼接: “./conf/server.xml” + “./conf/Catalina/localhost/[文件名].xml”
应用部署路径: “/Users/pmiaowu/Desktop/JavaTestproject/apache-tomcat-9.0.48/webapps/jeecg_war”
对外服务端口: 8088

组合起来对外请求服务为: http://127.0.0.1:8088/jeecg_war/
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676888532282-9c9a1b94-c0db-41a3-81a2-c442d2e4ffff.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1676888675847-1b64e101-ec45-49f0-bf09-c7ab1b51e46f.png)

# 0x04 小结
```plain
通过上面的实操得出结论,这套源代码,只有一个8088端口对外进行服务,没有其它对外的端口开放
```
