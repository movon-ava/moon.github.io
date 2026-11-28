---
title: "JVM入门"
slug: bgbuy2dfggl41ud5
doc_id: 266187445
category: "运行时安全"
path: "运行时安全 / JVM"
created: 2026-04-17 03:36
updated: 2026-05-29 03:43
words: 5837
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/bgbuy2dfggl41ud5
---
在本章我们会学习以下的东西

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1779974122291-aea57590-583d-4dc4-82be-9e0e7a766ebd.png)

# 什么是JVM
**定义**

Java程序也就是二进制字节码的运行环境



**作用**

+ 跨平台支持
+ 自动内存管理，垃圾回收功能，减少内存泄漏的可能
+ 数组下标越界检查，防止覆盖其他内存
+ 多态



**比较**

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1776408457663-82f9b17e-f7e2-4abb-98c7-7152d2a57f6d.png)





# 运行时数据区域
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1779974236788-497a868d-cde2-43f2-ae67-b7ba362f3c44.png)

## 程序计数器
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1779972495010-5b87f39e-f705-4036-9e2a-5bac7141c3f3.png)

**存储**： 当前线程所执行的字节码的行号指示器。(执行native方法时为空)



程序计数器是线程私有的，不会因为线程时间片的切换而导致执行指令的错误，每个线程都有独属于自己的程序计数器

并且程序计数器是不会出现内存溢出的



## JVM栈
栈是线程运行时所需的内存空间，先进后出

**存储**： Java方法执行过程中的栈帧(每个方法创建一个栈帧)，存储局部变量表，操作数栈，动态链接，方法出口等信息。

局部变量表存放了编译期可知的各种基本数据类型、对象引用和return Address(指向了一条字节码指令的地址)类型。

虚拟机参数设置：-Xss设置虚拟机栈的大小



## 本地方法栈
为本地方法服务，JVM规范没有对这块做太多约定，有的虚拟机直接把本地方法栈和虚拟机栈合二为一。



## Java堆
先进先出

**存储**： 存储对象实例；

垃圾收集器管理的主要区域；



虚拟机参数设置：

-Xmx 最大值

-Xms最小值



## 方法区
存储： 存储已加载的类信息，常量，静态变量，即时编译器编译后的代码；



垃圾收集行为在此区域比较少发生；



运行时常量池是方法区的一部分：用于存放编译器生成的各种字面量(static final)和符号引用。



:::info
方法区包含class文件信息，class文件信息包含：魔数，版本号，常量池，类父类和接口数组，字段，方法等信息。方法区和常量池



一个class文件对应一个常量池，为静态常量池。JDK运行时，会根据静态常量池生成对应的运行时常量池。



JDK7之前运行时常量池逻辑包含字符串常量池，此时hotspot虚拟机对方法区的实现为永久带；



JDK7字符串常量池从方法区移到了堆中，这里只是把字符串常量池单独拿到了堆中，运行时常量池剩下的东西还在方法区，也就是hotspot的永久带；



JDK8中 hotspot移除了永久带，用元空间取代，此时字符串常量池还在堆中，运行时常量池还在方法区，只不过方法区的实现从永久带变成了元空间



JDK8的元空间不在JVM运行时数据区，而在本地内存，此时本地内存包括：元数据区(元空间)和直接内存。



:::



## 直接内存
不属于JVM运行时数据区；jdk1.4+ NIO可以使用native函数库分配堆外内存。



虚拟机参数设置：-XX:MaxDirectMemorySize。



当各区内存大于物理内存限制的时候，会抛出OOM异常。



# JVM运行时数据区域工作原理
上面对JVM运行时各个区域做了简单的描述，下面我们将介绍各个区域之间是如何工作的

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780021508167-49affa62-2faa-4fac-b0e3-84f95e56b09e.png)

**线程**：每个线程都有对应的程序计数器，虚拟机栈，本地方法栈；

**虚拟机栈：**假设有如下调用关系：ClassA.invokeA() -> ClassB.invokeB() -> ClassB.doInvokeB() -> ClassC.execute()，则会生成以上的虚拟机栈，每个方法调用，都有一个栈帧入栈，调用完成，栈帧从虚拟机栈上出栈；虚拟机栈是一个LIFO(先进后出)的栈；

**栈帧**：栈帧包含以下内容：

**本地变量表**：本地变量表长度编译期确定，一个本地变量(Slot)可以存32位以内的数据，可以保存类型为 int, short, reference, byte, char, floath和returnAddress的数据，两个本地变量可以保存类型为long和double的数据；

**操作数栈**：每个栈帧内部都包含一个称为操作数栈的后进先出栈，提供给方法计算过程使用；

**动态链接**：每个栈帧都包含一个指向运行时常量池中该栈帧所属方法的引用来支持方法调用过程中的动态链接；Class文件的常量池中包含了大量的符号引用，字节码中的方法调用指令以常量池中指向的符号引用作为参数，这些符号引用通过两种方式最终转换为直接引用：

**静态解析：**一部分在类加载阶段或者第一次使用的时候转换为直接引用；

**动态链接：**在运行期间转换为直接引用；

**返回地址：**在方法退出之后，需要返回到方法被调用的位置继续执行；退出时可能需要执行的操作：

恢复上层方法局部变量表和操作数栈；

如有有返回值，把该值压入调用者栈帧的操作数栈中；

调整PC计数器的值以指向方法调用指令的下一条指令地址。

线程可以访问Java堆和方法区。



## 思考
1. **局部对象和局部int类型变量分别存储在哪里**
+ 局部int类型变量存储在JVM虚拟机栈中，具体存储在当前栈帧的局部变量表中
+ 局部对象存储在JVM堆中，对象的引用存储在当前栈帧的局部变量表中



2. **有如下代码，尝试使用javap工具生成虚拟机汇编代码，查看汇编代码中的本地变量表，以及使用操作数栈和局部变量表的相关指令**

```plain
package moon5.fun;

public class Test {
    public static void addOperation() {
        int a = 1;
        int b = 2;
        int c = a + b;
    }
}
```

```plain
javac -g Test.java
javap -v Test.class
```

```plain
Classfile /F:/RuntimeSec/jvm/src/main/java/moon5/fun/Test.class
  Last modified 2026-5-29; size 266 bytes
  MD5 checksum a10dbd1d5c950ff270da28e9999503c1
  Compiled from "Test.java"
public class moon5.fun.Test
  minor version: 0
  major version: 52
  flags: ACC_PUBLIC, ACC_SUPER
Constant pool:
   #1 = Methodref          #3.#11         // java/lang/Object."<init>":()V
   #2 = Class              #12            // moon5/fun/Test
   #3 = Class              #13            // java/lang/Object
   #4 = Utf8               <init>
   #5 = Utf8               ()V
   #6 = Utf8               Code
   #7 = Utf8               LineNumberTable
   #8 = Utf8               addOperation
   #9 = Utf8               SourceFile
  #10 = Utf8               Test.java
  #11 = NameAndType        #4:#5          // "<init>":()V
    flags: ACC_PUBLIC
    Code:
      stack=1, locals=1, args_size=1
         0: aload_0
         1: invokespecial #1                  // Method java/lang/Object."<init>":()V
         4: return
      LineNumberTable:
        line 3: 0

  public static void addOperation();
    descriptor: ()V
    flags: ACC_PUBLIC, ACC_STATIC
    Code:
      stack=2, locals=3, args_size=0
        0: iconst_1        // 将常量 1 压入操作数栈
        1: istore_0        // 将栈顶元素弹出，存入局部变量表索引为 0 的位置 (变量 a)
        2: iconst_2        // 将常量 2 压入操作数栈
        3: istore_1        // 将栈顶元素弹出，存入局部变量表索引为 1 的位置 (变量 b)
        4: iload_0         // 将局部变量表索引 0 的值 (a) 压入栈
        5: iload_1         // 将局部变量表索引 1 的值 (b) 压入栈
        6: iadd            // 弹出栈顶两个元素相加，结果压回栈顶
        7: istore_2        // 将栈顶结果弹出，存入局部变量表索引为 2 的位置 (变量 c)
        8: return          // 方法返回
      LineNumberTable:
        line 5: 0
        line 6: 2
        line 7: 4
        line 8: 8
      LocalVariableTable:
        Start  Length  Slot  Name   Signature
            2       7     0     a   I
            4       5     1     b   I
            8       1     2     c   I
}
SourceFile: "Test.java"
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780023208204-07258579-b877-47fe-ba60-945c1d1a5f2f.png)

局部变量表：

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780023548370-7163a802-822b-4f6a-aaeb-8eeff391a125.png)



3. **线程是如何访问堆中创建的对象的呢？对象在虚拟机中如何存储？**

****

****

# HotSpot虚拟机中的对象
## 对象的内存布局
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780023794654-34fa5c04-26ac-46f1-a05e-ed350e9dc78c.png)

## 对象的访问定位
对象的访问定位有两种方式：直接使用指针访问，通过句柄访问

### 指针访问
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780023951697-5275086c-79c9-40a9-afe2-d0fdc8575b1e.png)

我们的Java程序通过栈上的reference数据来操作堆上的具体对象。reference指向了堆中的具体对象



### 句柄访问
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780024068826-d9649101-7b95-4a67-ae72-1c1f6cc12737.png)如上图，句柄中包含了对象实例数据与类型数据各自的具体地址信息。



使用指针访问方式的好处是速度快；

使用句柄访问的最大好处是reference中存储的是稳定的句柄地址，垃圾回收移动对象的时候，只会改变句柄中实例数据指针，而reference本身不需要修改。



# 运行时栈帧结构
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780024548064-f09f0f26-3973-44e5-ac71-c43940415a7d.png)

假设有如下调用关系：ClassA.invokeA() -> ClassB.invokeB() -> ClassB.doInvokeB() -> ClassC.execute()，则会生成以上的虚拟机栈，每个方法调用，都有一个栈帧入栈，调用完成，栈帧从虚拟机栈上出栈；虚拟机栈是一个LIFO的栈。

## 栈帧
每个栈帧都包括局部变量表、操作数栈、动态链接、方法返回地址和其他的附加信息。

### 局部变量表-<font style="color:rgb(18, 18, 18);">LocalVariableTable</font>
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780024726742-74e95806-c8d9-4f9c-bc2e-9e9017baa04a.png)

一个本地变量(Slot)可以存32位以内的数据，可以保存类型为 int, short, reference, byte, char, floath和returnAddress的数据，两个本地变量可以保存类型为long和double的数据；



### 栈帧的内存空间
在程序编译完成生成class文件之后，其实就已经确定了局部变量表的大小，以及操作数栈的大小。

以下面这个例子进行演示，编译成class文件之后，查看对应的JVM指令

```plain
package moon5.fun;

public class ClassTest implements TestIntf{

    private int a = 0;

    @Override
    public void init(String title) {
        String tmp = "test method";
        a = 1;
    }

    public int getA() {
        return a;
    }

}

interface TestIntf {

    void init(String title);

}
```

```plain
  public void init(java.lang.String);
    descriptor: (Ljava/lang/String;)V
    flags: ACC_PUBLIC
    Code:
      stack=2, locals=3, args_size=2
         0: ldc           #3                  // String test method
         2: astore_2
         3: aload_0
         4: iconst_1
         5: putfield      #2                  // Field a:I
         8: return
      LineNumberTable:
        line 9: 0
        line 10: 3
        line 11: 8
      LocalVariableTable:
        Start  Length  Slot  Name   Signature
            0       9     0  this   Lmoon5/fun/ClassTest;
            0       9     1 title   Ljava/lang/String;
            3       6     2   tmp   Ljava/lang/String;
```

在编译为class后，操作数栈和局部变量表的大小就已经确定了

注意：非static方法的局部变量表索引0的位置是this



局部变量表不像类变量有准备阶段赋值初始化，如果没有显示的在方法中给局部变量赋值，是读取不了变量的。



至于线程执行的时候，创建对象，都是在堆中分配的，栈帧指针保存了对象的引用，引用大小是固定的
