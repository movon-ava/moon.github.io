---
title: "从审计角度看CC链及CC链再发掘"
slug: ocggi03da8byxyqr
doc_id: 267166020
category: "漏洞研究"
path: "漏洞研究 / 组件 / cc链 / cc链再发掘"
created: 2026-04-24 05:57
updated: 2026-04-30 07:35
words: 8896
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/ocggi03da8byxyqr
---
# CC链利用链审计
> 本文章默认读者已经对各CC链有了大体的了解，并且对jar-anayler和tabby等审计工具有所涉及，首先我们带大家通过审计工具去分析一条CC链，了解审计的流程和总体的特点
>

## 环境准备
我们需要准备jar-analyer，tabby等审计工具和commons-collections 3.1.jar和commons-collections4-4.0.jar

[GitHub - jar-analyzer/jar-analyzer: Jar Analyzer - 一个 JAR 包 GUI 分析工具，方法调用关系搜索，方法调用链 DFS 算法分析，模拟 JVM 的污点分析验证 DFS 结果，字符串搜索，Java Web 组件入口分析，CFG 程序分析，JVM 栈帧分析，自定义表达式搜索，紧跟 AI 技术发展，支持 MCP 调用，支持 n8n 工作流](https://github.com/jar-analyzer/jar-analyzer)

[Just a moment...](https://mvnrepository.com/artifact/commons-collections/commons-collections/3.1)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777533984048-8186b681-b3e8-4de4-bda6-420a53f27028.png)

**tabby工具配置**

确保模式是gadget

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777187915420-01c006d3-5089-440d-b609-e9fa8a964e0a.png)



## 知识点回顾
首先我们回顾下代码审计的几个概念：

+ Source：源，代表恶意数据的入口
+ Sink：执行点，代表危险的、能够执行敏感操作的函数或方法
+ Taint Path：代表Source与Sink之间污染数据流通的数据流
+ Gadget：代表在程序中可以被利用的代码片段



审计一条gadget链，我们需要找到它的的sink和source，并且source传入的恶意数据要能流入到sink中并执行。

**常见的sink包括：**

+ Runtime.getRuntime().exec()
+ ProcessBuilder.start()
+ Method.invoke()

**常见的source包括：**

+ readObject()
+ readExternal()



## CC链审计
我们用jar-analyer工具加载Commons-Collections3.1的jar包和jre8u66中的rt.jar



成功加载

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777114730982-23482285-1abb-4b57-bba1-969441cd18ab.png)

之后需要通过tabby将我们要分析的jar生成图数据库

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777528618255-94e97019-5a46-4536-8ea2-a0b0c7ca47dd.png)

annotation.jar包是将rt.jar中的annotation包拿出来重新打包成jar包的

jar包准备好后，利用tabby去生成和导入图数据

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777514791296-ebba88e0-9d98-4a31-938a-5b6ee85abe3b.png)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777516171037-8d8dbb89-487d-4d0e-afc5-5db4f308456a.png)



**寻找Sink**

CC链的sink点基本上都是通过Transformer类的transform()方法进行反射调用

选择方法定义。搜索transform

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777115952214-2b495de4-7b63-4ff8-96bc-2b8c97153ddd.png)

这里我们可以通过transform方法中invoke进行任意方法调用

```java
伪代码：
Class<Runtime> runtimeClass = Runtime.class;
InvokerTransformer invokerTransformer1 = new InvokerTransformer(
        "getMethod",
        new Class[]{ String.class, Class[].class},
        new Object[] {"getRuntime", null}
);
Method getRtuntimeMethod = (Method) invokerTransformer1.transform(runtimeClass);
InvokerTransformer invokerTransformer2 = new InvokerTransformer(
        "invoke",
        new Class[]{Object.class, Object[].class},
        new Object[]{null, null}
);
Object runtimeInstance =  invokerTransformer2.transform(getRtuntimeMethod);
InvokerTransformer invokerTransformer3 = new InvokerTransformer(
        "exec",
        new Class[]{String.class},
        new Object[] {"Calc"}
);
invokerTransformer3.transform(runtimeInstance);
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777116071932-8eb409c8-f0c5-489b-b7c3-991457de341e.png)

但是Runtime类没有实现serialize接口，无法进行反序列化，我们需要找到有没有一个类，调用它的方法就可以得到Runtime实例

搜索Transformer接口的实现类，在ConstantTransformer类中找到了这个方法

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777118603822-aa5d5cd6-87d2-4ec3-abd7-0646bc505329.png)

这个方法会将我们实例化传入的对象直接返回

所以我们可以通过实例化ConstantTransformer类传入Runtime Class对象，再通过transform方法返回实例对象

```java
Object runtimeInstance = new ConstantTransformer(Runtime.class).transform("test");
System.out.println(runtimeInstance);
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777118922546-2552ca49-0c38-48f1-af7c-4f5cd27a07a0.png)



现在我们已经得到了Runtime实例，但是要调用exec需要通过多个transform方法，略显繁琐。有没有一种链式调用的方法去统合这些transform方法呢？

继续在Transformer接口的实现类中寻找，找到了ChainedTransformer类。

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777119241559-80bff4d0-560d-487b-bb61-a50cd743f022.png)

ChainedTransformer类接收一个Transformer[]数组，之后通过transform方法去链式调用数组中每一个值的transform方法，上一个transform方法的输出作为下一个transform方法的输入。

```java
Transformer[] transformers = new Transformer[] {
                new ConstantTransformer(Runtime.class),
                new InvokerTransformer(
                        "getMethod",
                        new Class[]{String.class, Class[].class},
                        new Object[]{"getRuntime", null}
                ),
                new InvokerTransformer(
                        "invoke",
                        new Class[]{Object.class, Object[].class},
                        new Object[]{null, null}
                ),
                new InvokerTransformer(
                        "exec",
                        new Class[]{String.class},
                        new Object[]{"Calc"}
                )
        };
ChainedTransformer chainedTransformer = new ChainedTransformer(transformers);
chainedTransformer.transform("test");
```



至此，这个sink我们就分析完毕了，有些CC链的sink都是通过ChainedTransformer去链式调用transform，最终达到任意方法调用。



**寻找source**

接下来我们继续寻找source入口，source一般都是从readObject方法开始，不同类的readObject方法都有可能是某一条链子的source入口。

一个完美的source入口类需要持有“容器类”（如 Map, List, Set）成员变量，并且readObject方法中会对容器类进行操作。因为往往容器类内部的方法调用更容易触发其他逻辑，从而将我们的恶意数据带到sink点。

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777123287750-e4960b47-1c39-4868-be16-206ce2038842.png)

找到了org.apache.commons.collections.map.TransformedMap类，这个类的静态方法decorate方法接受一个实现了Transformer接口的实现类实例，并实例化TransformedMap类。



这个类的readObject方法不能进行利用，不能作为我们的source，它只是我们需要的容器类，我们需要一个接受这个容器类并且符合条件的类。

**思考：**TransformedMap类是一个Map类，而Java的注解机制会将注解的内容存放到一个Map中，在用到的时候会将Map反序列化回来。

**结论：**我们需要寻找和注解(Annocation)相关的类

**思考：**注解的底层用到了动态代理，既然用到了动态代理，那么肯定离不开Proxy和InvocationHandler

**结论：**寻找和InvocationHandler相关的类



我们找到了sun.reflect.annotation.AnnotationInvocationHandler这个类

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777124766210-04375331-6aae-47f5-a8e3-58bb56fe17c4.png)

但class文件不适合审计，我们通过jd-gui工具反编译rt.jar包，并找到这个类

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777125187081-81cb5374-bb5b-4856-a1ea-2884049f83ec.png)



这个类的构造方法接收一个注解类型和一个Map

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777125253421-d176bf7d-40ec-4cee-bc6b-0c297d2c31fa.png)



在readObject方法中，经过两个if判断，会调用Map的setValue方法。这里if的绕过就不解释了

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777125620363-55a9aa24-af4f-4a7e-866d-3c4b7fc2a872.png)



**总结：**

至此我们的source就确定下来了，接下来我们需要找到一条可以从source流入到sink的数据流。

在接下来的审计分析过程中，建议从容器类或代理类开始（这两个是CC链的骨架和桥梁），分别向sink和source去分析。



**污点分析**

在找到source和sink之后，我们需要通过tabby进行污点分析，去寻找一条合适的Taint Path。



这里我们通过CALL和ALIAS关系类型去查询source到sink之间的Taint Path

这里要注意，通过之前的分析我们确定了source和sink之间的一个gadget，所以在查询的时候我们需要加上这个gadget，然后结果更精准  
由于checkSetValue到transform之间多余的节点太多，我们使用分段查询，查找readObject到checkSetValue和checkSetValue到transform的最短路径这两条path

```plain
MATCH (source:Method), (gadget:Method), (sink:Method)
WHERE source.CLASSNAME CONTAINS "AnnotationInvocationHandler" AND source.NAME = "readObject"
  AND gadget.CLASSNAME CONTAINS "TransformedMap" AND gadget.NAME = "checkSetValue"
  AND sink.CLASSNAME CONTAINS "ChainedTransformer" AND sink.NAME = "transform"
MATCH path1 = (source)-[:CALL|ALIAS*1..10]->(gadget)
MATCH path2 = shortestPath((gadget)-[:CALL|ALIAS*1..10]->(sink))
RETURN path1,path2
```

去除多余的节点，留下对我们有用的节点

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777526055383-cd7dd5ad-313e-41dc-99b8-84c07c74f971.png)

通过

```plain
RETURN [n in nodes(path1) | n.CLASSNAME + "." + n.NAME],[n in nodes(path2) | n.CLASSNAME + "." + n.NAME]
```

显示方便查看的调用链

```plain
["sun.reflect.annotation.AnnotationInvocationHandler.readObject",
"java.util.Map$Entry.setValue",
"org.apache.commons.collections.keyvalue.AbstractMapEntryDecorator.setValue",
"org.apache.commons.collections.map.AbstractInputCheckedMapDecorator$MapEntry.setValue", "org.apache.commons.collections.map.AbstractInputCheckedMapDecorator.checkSetValue",
"org.apache.commons.collections.map.TransformedMap.checkSetValue",
"org.apache.commons.collections.Transformer.transform",
"org.apache.commons.collections.functors.ChainedTransformer.transform"]
```

回过头我们继续在jar-anayer中分析这条Taint Path

首先调用的是Map$Entry.setValue()

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777521119347-dbace3c8-2e01-4970-a98b-e21c06c935cd.png)

之后数据会流到AbstractMapEntryDecorator.setValue()中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777521228118-4f115db1-53a5-4012-835c-fe8eda6fff8b.png)

调用了AbstractInputCheckedMapDecorator内部类MapEntry的setValue方法

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777521299435-7ef5bd9f-b9f9-436d-b3a1-886bb2b29a58.png)

调用了AbstractInputCheckedMapDecorator.checkSetValue()方法

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777521453307-ea240ba9-3a2a-4bd0-b175-009d3cd44c31.png)

通过多态绑定，最终流到TransformedMap.checkSetValue()中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777521888317-d0187137-3a3e-4e0e-afbb-1295da6c73a0.png)

之后调用Transformer接口的transform，再调用ChainedTransformer的transform方法，最终触发我们的恶意Transform数组

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777527861163-f0765c65-92ff-416a-96e4-cbebf40d6a75.png)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777527879619-df737548-b30f-4ae6-accd-bc96eb865c92.png)

到此为止，CC1的TransformedMap链我们就分析完毕了



# CC链再挖掘
假设我们常用的CC链类被禁用

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777532156570-bea0fe5d-e7a0-47f4-8050-0773395382ca.png)

<font style="color:rgb(80, 80, 92);">先找一个能够调用transform的方法(平替LazyMap)。然后再找一个新的transform()，能够直接或间接调用newInstance实例化任意类，从而触发TrAXFilter，最终实现TemplatesImpl加载字节码。</font>

<font style="color:rgb(80, 80, 92);"></font>

## <font style="color:rgb(80, 80, 92);">gadget->transform</font>
**通过idea挖掘**

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1777533602090-bf70a091-4ded-41db-9971-f07453074158.png)

**通过tabby挖掘**

```plain
match (source:Method{IS_SERIALIZABLE:TRUE})
match (sink:Method{NAME0:"org.apache.commons.collections.Transformer#transform"})
CALL apoc.algo.allSimplePaths(source, sink, "CALL>|ALIAS>", 1) yield path
WHERE NONE(
  n IN nodes(path) 
  WHERE n.CLASSNAME IN [
    "org.apache.commons.collections.functors.InstantiateTransformer",
    "org.apache.commons.collections.functors.InvokerTransformer",
    "org.apache.commons.collections.functors.ChainedTransformer",
    "org.apache.commons.collections4.functors.InstantiateTransformer",
    "org.apache.commons.collections4.functors.InvokerTransformer"
  ]
)
return path
```
