---
title: "FastJson基础"
slug: upngya67om8ikhnp
doc_id: 263388235
category: "漏洞研究"
path: "漏洞研究 / 组件 / FastJason"
created: 2026-03-29 03:44
updated: 2026-09-17 01:33
words: 10163
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/upngya67om8ikhnp
---
  <font style="color:rgb(80, 80, 92);">Fastjson 是 Alibaba 开发的 Java 语言编写的高性能 JSON 库，用于将数据在 JSON 和 Java Object 之间互相转换。</font>

<font style="color:rgb(80, 80, 92);">提供两个主要接口来分别实现序列化和反序列化操作。</font>

`<font style="color:rgb(83, 83, 96);">JSON.toJSONString</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">将 Java 对象转换为 json 对象，序列化的过程。</font>

`<font style="color:rgb(83, 83, 96);">JSON.parseObject/JSON.parse</font>`<font style="color:rgb(80, 80, 92);"> 将 json 对象重新变回 Java 对象；反序列化的过程</font>

<font style="color:rgb(80, 80, 92);"></font>

# <font style="color:rgb(80, 80, 92);">demo实现</font>
先来简单写一个序列化和反序列化的demo，了解下FastJson的具体实现方式

首先依旧是导入pom依赖

```java
<dependency>  
 <groupId>com.alibaba</groupId>  
 <artifactId>fastjson</artifactId>  
 <version>1.2.24</version>  
</dependency>
```

## 序列化实现
定义一个JavaBean类

```java
package moon5.fun.demo;

public class Student {
    private String name;
    private int age;

    public Student() {
    }

    public Student(String name, int age) {
        this.name = name;
        this.age = age;
    }
    
    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public int getAge() {
        return age;
    }
    
    public void setAge(int age) {
        this.age = age;
    }

    public String toString() {
        return "Student{name = " + name + ", age = " + age + "}";
    }
}

```

之后通过JSON.toJsonString()来序列化类对象

```java
package moon5.fun.demo;

import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.serializer.SerializerFeature;

public class StudentSerialize {
    public static void main(String[] args) {
        Student student = new Student();
        student.setName("moon");
        student.setAge(18);
        String jsonString = JSON.toJSONString(student, SerializerFeature.WriteClassName);
        System.out.println(jsonString);
    }
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775626926435-6ab2fd11-3af1-4ac5-b5d1-f31e09c605e2.png)

我们主要看这个方法

```java
JSON.toJSONString(student, SerializerFeature.WriteClassName);
```

<font style="color:rgb(80, 80, 92);">第一个参数是 student，是一个对象，就不多说了；  
</font><font style="color:rgb(80, 80, 92);">第二个参数是</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">SerializerFeature.WriteClassName</font>`<font style="color:rgb(80, 80, 92);">，是</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">JSON.toJSONString()</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">中的一个设置属性值，设置之后在序列化的时候会多写入一个@type，即写上被序列化的类名，type 可以指定反序列化的类，并且调用其</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">getter</font>`<font style="color:rgb(80, 80, 92);">/</font>`<font style="color:rgb(83, 83, 96);">setter</font>`<font style="color:rgb(80, 80, 92);">/</font>`<font style="color:rgb(83, 83, 96);">is</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">方法。</font>

+ <font style="color:rgb(80, 80, 92);">Fastjson 接受的 JSON 可以通过@type字段来指定该JSON应当还原成何种类型的对象，在反序列化的时候方便操作。</font>

## <font style="color:rgb(80, 80, 92);">反序列化实现</font>
通过调用JSON.parseObject方法实现

```java
package moon5.fun.demo;

import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.parser.Feature;

public class StudentUnserialize {
    public static void main(String[] args) {
        String jsonString = "{\"@type\":\"moon5.fun.demo.Student\",\"age\":18,\"name\":\"moon\"}";
        Student student = JSON.parseObject(jsonString, Student.class, Feature.SupportNonPublicField);
        System.out.println(student.toString());
    }
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775627228180-5db57916-3e70-43f1-938d-39d4c790df16.png)

```java
JSON.parseObject(jsonString, Student.class, Feature.SupportNonPublicField)
```

+ <font style="color:rgb(80, 80, 92);">如果要还原出 private 的属性的话，还需要在JSON.parseObject/JSON.parse中加上Feature.SupportNonPublicField参数。</font>

<font style="color:rgb(80, 80, 92);"></font>

## <font style="color:rgb(80, 80, 92);">parse和parseObject的区别</font>
<font style="color:rgb(80, 80, 92);">前面的demo都是用</font>`<font style="color:rgb(83, 83, 96);">parseObject()</font>`<font style="color:rgb(80, 80, 92);">演示的，还没说到</font>`<font style="color:rgb(83, 83, 96);">parse()</font>`<font style="color:rgb(80, 80, 92);">。两者主要的区别就是</font>`<font style="color:rgb(83, 83, 96);">parseObject()</font>`<font style="color:rgb(80, 80, 92);">返回的是JSONObject而</font>`<font style="color:rgb(83, 83, 96);">parse()</font>`<font style="color:rgb(80, 80, 92);">返回的是实际类型的对象，当在没有对应类的定义的情况下，一般情况下都会使用</font>`<font style="color:rgb(83, 83, 96);">JSON.parseObject()</font>`<font style="color:rgb(80, 80, 92);">来获取数据。</font>

<font style="color:rgb(80, 80, 92);">FastJson中的</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">parse()</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">和</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">parseObject()</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">方法都可以用来将JSON字符串反序列化成Java对象，</font>`<font style="color:rgb(83, 83, 96);">parseObject()</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">本质上也是调用</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">parse()</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">进行反序列化的。但是</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">parseObject()</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">会额外的将Java对象转为 JSONObject对象，即</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">JSON.toJSON()</font>`<font style="color:rgb(80, 80, 92);">。所以进行反序列化时的细节区别在于，</font>`<font style="color:rgb(83, 83, 96);">parse()</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">会识别并调用目标类的</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">setter</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">方法及某些特定条件的</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">getter</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">方法，而</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">parseObject()</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">由于多执行了</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">JSON.toJSON(obj)</font>`<font style="color:rgb(80, 80, 92);">，所以在处理过程中会调用反序列化目标类的所有</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">setter</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">和</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">getter</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">方法。</font>

<font style="color:rgb(80, 80, 92);">也就是说，我们用</font>`<font style="color:rgb(83, 83, 96);">parse()</font>`<font style="color:rgb(80, 80, 92);">反序列化会直接得到特定的类，而无需像</font>`<font style="color:rgb(83, 83, 96);">parseObject()</font>`<font style="color:rgb(80, 80, 92);">一样返回的是JSONObject类型的对象、还可能需要去设置第二个参数指定返回特定的类。</font>

```java
package moon5.fun.demo;

import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.parser.Feature;

public class StudentUnserialize {
    public static void main(String[] args) {
        String jsonString = "{\"@type\":\"moon5.fun.demo.Student\",\"age\":18,\"name\":\"moon\"}";
        Object obj = JSON.parse(jsonString, Feature.SupportNonPublicField);
        System.out.println(obj.toString());
        System.out.println(obj.getClass());
    }
}
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775627666561-e178b765-651b-4633-8f86-f91e5b836fb7.png)



# FastJson漏洞原理
FastJson在反序列化的时候会自动去寻找我们在@type中规定的类，然后在反序列化时自动调用该类的setter和getter方法

FastJson会对以下符合条件的方法进行调用

**<font style="color:rgb(80, 80, 92);">满足条件的setter：</font>**

+ <font style="color:rgb(80, 80, 92);">非静态函数</font>
+ <font style="color:rgb(80, 80, 92);">返回类型为void或当前类</font>
+ <font style="color:rgb(80, 80, 92);">参数个数为1个</font>

**<font style="color:rgb(80, 80, 92);">满足条件的getter：</font>**

+ <font style="color:rgb(80, 80, 92);">非静态方法</font>
+ <font style="color:rgb(80, 80, 92);">无参数</font>
+ <font style="color:rgb(80, 80, 92);">返回值类型继承自Collection或Map或AtomicBoolean或AtomicInteger或AtomicLong</font>

<font style="color:rgb(80, 80, 92);"></font>

## <font style="color:rgb(80, 80, 92);">漏洞原理</font>
<font style="color:rgb(80, 80, 92);">通过Fastjson反序列化漏洞，攻击者可以传入一个恶意构造的JSON内容，程序对其进行反序列化后得到恶意类并执行了恶意类中的恶意函数，进而导致代码执行。</font>

<font style="color:rgb(80, 80, 92);"></font>

<font style="color:rgb(80, 80, 92);">由前面demo知道，Fastjson使用</font>`<font style="color:rgb(83, 83, 96);">parseObject()</font>`<font style="color:rgb(80, 80, 92);">/</font>`<font style="color:rgb(83, 83, 96);">parse()</font>`<font style="color:rgb(80, 80, 92);">进行反序列化的时候可以指定类型。如果指定的类型太大，包含太多子类，就有利用空间了。例如，如果指定类型为Object或JSONObject，则可以反序列化出来任意类。例如代码写</font>`<font style="color:rgb(83, 83, 96);">Object o = JSON.parseObject(poc,Object.class)</font>`<font style="color:rgb(80, 80, 92);">就可以反序列化出Object类或其任意子类，而Object又是任意类的父类，所以就可以反序列化出所有类。</font>

<font style="color:rgb(80, 80, 92);"></font>

<font style="color:rgb(80, 80, 92);">由前面知道，在某些情况下进行反序列化时会将反序列化得到的类的构造函数、</font>`<font style="color:rgb(83, 83, 96);">getter</font>`<font style="color:rgb(80, 80, 92);">方法、</font>`<font style="color:rgb(83, 83, 96);">setter</font>`<font style="color:rgb(80, 80, 92);">方法执行一遍，如果这三种方法中存在危险操作，则可能导致反序列化漏洞的存在。换句话说，就是攻击者传入要进行反序列化的类中的构造函数、</font>`<font style="color:rgb(83, 83, 96);">getter</font>`<font style="color:rgb(80, 80, 92);">方法、</font>`<font style="color:rgb(83, 83, 96);">setter</font>`<font style="color:rgb(80, 80, 92);">方法中要存在漏洞才能触发。</font>

<font style="color:rgb(80, 80, 92);">我们到</font>`<font style="color:rgb(83, 83, 96);">DefaultJSONParser.parseObject(Map object, Object fieldName)</font>`<font style="color:rgb(80, 80, 92);">中看下，JSON中以@type形式传入的类的时候，调用</font>`<font style="color:rgb(83, 83, 96);">deserializer.deserialize()</font>`<font style="color:rgb(80, 80, 92);">处理该类，并去调用这个类的</font>`<font style="color:rgb(83, 83, 96);">setter</font>`<font style="color:rgb(80, 80, 92);">和</font>`<font style="color:rgb(83, 83, 96);">getter</font>`<font style="color:rgb(80, 80, 92);">方法：</font>

```java
public final Object parseObject(final Map object, Object fieldName) {
    ...
    // JSON.DEFAULT_TYPE_KEY即@type
    if (key == JSON.DEFAULT_TYPE_KEY && !lexer.isEnabled(Feature.DisableSpecialKeyDetect)) {
        ...
        ObjectDeserializer deserializer = config.getDeserializer(clazz);
        return deserializer.deserialze(this, clazz, fieldName);
```

总结一下就是如果在反序列化时指定的类或者类的子类中的构造方法、setter、getter方法中存在危险操作，则存在FastJson反序列化漏洞



## 漏洞Demo
我们修改上面的Demo示例，在setName方法中写一个命令执行代码

```java
    public void setName(String name) throws IOException {
        Runtime.getRuntime().exec("calc");
        this.name = name;
    }
```

编写PoC

```java
package moon5.fun.demo;

import com.alibaba.fastjson.JSON;

public class FastJsonPoC {
    public static void main(String[] args) {
        String payload = "{\"@type\":\"moon5.fun.demo.Student\",\"age\":18,\"name\":\"moon\"}";
        Object o = JSON.parseObject(payload, Object.class);
        System.out.println(o.toString());
    }
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775629691416-24d05777-ccb1-4dc4-b022-01bba8ca1dc7.png)
