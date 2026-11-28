---
title: "EL表达式"
slug: itgpsxftzto1x5e0
doc_id: 266023499
category: "漏洞研究"
path: "漏洞研究 / 框架"
created: 2026-04-16 04:38
updated: 2026-04-16 05:23
words: 6674
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/itgpsxftzto1x5e0
---
# OGNL表达式
<font style="color:rgb(80, 80, 92);">OGNL 是 Object-Graph Navigation Language 的缩写，它是一种功能强大的表达式语言（Expression Language，简称为 EL），通过它简单一致的表达式语法，可以存取对象的任意属性，调用对象的方法，遍历整个对象的结构图，实现字段类型转化等功能。它使用相同的表达式去存取对象的属性。</font>

+ <font style="color:rgb(80, 80, 92);">这是很官方的说法，说白了就是 EL 表达式，因为之前学过一点 EL 表达式，其实 OGNL 表达式，还有 S2 系列漏洞的 payload 都非常像 EL 表达式。</font>

<font style="color:rgb(80, 80, 92);"></font>

# <font style="color:rgb(80, 80, 92);">OGNL三要素</font>
+ **<font style="color:rgb(80, 80, 92);">表达式（Expression）</font>**<font style="color:rgb(80, 80, 92);">：</font>

<font style="color:rgb(80, 80, 92);">表达式是整个 OGNL 的核心内容，所有的 OGNL 操作都是针对表达式解析后进行的。通过表达式来告诉 OGNL 操作到底要干些什么。因此，表达式其实是一个带有语法含义的字符串，整个字符串将规定操作的类型和内容。OGNL 表达式支持大量的表达式，如 “链式访问对象”、表达式计算、甚至还支持 Lambda 表达式。</font>

+ **<font style="color:rgb(80, 80, 92);">Root 对象</font>**<font style="color:rgb(80, 80, 92);">：</font>

<font style="color:rgb(80, 80, 92);">OGNL 的 Root 对象可以理解为 OGNL 的操作对象。当我们指定了一个表达式的时候，我们需要指定这个表达式针对的是哪个具体的对象。而这个具体的对象就是 Root 对象，这就意味着，如果有一个 OGNL 表达式，那么我们需要针对 Root 对象来进行 OGNL 表达式的计算并且返回结果。</font>

+ **<font style="color:rgb(80, 80, 92);">上下文环境</font>**<font style="color:rgb(80, 80, 92);">：</font>

<font style="color:rgb(80, 80, 92);">有个 Root 对象和表达式，我们就可以使用 OGNL 进行简单的操作了，如对 Root 对象的赋值与取值操作。但是，实际上在 OGNL 的内部，所有的操作都会在一个特定的数据环境中运行。这个数据环境就是上下文环境（Context）。OGNL 的上下文环境是一个 Map 结构，称之为 OgnlContext。Root 对象也会被添加到上下文环境当中去。</font>

<font style="color:rgb(80, 80, 92);">说白了上下文就是一个 MAP 结构，它实现了 java.utils.Map 的接口。</font>

<font style="color:rgb(80, 80, 92);"></font>

# <font style="color:rgb(80, 80, 92);">基础使用</font>
导入依赖

```java
<dependency>
	<groupId>ognl</groupId>
	<artifactId>ognl</artifactId>
	<version>3.1.19</version>
</dependency>
```

创建两个实体类

**Address.java**

```java
package moon5.fun.pojo;

public class Address {
    private String port;
    private String address;


    public Address() {
    }

    public Address(String port, String address) {
        this.port = port;
        this.address = address;
    }

    public String getPort() {
        return port;
    }

    public void setPort(String port) {
        this.port = port;
    }

    public String getAddress() {
        return address;
    }

    public void setAddress(String address) {
        this.address = address;
    }
}

```

**User.java**

```java
package moon5.fun.pojo;

public class User {
    private String name;
    private int age;
    private Address address;

    public User() {
    }

    public User(String name, int age, Address address) {
        this.name = name;
        this.age = age;
        this.address = address;
    }

    public User(String name, int i) {
        this.name = name;
        this.age = i;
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

    public Address getAddress() {
        return address;
    }

    public void setAddress(Address address) {
        this.address = address;
    }
}

```

OGNL通过getValue方法获取对象，并访问对象当中的值



## 访问Root对象
OGNL使用链式风格的方式进行对象的访问

**VisitRoot.java**

```java

package moon5.fun.ognl;

import moon5.fun.pojo.Address;
import moon5.fun.pojo.User;
import ognl.Ognl;

public class VisitRoot {
    public static void main(String[] args) throws Exception {
        User user = new User("moon", 18);
        Address address = new Address("9876", "地球");
        user.setAddress(address);
        System.out.println(Ognl.getValue("name", user));
        System.out.println(Ognl.getValue("address", user).toString());
        System.out.println(Ognl.getValue("address.port", user));

    }
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1776315456037-a850ecff-3297-4572-8101-da1b383d508a.png)

## 访问上下文对象
```java
package moon5.fun.ognl;

import moon5.fun.pojo.Address;
import moon5.fun.pojo.User;
import ognl.Ognl;

import java.util.HashMap;
import java.util.Map;

public class VisitContext {
    public static void main(String[] args) throws Exception{
        User user = new User("moon", 18);
        Address address = new Address("330108", "地球");
        user.setAddress(address);
        Map<String, Object> context = new HashMap<String, Object>();
        context.put("init", "hello");
        context.put("user", user);
        System.out.println(Ognl.getValue("#init", context, user));
        System.out.println(Ognl.getValue("#user.address", context, user));
        System.out.println(Ognl.getValue("name", context, user));
    }
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1776315931064-2bf48e53-9ecd-403d-9cfd-49c0241496d7.png)

## 访问静态变量和方法
OGNL也可以通过格式如<font style="color:rgb(83, 83, 96);background-color:rgb(242, 242, 242);">\@[class]@[field/method ()]的形式去方法对象的静态变量或者静态方法</font>

**<font style="color:rgb(83, 83, 96);background-color:rgb(242, 242, 242);">VisitStatic.java</font>**

```java
package moon5.fun.ognl;

import ognl.Ognl;
import ognl.OgnlException;

public class VisitStatic {

    public static String ONE = "VisitStatic Success";

    public static void testMethod() {
        System.out.println("Test");
    }

    public static void main(String[] args) throws Exception{
        AtVisit();
    }
    public static void AtVisit() throws OgnlException {
        Object object1 = Ognl.getValue("@moon5.fun.ognl.VisitStatic@ONE", null);
        Object object2 = Ognl.getValue("@moon5.fun.ognl.VisitStatic@testMethod()", null);
        System.out.println(object1);
        System.out.println(object2);
    }
}


```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1776316372792-c9ea1aa3-2a48-4319-aa8b-980de213a05c.png)

为什么会多返回一个null？

因为testMethod方法是没有返回值的，证明testMethod方法在getValue时就已经被执行



## 方法调用
<font style="color:rgb(80, 80, 92);">如果需要调用 Root 对象或者上下文对象当中的方法也可以使用</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">.</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">方法的方式来调用。甚至可以传入参数。就和正常的方法调用是一样的。</font>

<font style="color:rgb(80, 80, 92);">赋值的时候可以选择上下文当中的元素进行给 Root 对象的 name 属性赋值。</font>

```java
package moon5.fun.ognl;

import moon5.fun.pojo.User;
import ognl.Ognl;

import java.util.HashMap;
import java.util.Map;

public class MethodCall {
    public static void main(String[] args) throws Exception {
        User user = new User();
        Map<String, Object> context = new HashMap<String, Object>();
        context.put("name", "moon");
        context.put("password", "password");
        System.out.println(Ognl.getValue("getName()", context, user));
        Ognl.getValue("setName(#name)", context, user);
        System.out.println(Ognl.getValue("getName()", context, user));
    }
}
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1776316626010-64ab3289-eb66-4164-8edf-7ea3e7cdd886.png)



## 创建对象
<font style="color:rgb(80, 80, 92);">OGNL 支持直接使用表达式来创建对象。主要有三种情况：</font>

+ <font style="color:rgb(80, 80, 92);">构造 List 对象：使用 {}, 中间使用 ‘,’ 进行分割如</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">{"aa", "bb", "cc"}</font>`
+ <font style="color:rgb(80, 80, 92);">构造 Map 对象：使用 #{}，中间使用 ， 进行分割键值对，键值对使用 ‘:’ 区分，如 </font>`<font style="color:rgb(83, 83, 96);">#{"key1" : "value1", "key2" : "value2"}</font>`
+ <font style="color:rgb(80, 80, 92);">构造任意对象：直接使用已知的对象的构造方法进行构造。</font>

```java
package moon5.fun.ognl;

import ognl.Ognl;

public class CreateObject {
        public static void main(String[] args) throws Exception{
            System.out.println(Ognl.getValue("#{'key1':'value1'}", null));
            System.out.println(Ognl.getValue("{'key1','value1'}", null));
            System.out.println(Ognl.getValue("new moon5.fun.pojo.User()", null));

    }
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1776316773930-dec990e2-c3fc-463a-a40a-215a5001853b.png)



不论是之前的静态方法调用还是创建对象，都存在攻击面

```java
package moon5.fun.ognl;

import ognl.Ognl;

public class EvilCalc {
    public static void main(String[] args) throws Exception {
        Ognl.getValue("new java.lang.ProcessBuilder(new java.lang.String[]{\"calc\"}).start()", null);
    }
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1776316959473-6acb04df-5f09-4083-9b82-d520cc404967.png)
