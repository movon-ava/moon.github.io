---
title: "类型转换攻击：由Java中的“幽灵比特”引发的新型威胁"
slug: mivc45vei9cilvta
doc_id: 267696841
category: "议题学习"
path: "议题学习"
created: 2026-04-28 08:59
updated: 2026-05-02 10:19
words: 1852
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/mivc45vei9cilvta
---
# 介绍
该研究成果揭示了该缺陷并非某个具体组件的实现错误，而是源于 Java 语<font style="background-color:rgba(0, 0, 0, 0);">言中 char与 byte 类型之间窄化转换的</font>**<font style="background-color:rgba(0, 0, 0, 0);">静默截断</font>**<font style="background-color:rgba(0, 0, 0, 0);">行为。</font>

Ja<font style="background-color:rgba(0, 0, 0, 0);">va 中 char 为 16 位无符号整数（范围 0x0000 ~ 0xFFFF），而 byte 仅为 8 位有符号整数（-128 ~ 127）。当代码显式执行 (byte) ch、ch & 0xFF、ByteArrayOutputStream.write(ch) 或 DataOutputStream.writeBytes(String) 时，JVM 会</font>**<font style="background-color:rgba(0, 0, 0, 0);">无警告地丢弃</font>**<font style="background-color:rgba(0, 0, 0, 0);"> char </font>**<font style="background-color:rgba(0, 0, 0, 0);">的高 8 位</font>**<font style="background-color:rgba(0, 0, 0, 0);">，仅保留低 8 位。</font>

+ <font style="background-color:rgba(0, 0, 0, 0);">以汉字「阮」（U+962E）为例：</font>
+ <font style="background-color:rgba(0, 0, 0, 0);">二进制：1001 0110 0010 1110</font>
+ <font style="background-color:rgba(0, 0, 0, 0);">高 8 位 0x96 被丢弃</font>
+ <font style="background-color:rgba(0, 0, 0, 0);">低 8 位 0x2E 被保留，对应 ASCII 字</font>符 .**（点号）**



攻击者利用这一机制，可以**精心挑选一个高位任意、低 8 位等于目标危险 ASCII 的 Unicode 字符。**常见映射如下：

| 真实 ASCII | Ghost Bits字符 | Unicode码点 | 低 8 位 |
| --- | --- | --- | --- |
| . | 阮 | U+962E | 0x2E |
| / | 丯 | U+4E2F | 0x2F |
| j | 陪 | U+966A | 0x6A |
| @ | 乀 | U+4E40 | 0x40 |
| \r | 瘍 | U+760D | 0x0D |
| \n | 瘊 | U+760A | 0x0A |
| % | 严 | U+4E25 | 0x25 |
| 0 | 丰 | U+4E30 | 0x30 |
| u | 灵 | U+7075 | 0x75 |
| 2 | 甲 | U+7532 | 0x32 |


在攻击链路中，WAF/IDS 基于字符串模式匹配，看到的是“无害”的 Unicode 字符序列（如 阮、陪、乀），判定为安全并放行；而后端 Java 应用在执行 char→byte 窄化转换时，会恢复出原始攻击载荷（如 .、j、@），从而触发路径穿越、文件上传、反序列化 RCE 等漏洞。

以具体的 Ghost Bits 变形为例：

+ 字符序列 阮 严 灵 丰 丰 甲 来（分别为 U+962E、U+4E25、U+7075、U+4E30、U+4E30、U+7532、U+6765）经过低 8 位折叠后，依次得到字节 0x2E、0x25、0x75、0x30、0x30、0x32、0x65，即字符串 .%u002e。在支持 %u 解码的容器（如 Jetty）中，%u002e 会被进一步解析为 .，与前一个 . 组合成 ..，从而实现路径穿越。
+ 字符序列 瘍 瘊（U+760D、U+760A）的低 8 位分别为 0x0D（CR）和 0x0A（LF），直接折叠为 \r\n，可注入 SMTP 协议或 HTTP 头部，触发 CRLF 注入攻击。

这就是 Ghost Bits 既能用于路径穿越，也能用于 CRLF 注入的根本原因：**攻击者只需选择低 8 位对目标字节的高位字符序列，即可将任意 ASCII 控制字符“隐身”在 Unicode 字符串中，待后端截断后还原生效。**



# 不安全写法
```plain
(byte) ch
ch & 0xff
ch & 255
0xff & ch
baos.write(ch)
DataOutputStream.writeBytes(String s)
OutputStream.write(int)
StringBufferInputStream.read
String.getBytes(int, int, byte[], int)
RandomAccessFile.writeBytesURL
Decoder.decode
```
