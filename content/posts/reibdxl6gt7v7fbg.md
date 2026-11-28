---
title: "灰盒流量分析"
slug: reibdxl6gt7v7fbg
doc_id: 281649346
category: "代码审计"
path: "代码审计 / 开源项目审计 / JEECG"
created: 2026-08-17 05:41
updated: 2026-08-17 05:43
words: 2733
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/reibdxl6gt7v7fbg
---
# 0x01 前言
```plain
在实战中,如果是一套功能比较复杂的源代码
一般不会只使用一个编程语言或一个固定WEB端口做全部的事情
而是会分模块,根据实际功能的不同,把部分功能独立打包,然后进行独立部署
有的模块,部署完毕以后,会对外开放一个端口,对外部服务
有的模块,部署完毕以后,会监听一个本地端口,只对内部服务
它们可能是功能不同,语言不同,但是相互之间是有联系的
比如说点击登录外部是一个接口,内部又调用了其它模块的服务
对于这种环境,刚开始审计时,很容易让我们理不清头脑,不知道如何去开始审计

本章节要学会,在有环境的情况下,把这套源码所有的流量包抓出来
以一种灰盒的方式,帮助我们理清楚运行流程,这样子才能有条理的进行代码审计
```

# 0x02 软件准备
```plain
工欲善其事,必先利其器
个人推荐使用Wireshark这个软件来捕获网络数据包
官网地址: https://www.wireshark.org/download.html
根据自己的电脑下载并安装对应版本的Wireshark即可
```

# 0x03 示例
## 0x03.1 tcpdump 流量抓包
```plain
本示例操作系统: Mac
```

```plain
这招适合Linux/Mac系统
直接使用tcpdump进行流量抓包,在通过Wireshark进行解包就可以了
```



```plain
第一步:
在源码服务器执行如下命令抓取流量包
CMD窗口下面执行: sudo tcpdump -i any -w a.out

如图表示正在抓取流量
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681461767378-ef54747f-fc5a-408f-a860-e5c6a27c279c.png)

```plain
第二步:
本机访问并登录: http://127.0.0.1:8088/jeecg_war/loginController.do?login
账号: admin
密码: 123456
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681461805967-29653a34-ecba-464d-ae59-b7fd9ff831f0.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681461840709-79b78e1d-9792-43dc-919e-4368c0e98a6d.png)

```plain
第三步:
在源码服务器按下: command + c 停止抓取流量包
此时源码服务器会存在一个“a.out”文件
把这个“a.out”文件,保存到本机
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681462035140-5f4c0d6a-f4ac-4084-a187-7b9b118d3b44.png)

```plain
第四步:
在本机将“a.out”文件,拖进Wireshark开始准备进行分析
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681462115502-8d9f8348-544e-4288-afbe-64237a9dc698.png)

```plain
第五步:
在Wireshark中,分析http流量,查看整体的执行过程
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681462271663-c5ff8ea9-e57f-402e-82aa-1c9903e97c2a.png)

```plain
如下图,这样子整个登录流程就清楚了
假设这套源码是由微服务组合成的,那么通过这个方式我们也可以看清楚
它从外部点击登录请求到内部真正登录经过了那些内部服务的请求
这样子进行微服务的代码审计时就容易理清楚运行流程
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681463442299-f01a7858-a338-4356-80e5-ab9eb75a7b3c.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681463537744-63aaaebd-1e08-4f7c-8670-6b89266561a9.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681463866978-1476c373-b589-44a4-ab00-33d9a8184df5.png)

## 0x03.2 Wireshark 流量抓包
```plain
本示例操作系统: Mac
```

```plain
这招适合Mac/Windows系统
直接通过Wireshark进行流量抓包即可
```



```plain
第一步:
启动Wireshark
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681464050295-06076063-ec85-4cca-bfe9-64d81468d944.png)

```plain
第二步:
本机访问并登录: http://127.0.0.1:8088/jeecg_war/loginController.do?login
账号: admin
密码: 123456
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681461805967-29653a34-ecba-464d-ae59-b7fd9ff831f0.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681461840709-79b78e1d-9792-43dc-919e-4368c0e98a6d.png)

```plain
第三步:
在Wireshark的“应用显示过滤器”中输入:http
只查看http流量
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681464415165-6e884e8d-c179-4a46-b8c1-98e524029569.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681464616740-af24ac7a-3df0-4481-b49d-dfe2818d4b02.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1681464651623-45711905-684d-46e4-b962-294f3c26fd6f.png)

# 0x04 小结
```plain
通过上面的实操得出结论,这套源代码,只有一个8088端口对外进行服务,没有其它的对内服务
```
