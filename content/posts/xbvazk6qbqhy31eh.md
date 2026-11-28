---
title: "Java反射"
slug: xbvazk6qbqhy31eh
doc_id: 255380703
category: "运行时安全"
path: "运行时安全 / 反射"
created: 2026-01-31 05:11
updated: 2026-10-10 06:51
words: 21591
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/xbvazk6qbqhy31eh
---
# java反射机制
Java反射是Java非常重要的动态特性。通过使用反射我们不仅可以获取到任何类的成员方法、成员变量、构造方法等信息，还可以动态创建java类实例、调用任意的类方法、修改任意的类成员变量值等。Java反射机制是Java语言的动态性的重要体现，也是Java的各种框架底层实现的灵魂



## 动态调用/静态调用
在java中。静态调用是我们编写代码的常规方式，动态调用通常是指通过反射机制在运行时进行的调用

+ 静态调用追求的是安全和效率
+ 动态调用追求的是扩展性和通用性



**1.语法区别**

+ 静态调用--编译时确定

```plain
Runtime runtime = Runtime.getRuntime();
runtime.exec("whoami"); // 编译器明确知道你要调用 exec
```

+ 动态调用--运行时确定

```plain
Object runtime = Class.forName("java.lang.Runtime")
                      .getMethod("getRuntime").invoke(null);
Method execMethod = runtime.getClass().getMethod("exec", String.class);
execMethod.invoke(runtime, "whoami"); // 只有代码运行到这一行，才去找 exec 方法
```

**2. 核心区别维度**

| 维度 | 直接调用 (Direct Call) | 动态调用 (Dynamic/Reflection Call) |
| --- | --- | --- |
| **确定时机** | **编译期**：代码写死，编译器检查方法是否存在。 | **运行期**：程序跑起来后，根据字符串名动态寻找。 |
| **类型安全** | **高**：如果参数传错或方法名写错，编译报错。 | **低**：写错方法名或传错参数，编译没事，运行崩溃。 |
| **性能消耗** | **极低**：JVM直接跳转指令，甚至会进行“内联”优化。 | **高**：涉及查表、安全检查、参数封装/拆箱，速度慢数倍。 |
| **权限约束** | **严格**：受 public/private 限制。 | **可突破**：可通过 setAccessible(true) 调用私有方法。 |
| **灵活性** | **差**：想改调用的方法，必须修改源码并重新编译。 | **极强**：可以根据配置文件、用户输入动态改变行为。 |




## 获取Class对象
:::info
JVM为每个class类都创建了对应的Class实例，并在实例中保存了该类的所有信息。因此，只要获得了某个Class实例就可以通过该Class实例来获取对应类的信息

:::

Java反射机制操作的是java.lang.Class对象，在进行反射操作之前需要先获取到Class对象



**获取类class对象的方法**

1. **类名.class  moon5.fun.sec.Test.class**
2. **Class.forName("moon5.fun.sec.Test")**
3. **ClassLoader.getSystemClassLoader().loadClass("moon5.fun.classloder.Test")**

****

**获取数组类型的class对象需要使用Java类型的描述符方式**

```plain
Class<?> doubleArray  = Class.forName("[D");//相当于double.class
Class<?> cStringArray = Class.forName("[[Ljava.lang.String;");//相当于string[][].class
```



**获取Runtime类Class对象示例**

```plain
Class<?> runtimeClass1 = java.lang.Runtime.class;
Class<?> runtimeClass2 = Class.forName("java.lang.Runtime");
Class<?> runtimeClass3 = ClassLoader.getSystemClassLoader().loadClass("java.lang.Runtime");
```



**获取内部类Class对象**

反射调用内部类的时候需要使用<font style="background-color:#D8DAD9;"> $ </font>来代替<font style="background-color:#D8DAD9;"> . </font> 

例如moon5.fun.sec.Test类中有个Hello的内部类，那么调用的时候需要将类名写成<font style="background-color:#D8DAD9;">moon5.fun.sec.Test$Hello</font>



## Runtime命令执行
**不通过反射来进行命令执行**

:::info
InputStream inputStream = Runtime.getRuntime().exec("whoami").getInputStream();  
System.out.println(IOUtils.toString(inputStream,"GBK"));

:::



**反****射Runtime来进行命令执行**

:::info
//获取Runtime的class对象  
Class runtimeClass = Class.forName("java.lang.Runtime");  
  
//获取Runtime的构造方法  
Constructor declaredConstructor = runtimeClass.getDeclaredConstructor();  
  
//设置访问权限  
declaredConstructor.setAccessible(true);  
  
//通过构造方法获取Runtime实例，等价于new Runtime()  
Runtime runtimeInstance = (Runtime) declaredConstructor.newInstance();  
  
//获取exec方法，参数1是方法名，参数2是方法需要的参数类型  
Method runtimeMethod = runtimeClass.getDeclaredMethod("exec", String.class);  
  
//调用方法，参数1是类实例对象，参数2是调用方法所需要的参数  
Process execInvoke = (Process) runtimeMethod.invoke(runtimeInstance, "whoami");  
InputStream inputStream = execInvoke.getInputStream();  
System.out.println(IOUtils.toString(inputStream,"GBK"));

:::



## 反射调用类方法
Class对象提供了一个获取某个类所有的成员方法的方法，也可以通过指定方法名和方法参数类型来获取指定的成员方法

**获取当前类所有的成员方法**

```plain
  Method[] rtmethod = runtimeClass.getDeclaredMethods();

  for (Method method : rtmethod) {
      System.out.println(method);
  }
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1770603941340-042e2240-2a62-42b1-a376-a9665cc08e6d.png)

**获取指定成员方法**

```plain
Method rtmethod = runtimeClass.getDeclaredMethod("exec", String.class);
System.out.println(rtmethod);
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1770604064558-cc917264-e591-4737-a1c7-feb3e663e163.png)

:::info
getDeclaredMethod可以获取本类所有方法，包括private和protected

getMethod可以获取本类和父类所有公开的方法****

:::

**调用类方法**

在获取到类方法后，可以通过Method的invoke方法来调用类方法

```plain
rtmethod.invoke(obj,"whoami");
```

如果要调用的方法是静态方法，那么第一个参数类实例对象为null即可

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1770723630210-0ef706dd-1415-4eaa-b000-18a74687f469.png)

```plain
//获取Intager.parseInt方法，参数类型为String
Method me = Integer.class.getMethod("parseInt", String.class);
//调用parseInt方法
Integer n = (Integer) me.invoke(null, "123456");
System.out.println(n);
```

## 反射调用成员变量
**获取当前类的所有成员变量**

```plain
Field[] fileds = runtimeClass.getDeclaredFields();
```

**获取当前类指定的成员变量**

```plain
Filed filed = runtimeClass.getDeclaredField("变量名");
```

**获取成员变量值**

```plain
Object o = field.get(类实例);
```

非公开的成员变量需要先设置访问权限

**设置成员变量值**

```plain
field.set(类实例对象,修改后的值);
```

**修改被final修饰的成员变量**

通过反射修改被final修饰的成员变量我们需要先修改成员方法，来去掉final关键字

```plain
Class<?> aClass = Class.forName("moon5.fun.sec.Test");
Constructor<?> declaredConstructor = aClass.getDeclaredConstructor();
Object obj = declaredConstructor.newInstance();

//获取field对象，设置访问权限
Field field = aClass.getDeclaredField("testField");
field.setAccessible(true);
System.out.println("原值：" + field.get(obj));

//去掉final修饰符
Field modifiersField = Field.class.getDeclaredField("modifiers");
modifiersField.setAccessible(true);
modifiersField.setInt(field, field.getModifiers() & ~Modifier.FINAL);

//修改值
field.set(obj,"Hello World");
System.out.println("修改后的值：" + field.get(obj));
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1770606441320-4a5d42a4-4e83-4602-abf4-18575641188b.png)



### 补充
**forName**

```plain
Class.forName(className)
// 等于
Class.forName(className, true, currentLoader)
```

Class.forName在获取类实例的时候会执行 static{} 静态代码块里的内容，可以通过第二个参数来指定是否执行

```plain
public class ClassloderTest {

    public static void main(String[] args) throws Exception{
        Class.forName("moon5.fun.sec.classloder.Test1");
        //参数1：类全限定名
        //参数2：是否初始化
        //参数3：类加载器
        Class.forName("moon5.fun.sec.classloder.Test2",false,Thread.currentThread().getContextClassLoader());
    }

}

class Test1 {
    static {
        System.out.println("test1");
    }
}

class Test2 {
    static {
        System.out.println("test2");
    }
}
```

在Java中，类加载过程分为三个阶段：加载--链接--初始化

第一个forName会强制要求JVM完成初始化阶段。

第二个forName只完成了加载和链接阶段。此时JVM已经生成了CLass对象，但没有执行任何静态初始化逻辑



`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">Class.forName("类名")</font>`<font style="color:rgb(31, 35, 40);">默认会初始化被加载类的静态属性和方法，因此可以注入恶意代码</font>

```plain
public class Test {
    static {
        try {
            Runtime.getRuntime().exec("calc");
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
```

## 
# Java动态代理
`<font style="background-color:rgb(247, 247, 247);">Java</font>`<font style="color:rgb(51, 51, 51);">反射提供了一种类动态代理机制，可以通过代理接口实现类来完成程序无侵入式扩展。</font>

**动态代理就是在程序运行期间，直接在内存中生成代理对象，而不需要手写 .java 代理类文件。**

**<font style="color:rgb(51, 51, 51);">Java动态代理主要使用场景：</font>**

1. <font style="color:rgb(51, 51, 51);">统计方法执行所耗时间。</font>
2. <font style="color:rgb(51, 51, 51);">在方法执行前后添加日志。</font>
3. <font style="color:rgb(51, 51, 51);">检测方法的参数或返回值。</font>
4. <font style="color:rgb(51, 51, 51);">方法访问权限控制。</font>
5. <font style="color:rgb(51, 51, 51);">方法</font>`<font style="background-color:rgb(247, 247, 247);">Mock</font>`<font style="color:rgb(51, 51, 51);">测试。</font>

:::info
根据Java动态代理的主要使用场景不难看出，底层其实就是将字节码生成技术封装成了一个好用的API。

:::



## JDK原生动态代理
<font style="color:rgb(51, 51, 51);">创建动态代理类会使用到</font>`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">java.lang.reflect.Proxy</font>`<font style="color:rgb(51, 51, 51);">类和</font>`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">java.lang.reflect.InvocationHandler</font>`<font style="color:rgb(51, 51, 51);">接口。</font>`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">java.lang.reflect.Proxy</font>`<font style="color:rgb(51, 51, 51);">主要用于生成动态代理类</font>`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">Class</font>`<font style="color:rgb(51, 51, 51);">、创建代理类实例，该类实现了</font>`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">java.io.Serializable</font>`<font style="color:rgb(51, 51, 51);">接口。</font>

`**<font style="background-color:rgb(247, 247, 247);">Proxy</font>**`**类主要方法：**

```java
package java.lang.reflect;

import java.lang.reflect.InvocationHandler;

/**
 * Creator: yz
 * Date: 2020/1/15
 */
public class Proxy implements java.io.Serializable {

  // 省去成员变量和部分类方法...

    /**
     * 获取动态代理处理类对象
     *
     * @param proxy 返回调用处理程序的代理实例
     * @return 代理实例的调用处理程序
     * @throws IllegalArgumentException 如果参数不是一个代理实例
     */
    public static InvocationHandler getInvocationHandler(Object proxy)
            throws IllegalArgumentException {
        ...
    }

    /**
     * 创建动态代理类实例
     *
     * @param loader     指定动态代理类的类加载器
     * @param interfaces 指定动态代理类的类需要实现的接口数组
     * @param h          动态代理处理类
     * @return 返回动态代理生成的代理类实例
     * @throws IllegalArgumentException 不正确的参数异常
     */
    public static Object newProxyInstance(ClassLoader loader, Class<?>[] interfaces, InvocationHandler h)
            throws IllegalArgumentException {
        ...
    }

    /**
     * 创建动态代理类
     *
     * @param loader     定义代理类的类加载器
     * @param interfaces 代理类要实现的接口列表
     * @return 用指定的类加载器定义的代理类，它可以实现指定的接口
     */
    public static Class<?> getProxyClass(ClassLoader loader, Class<?>... interfaces) {
        ...
    }

    /**
     * 检测某个类是否是动态代理类
     *
     * @param cl 要测试的类
     * @return 如该类为代理类，则为 true，否则为 false
     */
    public static boolean isProxyClass(Class<?> cl) {
        return java.lang.reflect.Proxy.class.isAssignableFrom(cl) && proxyClassCache.containsValue(cl);
    }

    /**
     * 向指定的类加载器中定义一个类对象
     *
     * @param loader 类加载器
     * @param name   类名
     * @param b      类字节码
     * @param off    截取开始位置
     * @param len    截取长度
     * @return JVM创建的类Class对象
     */
    private static native Class defineClass0(ClassLoader loader, String name, byte[] b, int off, int len);

}
```

---

`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">java.lang.reflect.InvocationHandler</font>`<font style="color:rgb(51, 51, 51);">接口用于调用</font>`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">Proxy</font>`<font style="color:rgb(51, 51, 51);">类生成的代理类方法，该类只有一个</font>`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">invoke</font>`<font style="color:rgb(51, 51, 51);">方法。</font>

```java
package java.lang.reflect;

import java.lang.reflect.Method;

/**
 * 每个代理实例都具有一个关联的调用处理程序。对代理实例调用方法时，将对方法调用进行编码并
 * 将其指派到它的调用处理程序的 invoke 方法。
 */
public interface InvocationHandler {

    /**
     * 在代理实例上处理方法调用并返回结果。在与方法关联的代理实例上调用方法时，将在调用处理程序上调用此方法。
     *
     * @param proxy  在其上调用方法的代理实例
     * @param method 对应于在代理实例上调用的接口方法的 Method 实例。Method 对象的声明类将是在其中声明
     *               方法的接口，该接口可以是代理类赖以继承方法的代理接口的超接口。
     * @param args   包含传入代理实例上方法调用的参数值的对象数组，如果接口方法不使用参数，
     *               则为 null。基本类型的参数被包装在适当基本包装器类（如 java.lang.Integer
     *               或 java.lang.Boolean）的实例中。
     * @return 从代理实例的方法调用返回的值。如果接口方法的声明返回类型是基本类型，
     * 则此方法返回的值一定是相应基本包装对象类的实例；否则，它一定是可分配到声明返回类型的类型。
     * 如果此方法返回的值为 null 并且接口方法的返回类型是基本类型，则代理实例上的方法调用将抛出
     * NullPointerException。否则，如果此方法返回的值与上述接口方法的声明返回类型不兼容，
     * 则代理实例上的方法调用将抛出 ClassCastException。
     * @throws Throwable 从代理实例上的方法调用抛出的异常。该异常的类型必须可以分配到在接口方法的
     *                   throws 子句中声明的任一异常类型或未经检查的异常类型 java.lang.RuntimeException 或
     *                   java.lang.Error。如果此方法抛出经过检查的异常，该异常不可分配到在接口方法的 throws 子句中
     *                   声明的任一异常类型，代理实例的方法调用将抛出包含此方法曾抛出的异常的
     */
    public Object invoke(Object proxy, Method method, Object[] args) throws Throwable;

}
```

### 创建动态代理类
通过调用`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">java.lang.reflect.Proxy</font>`<font style="color:rgb(51, 51, 51);">类</font>`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">defineClass0</font>`<font style="color:rgb(51, 51, 51);">方法实现动态创建类对象。</font>

```java
package moon5.fun.sec.proxy;

import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;


import java.lang.reflect.Method;
import java.lang.reflect.Proxy;


public class ProxyTest  {

    public final static String CLASS_NAME = "moon5.fun.sec.ByteCode.TestHelloWorld";

    public static void main(String[] args) throws Exception {

        //通过ASM获取类字节码
        ClassReader cr = new ClassReader(CLASS_NAME);
        ClassWriter cw = new ClassWriter(cr, ClassWriter.COMPUTE_FRAMES);
        cr.accept(cw,0);

        final byte[] CLASS_BYTES = cw.toByteArray();

        ClassLoader classLoader = ClassLoader.getSystemClassLoader();

        Method defineClassMethod = Proxy.class.getDeclaredMethod("defineClass0", ClassLoader.class, String.class, byte[].class, int.class, int.class);

        defineClassMethod.setAccessible(true);

        Class TestClass = (Class) defineClassMethod.invoke(null,classLoader,CLASS_NAME,CLASS_BYTES,0, CLASS_BYTES.length);

        System.out.println(TestClass);

    }

}

```

### 创建动态代理类实例
#### 作用
+ **入口点 (Source)**：Java 的反序列化机制（readObject）会自动恢复对象。如果你把一个恶意的代理实例序列化后发给服务器。
+ **触发点**：服务器反序列化得到这个代理实例（比如把它当做一个 Map）。
+ **执行 (Sink)**：当服务器代码无意中调用了这个 Map 的 get 或 put 方法时……
+ **拦截**：因为它是代理实例，调用会被转发给攻击者精心准备的 InvocationHandler（比如 AnnotationInvocationHandler）。
+ **RCE**：Handler 里藏着的恶意代码就会执行。



#### 实现
<font style="color:rgb(51, 51, 51);">我们可以使用</font>`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">Proxy.newProxyInstance</font>`<font style="color:rgb(51, 51, 51);">来创建动态代理类实例，或者使用</font>`<font style="color:rgb(51, 51, 51);background-color:rgb(247, 247, 247);">Proxy.getProxyClass()</font>`<font style="color:rgb(51, 51, 51);">获取代理类对象再反射的方式来创建</font>

<font style="color:rgb(51, 51, 51);">动态代理只能代理接口，不能代理类，因为Java不支持多重继承，而JDK在生成动态代理类时已经自动继承了Proxy类</font>

`**<font style="background-color:rgb(247, 247, 247);">Proxy.newProxyInstance</font>**`**<font style="color:rgb(51, 51, 51);">示例代码：</font>**

```java
package moon5.fun.sec.proxy;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;

public class CreateProxy {

    interface TestInterface {
        void Hello();
    }

    public static void main(String[] args) {

        ClassLoader classLoader = TestInterface.class.getClassLoader();

        TestInterface proxyInstance = (TestInterface) Proxy.newProxyInstance(
                classLoader,                        //动态代理类的类加载器
                new Class[]{TestInterface.class},   //定义动态代理类实现的接口
                new InvocationHandler() {           //动态代理处理类
                    @Override
                    public Object invoke(Object proxy, Method method, Object[] args) throws Throwable {
                        System.out.println("access");
                        return null;
                    }
                }
        );

        proxyInstance.Hello();

    }

}

```

`**<font style="background-color:rgb(247, 247, 247);">Proxy.getProxyClass</font>**`**<font style="color:rgb(51, 51, 51);">反射示例代码：</font>**

```java
package moon5.fun.sec.proxy;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;

public class TestGetProxyClass {

    public static void main(String[] args) throws Exception {

        //创建目标对象
        TestInterface testInterface = new TestInterfaceImpl();

        //创建动态代理处理类
        JDKInvocationHandler handler = new JDKInvocationHandler();

        // 通过指定类加载器、类实现的接口数组生成一个动态代理类
        //在内存中动态生成字节码（.class），并加载成一个 Class 对象。
        Class<?> proxyClass = Proxy.getProxyClass(
                testInterface.getClass().getClassLoader(),
                testInterface.getClass().getInterfaces()
        );

        //使用反射获取Proxy类构造器并创建动态代理类实例
        TestInterface proxyInstance = (TestInterface) proxyClass
                .getConstructor(new Class[]{InvocationHandler.class})
                .newInstance(handler);

        proxyInstance.hello();

    }

}

interface TestInterface {
    void hello();
}

class TestInterfaceImpl implements TestInterface {

    @Override
    public void hello() {
        System.out.println("hello world");
    }
}

class JDKInvocationHandler implements InvocationHandler {

    @Override
    public Object invoke(Object proxy, Method method, Object[] args) throws Throwable {
        System.out.println("success");
        return null;
    }
}
```

#### 示例：动态代理添加方法调用日志
我们有一个TestInterface接口，TestInterfaceImpl类实现TestInterface接口，我们需要通过JDK动态代理的方式来在方法调用的前后添加日志输出

**<font style="color:#080808;background-color:#ffffff;">TestInterface接口</font>**

```java
package moon5.fun.sec.proxy.methodLog;

import java.io.File;
import java.io.Serializable;

public interface TestInterface extends Serializable {

    String[] list(File file);

}

```

**<font style="color:#080808;background-color:#ffffff;">TestInterfaceImpl实现类</font>**

```java
package moon5.fun.sec.proxy.methodLog;

import java.io.File;

public class TestInterfaceImpl implements TestInterface{
    @Override
    public String[] list(File file) {
        System.out.println("正在执行[" + this.getClass().getName() + "]类的list方法，参数:[" + file + "]");
        return file.list();
    }
}

```

**<font style="color:#080808;background-color:#ffffff;">JDKInvocationHandler动态代理处理类</font>**

```java
package moon5.fun.sec.proxy.methodLog;

import java.io.Serializable;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;

public class JDKInvocationHandler implements InvocationHandler, Serializable {

    private final Object target;

    public JDKInvocationHandler(Object target) {
        this.target = target;
    }

    @Override
    public Object invoke(Object proxy, Method method, Object[] args) throws Throwable {

        //忽略掉tostring方法
        if ("toString".equals(method.getName())) {
            return method.invoke(target, args);
        }

        System.out.println("开始调用：" + method.getName() + "方法");
        Object obj = method.invoke(target, args);
        System.out.println("结束调用");

        return obj;
    }
}

```

**<font style="color:#080808;background-color:#ffffff;">ProxyMethodLog测试类</font>**

```java
package moon5.fun.sec.proxy.methodLog;

import java.io.File;
import java.lang.reflect.Proxy;
import java.util.Arrays;

public class ProxyMethodLog {

    public static void main(String[] args) {

        TestInterface testInterface = new TestInterfaceImpl();

        JDKInvocationHandler handler = new JDKInvocationHandler(testInterface);

        TestInterface proxyInstance = (TestInterface) Proxy.newProxyInstance(
                testInterface.getClass().getClassLoader(),
                testInterface.getClass().getInterfaces(),
                handler
        );

        String[] files = proxyInstance.list(new File("."));
        System.out.println("方法执行结果：" + Arrays.toString(files));

    }

}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1772178311811-72be09f2-23f1-4b5c-8568-188e53124bd5.png)



### 代理类代码分析
编写工具类，用于将代理类保存下来进行分析

```java
package moon5.fun.sec.proxy;

import sun.misc.ProxyGenerator;

import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;

public class ProxyUtils {

    /**
     *
     * @param clazz 代理对象
     * @param proxyName 动态代理类名
     */
    public static void GenerateClassFile(Class clazz, String proxyName) {

        //动态生成一个实现指定接口的类字节码
        byte[] classBytes = ProxyGenerator.generateProxyClass(proxyName, clazz.getInterfaces());

        //获取代理对象的class文件的url路径(不可以是动态代理类，动态代理类不存在物理实际路径)
        String proxyFilePath = clazz.getResource(".").getPath();

        FileOutputStream fos = null;

        try {
            fos = new FileOutputStream(proxyFilePath + proxyName + ".class");
            fos.write(classBytes);
            fos.flush();
        } catch (Exception e) {
            throw new RuntimeException(e);
        }  finally {
            try {
                fos.close();
            } catch (IOException e) {
                throw new RuntimeException(e);
            }
        }

    }

}

```

在测试类最后添加

```java
ProxyUtils.GenerateClassFile(userDao.getClass(),"UserDaoProxy");
```

或者在测试类main方法开始时添加一行代码，设置变量来保存动态代理类，默认以$proxy0格式命名

```java
System.getProperties().setProperty("sun.misc.ProxyGenerator.saveGeneratedFiles", "true");
```



**JDK生成的动态代理类代码**

```java
//
// Source code recreated from a .class file by IntelliJ IDEA
// (powered by FernFlower decompiler)
//

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.lang.reflect.UndeclaredThrowableException;
import moon5.fun.sec.proxy.JDKProxy.Test2.UserDao;

public final class UserDaoProxy extends Proxy implements UserDao {
    private static Method m1;
    private static Method m2;
    private static Method m4;
    private static Method m0;
    private static Method m3;

    public UserDaoProxy(InvocationHandler var1) throws  {
        super(var1);
    }

    public final boolean equals(Object var1) throws  {
        try {
            return (Boolean)super.h.invoke(this, m1, new Object[]{var1});
        } catch (RuntimeException | Error var3) {
            throw var3;
        } catch (Throwable var4) {
            throw new UndeclaredThrowableException(var4);
        }
    }

    public final String toString() throws  {
        try {
            return (String)super.h.invoke(this, m2, (Object[])null);
        } catch (RuntimeException | Error var2) {
            throw var2;
        } catch (Throwable var3) {
            throw new UndeclaredThrowableException(var3);
        }
    }

    public final void select() throws  {
        try {
            super.h.invoke(this, m4, (Object[])null);
        } catch (RuntimeException | Error var2) {
            throw var2;
        } catch (Throwable var3) {
            throw new UndeclaredThrowableException(var3);
        }
    }

    public final int hashCode() throws  {
        try {
            return (Integer)super.h.invoke(this, m0, (Object[])null);
        } catch (RuntimeException | Error var2) {
            throw var2;
        } catch (Throwable var3) {
            throw new UndeclaredThrowableException(var3);
        }
    }

    public final void update() throws  {
        try {
            super.h.invoke(this, m3, (Object[])null);
        } catch (RuntimeException | Error var2) {
            throw var2;
        } catch (Throwable var3) {
            throw new UndeclaredThrowableException(var3);
        }
    }

    static {
        try {
            m1 = Class.forName("java.lang.Object").getMethod("equals", Class.forName("java.lang.Object"));
            m2 = Class.forName("java.lang.Object").getMethod("toString");
            m4 = Class.forName("moon5.fun.sec.proxy.JDKProxy.Test2.UserDao").getMethod("select");
            m0 = Class.forName("java.lang.Object").getMethod("hashCode");
            m3 = Class.forName("moon5.fun.sec.proxy.JDKProxy.Test2.UserDao").getMethod("update");
        } catch (NoSuchMethodException var2) {
            throw new NoSuchMethodError(var2.getMessage());
        } catch (ClassNotFoundException var3) {
            throw new NoClassDefFoundError(var3.getMessage());
        }
    }
}

```

<font style="color:rgb(51, 51, 51);">从 UserServiceProxy 的代码中我们可以发现：</font>

+ <font style="color:rgb(51, 51, 51);">UserServiceProxy 继承了 Proxy 类，并且实现了被代理的所有接口，以及equals、hashCode、toString等方法</font>
+ <font style="color:rgb(51, 51, 51);">由于 UserServiceProxy 继承了 Proxy 类，所以每个代理类都会关联一个 InvocationHandler 方法调用处理器</font>
+ <font style="color:rgb(51, 51, 51);">类和所有方法都被</font><font style="color:rgb(51, 51, 51);"> </font>`<font style="color:rgb(192, 52, 29);background-color:rgba(0, 0, 0, 0.04);">public final</font>`<font style="color:rgb(51, 51, 51);"> </font><font style="color:rgb(51, 51, 51);">修饰，所以代理类只可被使用，不可以再被继承</font>
+ <font style="color:rgb(51, 51, 51);">每个方法都有一个 Method 对象来描述，Method 对象在static静态代码块中创建，以</font><font style="color:rgb(51, 51, 51);"> </font>`<font style="color:rgb(192, 52, 29);background-color:rgba(0, 0, 0, 0.04);">m + 数字</font>`<font style="color:rgb(51, 51, 51);"> </font><font style="color:rgb(51, 51, 51);">的格式命名</font>
+ <font style="color:rgb(51, 51, 51);">调用方法的时候通过</font><font style="color:rgb(51, 51, 51);"> </font>`<font style="color:rgb(192, 52, 29);background-color:rgba(0, 0, 0, 0.04);">super.h.invoke(this, m1, (Object[])null);</font>`<font style="color:rgb(51, 51, 51);"> </font><font style="color:rgb(51, 51, 51);">调用，其中的</font><font style="color:rgb(51, 51, 51);"> </font>`<font style="color:rgb(192, 52, 29);background-color:rgba(0, 0, 0, 0.04);">super.h.invoke</font>`<font style="color:rgb(51, 51, 51);"> </font><font style="color:rgb(51, 51, 51);">实际上是在创建代理的时候传递给</font><font style="color:rgb(51, 51, 51);"> </font>`<font style="color:rgb(192, 52, 29);background-color:rgba(0, 0, 0, 0.04);">Proxy.newProxyInstance</font>`<font style="color:rgb(51, 51, 51);"> </font><font style="color:rgb(51, 51, 51);">的 LogHandler 对象，它继承 InvocationHandler 类，负责实际的调用处理逻辑</font>

<font style="color:rgb(51, 51, 51);">而 LogHandler 的 invoke 方法接收到 method、args 等参数后，进行一些处理，然后通过反射让被代理的对象 target 执行方法</font>

```java
public class LogHandler implements InvocationHandler {
    Object obj;

    public LogHandler(Object obj) {
        this.obj = obj;
    }

    public Object invoke(Object proxy, Method method, Object[] args) throws Throwable {
        this.start();
        Object res = method.invoke(this.obj, args);
        this.end();
        return res;
    }

    private void start() {
        System.out.println("start: " + new Date());
    }

    private void end() {
        System.out.println("end: " + new Date());
    }
}
```

## CGLIB动态代理
“CGLIB（Code Generation Library），是一个强大的，高性能，高质量的Code生成类库，它可以在运行期扩展Java类与实现Java接口。”

cglib 创建某个类A的动态代理类的模式是：

> 1. 查找A上的所有非final 的public类型的方法定义；
> 2. 将这些方法的定义转换成字节码；
> 3. 将组成的字节码转换成相应的代理的class对象；
> 4. 实现 MethodInterceptor接口，用来处理 对代理类上所有方法的请求（这个接口和JDK动态代理InvocationHandler的功能和角色是一样的）
>

### 依赖
```java
<dependency>
    <groupId>cglib</groupId>
    <artifactId>cglib</artifactId>
    <version>3.3.0</version>
</dependency>
```



### 示例
**被代理类**

```java
package moon5.fun.sec.proxy.CGLIBProxy.Test1;

public class CglibServer {

    public void code() {
        System.out.println("Running.......");
    }

}

```

**方法拦截器**

```java
package moon5.fun.sec.proxy.CGLIBProxy.Test1;

import net.sf.cglib.proxy.MethodInterceptor;
import net.sf.cglib.proxy.MethodProxy;

import java.lang.reflect.Method;


/**
 * 方法拦截器
 */
public class Hacker implements MethodInterceptor {

    @Override
    public Object intercept(Object o, Method method, Object[] objects, MethodProxy methodProxy) throws Throwable {
        System.out.println("发现一个漏洞");
        //通过继承来实现，调用父类（被代理类）的方法
        methodProxy.invokeSuper(o,objects);
        return null;
    }
}

```

**测试类**

```java
package moon5.fun.sec.proxy.CGLIBProxy.Test1;

import net.sf.cglib.proxy.Enhancer;

public class CglibClient {

    public static void main(String[] args) {

        CglibServer cglibServer = new CglibServer();

        //创建方法拦截器
        Hacker hacker = new Hacker();
        //cglib加强器，用来创建动态代理
        Enhancer enhancer = new Enhancer();
        //设置要创建动态代理的类
        enhancer.setSuperclass(cglibServer.getClass());
        //设置回调，将对代理类的所有的方法调用都转移到hacker方法拦截器中
        enhancer.setCallback(hacker);
        CglibServer proxy = (CglibServer) enhancer.create();
        proxy.code();

    }

}

```
