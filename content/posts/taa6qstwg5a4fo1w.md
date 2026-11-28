---
title: "JEP技术解析与绕过"
slug: taa6qstwg5a4fo1w
doc_id: 273001158
category: "漏洞研究"
path: "漏洞研究 / JEP"
created: 2026-06-08 03:35
updated: 2026-06-08 04:01
words: 3322
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/taa6qstwg5a4fo1w
---
# JEP 290
## 过滤机制分析
JEP290是一个进程级序列化过滤（自JDK9开始）， 在 `java.io.ObjectInputFilter` 接口中定义了三个维度的过滤能力：

| 过滤维度 | 对应方法 | 作用 |
| :---: | --- | :---: |
| 类过滤 | `serialClass()` | 按类名模式允许或拒绝特定类的反序列化 |
| 资源限制 | `depth()` / `references()` / `streamBytes()` | 限制对象图深度、引用数量、流字节数 |
| 数组限制 | `arrayLength()` | 限制反序列化数组的最大长度 |


下面我们通过一个Demo来演示下这三个过滤维度的具体作用

```plain
package moon5.fun;

import java.io.*;
import java.util.ArrayList;
import java.util.List;

public class SerializationFilterDemo {

    public static void main(String[] args) throws Exception {
        // 准备测试数据：一个深层嵌套的 List 和 一个大数组
        List<Object> root = new ArrayList<>();
        List<Object> current = root;
        for (int i = 0; i < 10; i++) {
            List<Object> next = new ArrayList<>();
            current.add(next);
            current = next;
        }
        byte[] largeArray = new byte[1000];

        // 将数据序列化到字节数组
        byte[] serializedData = serialize(root, largeArray);

        System.out.println("--- 开始演示过滤逻辑 ---");

        // 1. 类过滤示例
        testFilter(serializedData, info -> {
            //获取当前正在被反序列化的类的class对象
            Class<?> clazz = info.serialClass();
            if (clazz != null) {
                // 只允许 ArrayList 和基础包装类，拒绝其他（如恶意类）
                if (clazz.getName().equals("java.util.ArrayList") ||
                        clazz.getName().equals("java.lang.Byte")) {
                    return ObjectInputFilter.Status.ALLOWED;
                }
                return ObjectInputFilter.Status.REJECTED;
            }
            return ObjectInputFilter.Status.UNDECIDED;
        }, "类过滤 (只允许 ArrayList)");

        // 2. 资源限制示例 (深度、引用、字节数)
        testFilter(serializedData, info -> {
            // 限制深度最大为 5 (我们的数据深度是 10)
            if (info.depth() > 5) {
                System.out.println("触发限制: 深度 " + info.depth() + " 超过阈值 5");
                return ObjectInputFilter.Status.REJECTED;
            }
            // 限制总引用数
            if (info.references() > 100) {
                return ObjectInputFilter.Status.REJECTED;
            }
            // 限制总流大小
            if (info.streamBytes() > 5000) {
                return ObjectInputFilter.Status.REJECTED;
            }
            return ObjectInputFilter.Status.UNDECIDED;
        }, "资源限制 (深度限制 5)");

        // 3. 数组限制示例
        testFilter(serializedData, info -> {
            // 限制数组长度最大为 500 (我们的 largeArray 长度是 1000)
            if (info.arrayLength() >= 0 && info.arrayLength() > 500) {
                System.out.println("触发限制: 数组长度 " + info.arrayLength() + " 超过阈值 500");
                return ObjectInputFilter.Status.REJECTED;
            }
            return ObjectInputFilter.Status.UNDECIDED;
        }, "数组限制 (最大长度 500)");
    }

    /**
     * 执行反序列化并应用过滤器
     */
    private static void testFilter(byte[] data, ObjectInputFilter filter, String label) {
        try (ByteArrayInputStream bais = new ByteArrayInputStream(data);
             ObjectInputStream ois = new ObjectInputStream(bais)) {

            // 设置过滤器
            ois.setObjectInputFilter(filter);

            System.out.print("[" + label + "] 反序列化状态: ");
            ois.readObject();
            System.out.println("成功");

        } catch (Exception e) {
            System.out.println("失败 -> " + e.getMessage());
        }
    }

    private static byte[] serialize(Object... objs) throws IOException {
        ByteArrayOutputStream baos = new ByteArrayOutputStream();
        ObjectOutputStream oos = new ObjectOutputStream(baos);
        for (Object obj : objs) oos.writeObject(obj);
        return baos.toByteArray();
    }
}
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780890571302-de2f3fc3-fbcd-47d5-af89-9b7572b678b2.png)

过滤器通过返回 `Status.ALLOWED`**允许**、`Status.REJECTED` **拒绝**或 `Status.UNDECIDED`**未确定** 三态值来决定是否放行。

**类过滤**建议始终使用白名单模式来限制可以反序列化的类。



**资源限制**通过三个方法来进行不同的限制：

+ **depth()：** 限制对象嵌套的层级。
    - _防御场景：_ 防止递归过深导致 StackOverflowError，或防御“反序列化炸弹”（Billion Laughs attack 变体）。
+ **references()：** 限制流中对象的总数。
    - _防御场景：_ 防止攻击者通过大量小对象消耗内存。
+ **streamBytes()：** 限制已读取的字节总数。
    - _防御场景：_ 防止处理超大报文，占用过量 I/O 和内存。



**数组限制**是专门为了防御内存溢出而设置的，攻击者可以手动修改序列化数据中的“长度标识”。例如，数据中标识有一个长度为 Integer.MAX_VALUE 的数组，Java 在反序列化分配内存时会直接导致 OutOfMemoryError (OOM)，从而使服务器宕机（DoS 攻击）。



过滤器设置方式有三种，优先级从高到低：![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780890675748-f0649bef-a69c-44c7-8d24-3c0043097477.png)

JVM全局过滤器演示：

```plain
# 限制：允许特定包下的类，深度最大20，数组长度最大10万
java -Djdk.serialFilter="com.myapp.*;java.util.*;maxdepth=20;maxarray=100000;!*" Main
```

`jdk.serialFilter` 的模式语法：![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780890819309-ea73cc0f-cc29-4945-861e-46f2abb4fc20.png)模式按从左到右顺序匹配，首个匹配项决定结果。未匹配任何模式时返回 `UNDECIDED`。
