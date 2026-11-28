---
title: "Unsafe 反射Bypass"
slug: kmzt5pgx9b0a7or8
doc_id: 271843536
category: "运行时安全"
path: "运行时安全 / 反射 / 反射绕过 / Unsafe"
created: 2026-05-29 11:57
updated: 2026-06-09 13:50
words: 7428
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/kmzt5pgx9b0a7or8
---
# 前言
<font style="color:rgb(0, 0, 0);">从JDK8迁移到更高版本的JDK时，在安全性方面做了很大的提升，从JDK9开始引入的模块化系统，到JDK16进一步加强。JDK的强封装是一个重要的特性，它旨在提高JDK的安全性和可维护性，同时减少对非标准、内部JDK实现细节的依赖。</font>**<font style="color:rgb(0, 0, 0);">JDK17及以后的版本默认对Java本身代码使用强封装</font>**<font style="color:rgb(0, 0, 0);">（Strong Encapsulation），这意味着使用反射访问JDK内部API的代码将不再被允许，</font>**<font style="color:rgb(0, 0, 0);">任何对java.*代码中的非公共字段和方法进行反射将抛出InaccessibleObjectException异常</font>**<font style="color:rgb(0, 0, 0);">。</font>

<font style="color:rgb(0, 0, 0);"></font>

**<font style="color:rgb(0, 0, 0);">测试</font>**

```plain
package moon5.fun;

import java.lang.reflect.Field;

public class Test {
    public static void main(String[] args) throws Exception{
        Runtime runtime = Runtime.getRuntime();
        Class<? extends Runtime> clazz = runtime.getClass();
        Field field = clazz.getDeclaredField("currentRuntime");
        field.setAccessible(true);
        System.out.println(field.get(null));
    }
}
```

JDK8运行，正常反射调用，且没有警告信息

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780057320253-42c2d33d-07e0-434b-8e07-8fbaf823385e.png)

在JDK9到JDK16版本下，可以正常反射调用，但是会出现警告信息

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780057374706-422d10b2-6e4c-497e-ad0c-97c782b81fcc.png)<font style="color:rgb(0, 0, 0);">在JDK17及以上版本下，反射调用失败，抛出异常java.lang.reflect.InaccessibleObjectException。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780057481217-9e319721-39c0-43d2-a855-61bbe54ed58f.png)



# Unsafe简介
<font style="color:rgb(0, 0, 0);">Unsafe是位于sun.misc包下的一个类，主要提供一些用于执行低级别、不安全操作的方法，如直接访问系统内存资源、自主管理内存资源等，这些方法在提升Java运行效率、增强Java语言底层资源操作能力方面起到了很大的作用。但由于Unsafe类使Java语言拥有了类似C语言指针一样操作内存空间的能力，这无疑也增加了程序发生相关指针问题的风险。在程序中过度、不正确使用Unsafe类会使得程序出错的概率变大，使得Java这种安全的语言变得不再“安全”，因此对Unsafe的使用一定要慎重。</font>



使用Unsafe类时，可以通过两个方法获取其类实例

+ 通过getUnsafe方法获得

需要<font style="color:rgb(0, 0, 0);">过Java命令行命令-Xbootclasspath/a把调用Unsafe相关方法的类A所在jar包路径追加到默认的bootstrap路径中，使得A被引导类加载器加载，从而通过Unsafe.getUnsafe方法安全的获取Unsafe实例。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780057872962-e5e58dc5-20e9-4bc3-9bcc-1b69393cec28.png)

+ 通过反射获取单例对象theUnsafe

```plain
package moon5.fun;

import java.lang.reflect.Field;

public class UnsafeTest {
    public static void main(String[] args) throws Exception{
        Class<?> name = Class.forName("sun.misc.Unsafe");
        Field field = name.getDeclaredField("theUnsafe");
        field.setAccessible(true);
        System.out.println(field.get(null));
    }
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780058133299-84c8f0e6-c7cf-4ee6-8232-86cbecc9a63d.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780058157694-aa3dd737-14b8-407f-ba87-6775b0e570ba.png)<font style="color:rgb(0, 0, 0);">如下图所示，Unsafe提供的API大致可分为内存操作、CAS、Class相关、对象操作、线程调度、系统信息获取、内存屏障、数组操作等几类。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780058368411-1a713d65-f76d-49e1-acf4-5a5b2c60e1f3.png)

<font style="color:rgb(0, 0, 0);">在Class相关部分主要提供Class和它的静态字段的操作相关方法，包含静态字段内存定位、定义类、定义匿名类、检验&确保初始化等。</font>

```plain
// 获取给定静态字段的内存地址偏移量，这个值对于给定的字段是唯一且固定不变的
public native long staticFieldOffset(Field f);
// 获取一个静态类中给定字段的对象指针
public native Object staticFieldBase(Field f);
// 判断是否需要初始化一个类，通常在获取一个类的静态属性的时候（因为一个类如果没初始化，它的静态属性也不会初始化）使用。 当且仅当ensureClassInitialized方法不生效时返回false。
public native boolean shouldBeInitialized(Class<?> c);
// 检测给定的类是否已经初始化。通常在获取一个类的静态属性的时候（因为一个类如果没初始化，它的静态属性也不会初始化）使用。
public native void ensureClassInitialized(Class<?> c);
// 定义一个类，此方法会跳过JVM的所有安全检查，默认情况下，ClassLoader（类加载器）和ProtectionDomain（保护域）实例来源于调用者
public native Class<?> defineClass(String name, byte[] b, int off, int len, ClassLoader loader, ProtectionDomain protectionDomain);
// 定义一个匿名类
public native Class<?> defineAnonymousClass(Class<?> hostClass, byte[] data, Object[] cpPatches);
```

<font style="color:rgb(56, 56, 56);">在对象操作部分主要包含对象成员属性相关操作及非常规的对象实例化方式等相关方法。</font>

```plain
// 返回对象成员属性在内存地址相对于此对象的内存地址的偏移量
public native long objectFieldOffset(Field f);
// 获得给定对象的指定地址偏移量的值，与此类似操作还有：getInt，getDouble，getLong，getChar等
public native Object getObject(Object o, long offset);
// 给定对象的指定地址偏移量设值，与此类似操作还有：putInt，putDouble，putLong，putChar等
public native void putObject(Object o, long offset, Object x);
// 从对象的指定偏移量处获取变量的引用，使用volatile的加载语义
public native Object getObjectVolatile(Object o, long offset);
// 存储变量的引用到对象的指定的偏移量处，使用volatile的存储语义
public native void putObjectVolatile(Object o, long offset, Object x);
// 有序、延迟版本的putObjectVolatile方法，不保证值的改变被其他线程立即看到。只有在field被volatile修饰符修饰时有效
public native void putOrderedObject(Object o, long offset, Object x);
// 绕过构造方法、初始化代码来创建对象
public native Object allocateInstance(Class<?> cls) throws InstantiationException;
```



# JDK17 Bypass
**<font style="color:rgb(0, 0, 0);">sun.misc和sun.reflect包可供所有JDK版本（包括JDK17）中的工具和库进行反射</font>**<font style="color:rgb(0, 0, 0);">，而在sun.misc包下就有着Unsafe类。那么该如何利用Unsafe来打破JDK17及以上的强封装module限制呢？</font>

<font style="color:rgb(0, 0, 0);">在Java中，setAccessible是一个用于改变Java反射时对私有属性或方法访问限制的方法。它是java.lang.reflect.AccessibleObject类的一个方法，该类是Field、Method和Constructor等类的超类。setAccessible(true)方法允许绕过Java的访问控制检查，从而访问私有（private）或受保护（protected）的属性和方法。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780058451031-0b433208-4949-4ebc-b6bf-6e4d033dd960.png)

<font style="color:rgb(56, 56, 56);">跟进</font><font style="color:rgb(0, 0, 0);">setAccessible方法，首先调用AccessibleObject类的静态方法checkPermission，该方法检查当前的安全策略是否允许改变访问控制；如果不允许，会抛出SecurityException。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780058522926-3a60a164-cf36-4b16-9800-a9503cfa7ca0.png)<font style="color:rgb(0, 0, 0);">接着，当设置非公共字段或方法的访问权限为true时，会调用checkCanSetAccessible方法，这个方法检查调用setAccessible方法的类是否有权限改变访问控制。Reflection.getCallerClass()方法获取调用setAccessible方法的类，不包括匿名内部类。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780058659729-a55d5381-53da-4a17-a1af-16ffe977e828.png)<font style="color:rgb(0, 0, 0);">跟进java.lang.reflect.AccessibleObject#checkCanSetAccessible方法，可以看到，callerModule获取调用者的模块，declaringModule获取声明成员（方法或字段）的类的模块，如果调用者的模块与声明成员的类的模块相同，或者调用者是未知模块（Object.class.getModule()通常返回null），则允许访问。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780059021387-0cc0f375-abad-409f-9911-18fe6cdcc23f.png)

<font style="color:rgb(60, 72, 88);">只要判断我们调用者类和目标类是一个module，或者</font>**<font style="color:rgb(60, 72, 88);">调用类的module和Object类的module一样</font>**<font style="color:rgb(60, 72, 88);">，就可以有修改权限</font>

<font style="color:rgb(0, 0, 0);">因此，可以尝试利用Unsafe类来修改当前类的module属性和java.*下类的module属性一致来进行绕过。</font>

<font style="color:rgb(0, 0, 0);">在Unsafe类中，存在方法getAndSetObject，该方法是一个用于原子操作的方法，它主要用于在多线程环境下对对象的字段进行安全的更新操作，类似于反射赋值，可以利用其修改调用类的module。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780059421278-202cd600-e2c3-4c4d-8eda-eca0fc512908.png)

## 代码示例
不过在高版本的JDK17中对sun.misc包进行了限制，不能直接import，我们需要再绕一下

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780060803039-c85bb88f-f79c-41ad-8a35-26ed4b79b91d.png)

```plain
package moon5.fun;

import java.lang.reflect.Field;
import java.lang.reflect.Method;

public class UnsafeBypass17 {
    public static void main(String[] args) throws Exception{
        //先获取Unsafe实例
        Class<?> unsafeClass = Class.forName("sun.misc.Unsafe");
        Field theUnsafe = unsafeClass.getDeclaredField("theUnsafe");
        theUnsafe.setAccessible(true);
        Object unsafe = theUnsafe.get(null);
        //获取objectFieldOffset方法
        Method objectFieldOffset = unsafeClass.getMethod("objectFieldOffset", Field.class);
        //获取getAndSetObject方法
        Method getAndSetObject = unsafeClass.getMethod("getAndSetObject", Object.class, long.class, Object.class);

        //获取Runtime.class和它的module字段偏移量
        Class<? extends Runtime> runtimeClass = Runtime.getRuntime().getClass();
        long moduleOffset = (long) objectFieldOffset.invoke(unsafe, Class.class.getDeclaredField("module"));

        //修改Runtime的模块
        Module module = UnsafeBypass17.class.getModule();
        getAndSetObject.invoke(unsafe, runtimeClass, moduleOffset, module);

        //通过反射获取Runtime的私有属性
        Field currentField = runtimeClass.getDeclaredField("currentRuntime");
        currentField.setAccessible(true);
        System.out.println(currentField.get(null));


    }
}

```

成功绕过

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780061793247-5e9ba0d0-db73-4d06-a161-a26801eb7f7e.png)
