---
title: "总结"
slug: wc6lggzgxg04vu6v
doc_id: 263942318
category: "总览"
path: "总览"
created: 2026-04-01 09:04
updated: 2026-08-17 12:29
words: 30213
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/wc6lggzgxg04vu6v
---
复现(复现公开漏洞)，整理（整理环境和poc），总结（总结利用思路，攻击手法，防护方式），挖掘（老洞新绕过，框架/组件新链子）



# Java安全
## 基础
JVM：类加载原理、JVM内存结构、字节码基础、ASM

cc系列：cc1，cc2，cc3，cc5，cc6，cc7，cb1

shiro系列：shiro550，shiro721

RMI、JNDI注入

FastJason系列：c3p0、xalan、BCEL、1.2.xx各版本绕过

反射：Unsafe、IMPL_LOOKUP

内存马：agent内存马、Filter内存马

其他反序列化：Kryo、hessian

其他知识点：JEP290、class探测



### 反射
#### Unsafe
JDK17 以后默认强封装，普通反射访问 JDK 内部非公开成员会失败。绕过思路是利用 Unsafe 直接操作对象内存，修改类的 module 字段，让访问检查误认为调 用方和目标类处在可访问模块范围内。                                                                                             

  知识点总结：                                                                                                                                  

+ JDK9 引入模块化，JDK17 后强封装默认生效。                                                                                           
+ setAccessible(true) 会触发模块访问检查。                                                                                                 
+ Unsafe 可通过字段偏移直接读写对象属性，绕过 Java 反射层检查。  
+ 关键点是模块检查发生在 Java 层，而 Unsafe 操作偏底层。      
+ 防护上应减少对内部 API 的依赖，限制 Unsafe 使用和异常反射行为。



#### JDK21强封装突破
JDK21 下普通反射无法访问 java.base 内部成员，但如果通过 Unsafe 读取到 MethodHandles.Lookup.IMPL_LOOKUP，就能获得高权限 Lookup，从而调用内部方 法或打开模块包。                                                                                                                                                

  知识点总结：                                                                                                                                            

  - IMPL_LOOKUP 是 JDK 内部高权限 Lookup，具备 trusted 访问能力。                 

  - 普通 Lookup 受模块、包、访问修饰符限制。                                                       

  - Unsafe.staticFieldOffset + getObject 可绕过反射访问检查读取静态字段。              

  - 拿到高权限 Lookup 后，可调用内部方法、动态 opens 包，或做受限类定义。         

  - 防护重点是禁用或限制 jdk.unsupported，监控 Unsafe 和 implAddOpens 等敏感行为。



#### 其他面试题
```plain
  1. JDK9 模块化之后，对传统反射攻击产生了什么影响？
  2. setAccessible(true) 为什么不再总是有效？
  3. 在 CTF 或研究环境里，常见的绕过思路有哪些？
```

```plain
  JDK9 引入模块系统后，Java 不只检查 public/private 这种传统访问控制，还会检查模块之间的 reads、exports、opens 关系。很多 JDK 内部包不再默认开放给未命名模块，所以
  以前通过反射访问 sun.*、jdk.internal.* 或 java.base 内部私有成员的方式会受到限制。

  setAccessible(true) 只能绕过 Java 语言层面的 private/protected/package 访问限制，但不能无条件绕过模块强封装。如果目标包没有 exports 或 opens 给调用方模块，就可
  能抛出 InaccessibleObjectException。

  CTF/研究环境常见思路：

  常见思路包括：
  使用启动参数 --add-opens 或 --add-exports；
  利用 Unsafe 修改 AccessibleObject、Class.module 或相关访问控制字段；
  通过 MethodHandles.Lookup，尤其是高权限 Lookup，获取更强的私有访问能力；
  利用 defineClass、Lookup#defineClass 或类加载器技巧把攻击类放到更有利的包/模块环境；
  在 Agent 场景下通过 Instrumentation#redefineModule 动态打开模块。
```

### JEP290
JEP290 是 Java 为缓解反序列化攻击引入的全局/局部对象过滤机制，在 ObjectInputStream 反序列化前按类名、数组长度、对象深度、引用数量、字节数等规则进行校验，尤其用于限制 RMI/JRMP 等远程反序列化入口。

利用与绕过的关键在于过滤器只限制“被反序列化的类和结构”，不能消除业务层危险逻辑；特征是存在jdk.serialFilter、ObjectInputFilter、RMI 内置过滤规则，攻击面从通用 Gadget 转向白名单类、已允许类型和过滤规则缺陷。

JEP290 绕过核心不是“关闭过滤”，而是让恶意链路落在过滤规则允许范围内：常见方式包括使用白名单/未拦截类构造Gadget、寻找过滤器检查前后的类型差异、利用数组/代理类/接口类型绕过类名匹配，以及走应用自定义反序列化入口 

 避开 RMI 默认过滤 在 RMI/JRMP 场景里，常见绕过思路是用 UnicastRef/RemoteObjectInvocationHandler 等 JDK/RMI 允许类型触发二次网络交互，或把执行点转移到目标本地依赖链、JNDI/LDAP 返回对象、已注册远程对象调用中；特征是 payload 不再明显依赖传统 CC 链，而更强调“过滤规则允许类 + 二次触发 + 本地 Gadget”。



### SecurityManager
Java 原生沙箱安全机制一般叫 Security Manager

限制 Java 程序能做什么，比如读写文件、访问网络、执行系统命令、加载类等

### 类加载
Java 类加载的原理是 JVM 将 .class 字节码按“加载、验证、准备、解析、初始化、使用、卸载”的生命周期转为可执行的 Class 对象：加载阶段由 ClassLoader 获取字节流并生成类元数据，连接阶段完成安全校验、静态变量默认值分配和符号引用解析，初始化阶段执行静态赋值和 <clinit>；同时类加载器通常遵循双亲委派机制，优先交给父加载器加载核心类，避免核心类被伪造替换，并通过“类名 + 类加载器”实现命名空间隔离。               

在 Java 安全里，类加载常被用于动态加载恶意字节码，例如通过自定义 ClassLoader#defineClass、               URLClassLoader、TemplatesImpl、BCEL、Java Agent 等方式把字节码送入 JVM，再触发初始化或方法调用执行逻辑； 其特征是按需加载、首次主动使用才初始化、类身份受加载器影响，排查时重点关注异常自定义类加载器、动态字节码 来源、反射调用链和运行期新增的可疑类。



### 字节码
Java 源码经 javac 编译后生成 .class 文件，.class 中存放 JVM 可识别的字节码。JVM 不直接理解 Java 语法，只 加载、校验、解释或 JIT 编译字节码。

#### ASM
ASM 是直接操作 Java 字节码指令的底层框架，通过 ClassReader 读取类、ClassVisitor/MethodVisitor 遍历修改类和方法、ClassWriter 重新生成字节码，性能高、控制精细，但要求熟悉 JVM 指令、操作数栈、局部变量表和方法描述符，常用于 Java Agent、AOP、监控探针、安全插桩等底层增强场景。

#### Javassist
Javassist 是偏高层的字节码增强工具，通过 ClassPool 获取 CtClass，再操作 CtMethod、CtField、CtConstructor 来新增、修改类成员，支持用接近 Java 源码的方式插入代码，如 insertBefore、insertAfter、setBody，上手简单，适合快速实现动态代理、方法插桩、运行时增强，但性能和细粒度控制不如 ASM。



#### 其他面试题
```plain
  1. ASM 和 Javassist 的主要区别是什么？
  2. 如果要在方法入口插入一段检测逻辑，你会怎么做？
  3. 为什么字节码插桩时要特别注意栈帧、局部变量表和异常处理结构？
```

```plain
  ASM 更底层，直接面向字节码指令、操作数栈和访问者模式，控制精细、性能高，但开发成本高。Javassist 更高层，面向 CtClass、CtMethod 这些抽象，可以用接近 Java 源码的
  方式插入逻辑，上手快，但对复杂字节码结构的控制不如 ASM。

  方法入口插入检测逻辑：

  如果用 ASM，我会用 ClassReader 读取类，在 ClassVisitor 中匹配目标方法，再用 AdviceAdapter 或 MethodVisitor 在 visitCode/onMethodEnter 阶段插入检测逻辑，比如读取
  方法参数、调用检测类的静态方法，然后用 ClassWriter 生成新字节码。

  如果用 Javassist，可以通过 ClassPool 获取 CtClass，找到 CtMethod，然后使用 insertBefore 在方法入口插入检测代码，最后 toBytecode 或 redefine/retransform 加载。

  为什么要注意栈帧等结构：

  因为 JVM 校验字节码时会检查操作数栈深度、局部变量表索引、类型状态、异常处理表和 StackMapTable。插桩如果破坏了栈平衡、变量槽位、try-catch 范围或栈帧类型，类加载
  时可能直接 VerifyError，或者运行时出现异常。尤其是 Java 7 之后 StackMapTable 校验更严格，所以复杂插桩通常要正确计算 maxStack/maxLocals 和 frame。
```

## 反序列化
### urldns
```plain
  URLDNS 链适合探测反序列化入口，因为链路短、只依赖 JDK 自带类，而且不需要命令执行或回显，只要能观察到 DNS 请求，就能证明反序列化逻辑被触发。

  反序列化时，HashMap.readObject() 会恢复其中的键，并重新计算键的 hash。键是 URL 对象，因此会调用 URL.hashCode()，进一步进入 URLStreamHandler.hashCode()，最终触发
  DNS 解析。

  还可以补充：构造 payload 时通常要注意 URL 对象缓存的 hashCode 状态，否则 DNS 查询可能在序列化阶段就发生，而不是反序列化阶段。
```

### cc系列
利用特征都是存在特定的commons-collections 版本

**CC1**

链子<font style="color:rgb(18, 18, 18);">核心是借助 AnnotationInvocationHandler 在反序列化过程 中的 Map 访问逻辑，触发 Commons Collections 中 LazyMap/TransformedMap 与 ChainedTransformer/ InvokerTransformer 的调用链，最终通过反射执行危险方法。</font>

```plain
  经典 CC1 的核心是利用 AnnotationInvocationHandler 在反序列化 readObject 过程中对 memberValues 这个 Map 的访问。

  ysoserial 里的 CC1 通常会构造一个代理 Map，外层 AnnotationInvocationHandler 在 readObject 时调用 memberValues.entrySet()，这个调用会进入代理对象的
  InvocationHandler。内层 handler 再根据方法名去访问 LazyMap.get("entrySet")。

  LazyMap 的特性是：当访问一个不存在的 key 时，会调用 factory.transform() 生成值。这里的 factory 被替换成 ChainedTransformer，于是触发 ConstantTransformer、
  InvokerTransformer 等一系列 Transformer，最后通过反射调用 Runtime.exec 或其他危险 sink。
```

修复

```plain
  经典 CC1 在新 JDK 上不稳定，主要是因为 AnnotationInvocationHandler 的反序列化逻辑和类型校验发生过变化。早期版本中 readObject 会遍历 memberValues，并在处理注解成
  员时触发 Map 相关操作；后续 JDK 对 memberValues 的类型、注解成员匹配和异常处理更严格，导致原来的触发路径不一定还能走到 LazyMap 或 TransformedMap 的危险逻辑。

  如果 CC1 打不通，我不会只盲换 payload，而是先确认几个点：
  第一，目标 JDK 版本；
  第二，CommonsCollections 是 3.x 还是 4.x；
  第三，是否存在反序列化过滤，比如 JEP290；
  第四，目标 classpath 里有哪些可用依赖；
  第五，报错是在类缺失、反序列化拦截、类型校验，还是链子没触发。

  然后根据环境选择替代链，比如 CC3/CC4/CC5/CC6/CC7，或者转向 CB 链、BeanShell、Groovy、ROME、C3P0、TemplatesImpl 相关链。如果只是为了探测反序列化入口，可以先用
  URLDNS 这种不依赖命令执行回显的链确认入口。
```



**<font style="color:rgb(18, 18, 18);">CC2</font>**

<font style="color:rgb(18, 18, 18);">链子核心利用 PriorityQueue.readObject()触发 heapify -> siftDownUsingComparator -> TransformingComparator.compare()，进而调用 ChainedTransformer/InvokerTransformer 完成反射方法调用。利用时通常构造带两个元素的 PriorityQueue，先用无害 Transformer 避免 构造阶段触发，再反射替换为恶意 Transformer；</font>

**CC3**

CC3的本质是在 CC1 的 LazyMap + AnnotationInvocationHandler 触发链基础上，把执行点替换为  TemplatesImpl 字节码加载链，通过 InstantiateTransformer 实例化 TrAXFilter，间接调用            TemplatesImpl.newTransformer() 触发 defineClass 加载恶意类。

**CC4**

CC4<font style="color:rgb(18, 18, 18);">基于 commons-collections4，通过 PriorityQueue.readObject() 触发 TransformingComparator.compare()，再经 InstantiateTransformer 实例化 TrAXFilter，最终调用 TemplatesImpl.newTransformer() 加载恶意字节码。</font>

**CC5**

<font style="color:rgb(18, 18, 18);">CC5 是通过 BadAttributeValueExpException.readObject() 触发 val.toString()，再由TiedMapEntry.toString() -> getValue() -> LazyMap.get() 进入 ChainedTransformer 执行链，本质是换了一个触发 LazyMap 的反序列化入 口。利用时将 TiedMapEntry 写入 BadAttributeValueExpException 的 val 字段并序列化；</font>

**CC6**

CC6 是不依赖 AnnotationInvocationHandler 的 CommonsCollections 链，利用 HashMap.readObject() 还原键时触发key.hashCode()，进而经 TiedMapEntry.hashCode() -> getValue() -> LazyMap.get() 调用 ChainedTransformer 执行恶意链。

利用时将 TiedMapEntry 作为 HashMap 的 key，构造阶段先用无害 Transformer 并清理 LazyMap 中已有 key，最后反射替换为恶意 ChainedTransformer；

**CC7**

 CC7 利用 Hashtable.readObject() 重建哈希表时的碰撞比较逻辑，触发 LazyMap.equals/get()，进而执行        ChainedTransformer -> InvokerTransformer 完成命令执行。其特征是使用两个 LazyMap 作为 Hashtable 的  key，并通过 yy、zZ 这类哈希碰撞键触发 equals，不依赖 AnnotationInvocationHandler 或 TiedMapEntry。



### CB链
<font style="color:rgb(18, 18, 18);">CB1 是 CommonsBeanutils 利用链，</font><font style="color:rgb(18, 18, 18);">  </font>

<font style="color:rgb(18, 18, 18);">CB1 利用 PriorityQueue.readObject() 反序列化重建堆时触发比较逻辑，</font>

<font style="color:rgb(18, 18, 18);">  进入 BeanComparator.compare()，</font>

<font style="color:rgb(18, 18, 18);">  再通过 PropertyUtilsBean.getProperty() 读取 TemplatesImpl 的 outputProperties，</font>

<font style="color:rgb(18, 18, 18);">  最终触发 TemplatesImpl.newTransformer()，</font>

<font style="color:rgb(18, 18, 18);">  加载恶意字节码执行。</font>

<font style="color:rgb(18, 18, 18);">其特征是依赖 commons-beanutils、commons- collections、JDK8 Xalan，关键类包括 PriorityQueue、BeanComparator、TemplatesImpl，常通过修改 comparator 的 property 为 outputProperties 完成触发。</font>



### FastJson系列
#### autoType作用
```plain
  autoType 的作用是允许 JSON 反序列化时根据 @type 指定目标 Java 类。攻击者如果能控制 @type，并且目标类在 classpath 中存在，同时 Fastjson 版本和黑白名单策略允许这
  个类被加载，就可能触发对应类的 getter、setter、构造方法、反序列化回调或 JNDI 等危险行为。
```

#### 判断Fastjson是否可以利用
```plain
  服务端是否启用了 autoType；
  是否开启 safeMode；
  目标类是否在 classpath；
  JDK 版本是否影响利用链；
  Fastjson 是否有黑名单、白名单或补丁；
  目标是否允许出网；
  解析入口是否真的会处理攻击者传入的 JSON；
  以及最终是否存在可触发的 sink。
```



**BCEL链**

利用链通过 BasicDataSource 的 driverClassName 与 driverClassLoader 可控特性，在parseObject() 反序列化后触发 getter 调用 getConnection()，最终进入 createConnectionFactory() 加载 $$BCEL$$ 编码的恶意类。其特征是依赖 fastjson autoType、org.apache.tomcat.dbcp.dbcp2.BasicDataSource 和 BCEL 类加载器，无需远程类文件，只需在 JSON 中携带特殊编码字节码即可动态 defineClass 执行。



**Xalan链**

<font style="color:rgb(18, 18, 18);">Xalan Fastjson 利用链主要利用 Fastjson 1.2.2-1.2.4 在开启 SupportNonPublicField 时可写入私有字段的特性， 构造 TemplatesImpl 的 _bytecodes、_name、_tfactory 等字段，并借由 _outputProperties 触发 getOutputProperties()，最终调用 newTransformer() 动态加载恶意字节码实现 RCE。其特征是 @type 指向 com.sun.org.apache.xalan.internal.xsltc.trax.TemplatesImpl，payload 中包含 Base64 编码字节码，依赖 Xalan TemplatesImpl 类加载链。</font>

<font style="color:rgb(18, 18, 18);"></font>

**<font style="color:rgb(18, 18, 18);">FastJson原生链</font>**

**<font style="color:rgb(18, 18, 18);">JdbcRowSetImpl 链：</font>**<font style="color:rgb(18, 18, 18);">Fastjson autoType 可控时指定 com.sun.rowset.JdbcRowSetImpl，写入 dataSourceName 并触发 setAutoCommit/getConnection，最终走 JNDI lookup 加载远程对象；特征是 payload 中常见 @type、 JdbcRowSetImpl、dataSourceName、autoCommit、ldap/rmi。</font>

<font style="color:rgb(18, 18, 18);"> </font>**<font style="color:rgb(18, 18, 18);">TemplatesImpl / Xalan 链：</font>**<font style="color:rgb(18, 18, 18);">Fastjson 在特定版本及开启 SupportNonPublicField 时可写入 TemplatesImpl 私有字 段，通过 _bytecodes 注入恶意字节码，并借 _outputProperties/getOutputProperties() 触发 newTransformer() 动 态加载类执行；特征是 @type 指向 TemplatesImpl，包含 _bytecodes、_name、_tfactory、_outputProperties 等字 段，不依赖 JNDI 外连。</font>

<font style="color:rgb(18, 18, 18);"></font>

**<font style="color:rgb(18, 18, 18);">c3p0链--用于回显</font>**

<font style="color:rgb(18, 18, 18);">Fastjson c3p0 利用链是借助 autoType 实例化 c3p0 相关类，通过 JndiRefForwardingDataSource 的 jndiName 或 WrapperConnectionPoolDataSource 的 userOverridesAsString 等可控属性触发 JNDI/反序列化加载，从而配合远程类 或 ysoserial payload 实现执行。其特征是依赖目标存在 c3p0 组件，payload 常见 com.mchange.v2.c3p0.*、 jndiName、userOverridesAsString、HexAsciiSerializedMap、ldap/rmi/http 等字段，多用于 Fastjson 回显或扩展 利用场景。</font>

<font style="color:rgb(18, 18, 18);"></font>

**<font style="color:rgb(18, 18, 18);">高版本Bypass</font>**

<font style="color:rgb(18, 18, 18);">高版本 Bypass 的核心是绕过 checkAutoType() 引入的黑名单/白名单校验，通过类名变形、缓存污染、    expectClass 或特定继承关系等方式让危险类重新进入可加载路径，最终仍落到 JdbcRowSetImpl、TemplatesImpl、Throwable 等 gadget 执行。</font>

| <=1.2.24 | autoType 校验弱，可直接指定危险类，如 JdbcRowSetImpl 触发 JNDI，或 TemplatesImpl 写入字节码执行。 |
| --- | --- |
| 1.2.25-1.2.41 | 引入 checkAutoType 和黑名单后，通过 JVM 类描述符变形绕过，如 L...; 包裹真实类名，最 终 loadClass 仍加载危险类。 |
| 1.2.42 | 单层 L; 被修后，利用双写描述符 LL...;;，检查阶段与加载阶段处理不一致导致绕过。 |
| 1.2.43 | LL 被封后，转向数组类型描述符绕过，如 [、[L...;，利用 Fastjson 对数组类型解析的特殊分支。 |
| 1.2.45 左右 | 继续依赖黑名单遗漏的第三方 gadget，如 ibatis/mybatis/tomcat-dbcp/c3p0 等，前提是目标 存在相关依赖。 |
| <=1.2.47 | <font style="color:rgb(18, 18, 18);">利用 java.lang.Class / TypeUtils.mappings 缓存污染，把危险类先写入缓存，再二次反序列 化绕过 autoTypeSupport=false 限制。</font> |
| <=1.2.62 | 依赖未进黑名单的第三方 JNDI gadget，如 xbean-reflect、commons-configuration 等，通过 setter 触发 JNDI。 |
| <=1.2.66/1.2.67 |  继续利用特定依赖中的 JNDI/连接类，如 Shiro、Ignite、Anteros 等，本质是黑名单覆盖不全。 |
| <=1.2.68 | 利用 AutoCloseable 相关 expectClass 绕过，让实现类通过类型期望校验，再触发具体gadget。 |
| <=1.2.80 | 典型是 Throwable/Exception 反序列化绕过，借异常类反序列化逻辑绕过 AutoType 检查，再落到可利用的异常子类或依赖 gadget。 |




#### 新洞
 fastjson2 的 AutoType 校验问题。即使默认不开启 SupportAutoType，@type 处理过程中仍存在白名单哈希校验路径。如果只校验哈希、不复核原 始类名，就可能被构造碰撞绕过，导致异常类加载风险。                                                                                            

  知识点总结：                                                                                                                                  

+ 根因是白名单校验只比对 FNV-1a 哈希，缺少明文二次确认。                   
+ 类型名中协议字符未严格过滤，可能影响 ClassLoader 行为。             
+ 风险不依赖传统 gadget，而是利用 fastjson2 自身类型解析逻辑。    
+ 原文称截至 2026-07-27 无正式补丁；但我核对到官方已在 2026-07-29 发布 2.0.63 安全修复版本，面试时应说“历史上 ≤2.0.62 受影响，建议升级 2.0.63+并开启 SafeMode”。                                 
+ 防护：升级 fastjson2、开启 SafeMode、禁止不可信 JSON 中出现 @type、网关做解码后检测。
+ 

**Fastjson 1.2.83 Gadget-Free RCE**  
  
这篇讲的是 Fastjson 1.x 在 AutoType 默认关闭时仍可能出问题。关键不是传统 gadget 链，而是 checkAutoType 中把用户可控 @type 转成 class 资源路径，再交给 ClassLoader 查找，特定 fat-jar ClassLoader 环境下可能变成远程 class 获取通道。

  知识点总结：                                                                                                                                  

+ 常见误区是认为 AutoType 关闭、固定 parseObject 目标类型、没有本地 gadget 就安全。                    
+ 根因是类型名被转换成 .class 资源路径，某些 ClassLoader 会解析绝对 URL。           
+ 带 @JSONType 的远程 class 可能被当作可信类型提前返回，绕过后续类型兼容和危险基类检查。          
+ 现代 JDK 下还涉及 jar 缓存、文件描述符重开等环境条件，利用不是所有 ClassLoader 都成立。        
+ 防护：迁移出 Fastjson 1.x，开启 SafeMode，拦截 @type，限制 JVM 出网，审计 ClassLoader 对 URL 资源的解析行为。



#### 其他面试题
```plain
  请你从 Fastjson 的反序列化机制角度说明：
  它在解析 JSON 到 Java 对象时，通常会触发哪些方法或行为，从而形成攻击面？
```

```plain
  Fastjson 的攻击面不一定依赖 Java 原生 readObject，因为它是把 JSON 数据绑定成 Java 对象。解析过程中会根据 @type 实例化指定类，然后根据字段名调用构造方法、setter
  方法、字段赋值逻辑，有些场景还会触发 getter、toString、equals、hashCode，或者某些类自身在属性设置时产生副作用。

  所以 Fastjson 利用更像是“类型可控 + 属性可控 + 方法副作用”。比如某些类的 setter 会触发 JNDI lookup、加载字节码、连接远程地址、初始化数据库连接等危险行为。

  你可以记住一句话：Fastjson 的核心不是 readObject 魔术方法，而是 JSON 到对象绑定过程中的类型加载、对象实例化和属性访问副作用。
```



### Shiro系列
**Shiro550**

<font style="color:rgb(18, 18, 18);">Shiro 550 本质是 rememberMe 反序列化漏洞：Shiro 早期版本使用固定 AES Key 加密 Cookie，服务端读取 rememberMe 后会解密并直接反序列化，导致攻击者可伪造恶意序列化数据触发 Gadget 链执行。 </font>

<font style="color:rgb(18, 18, 18);">利用特征是构造携带 CommonsCollections 等利用链的 rememberMe Cookie，目标常见为 Shiro <= 1.2.4，关键标识包 括 rememberMe、固定密钥、反序列化触发以及响应中可能出现 deleteMe。</font>

**Shiro721**

Shiro 721 是在修复固定 Key 后，仍可利用 rememberMe 的 AES-CBC 加密流程做 Padding Oracle（填充预言机攻击），通过服务端对Cookie 解密/反序列化异常响应差异逐步构造合法密文，最终让恶意序列化数据进入反序列化流程。             

利用特征是无需已知固定密钥，但依赖 rememberMe Cookie、CBC 填充校验差异和可回显的 deleteMe/异常行为 作为  Oracle；影响核心在 Shiro 仍反序列化 rememberMe 数据，只是利用方式从“已知 Key 直接加密”变成“Padding Oracle构造密文”。

```plain
  1. Shiro 721 和 Shiro 550 的核心区别是什么？
  2. Shiro 721 为什么和 Padding Oracle 有关？
  3. 利用 Shiro 721 时，攻击成本为什么通常高于 550？
```

```plain
  Shiro 721 的核心不是已知 key，而是利用 AES-CBC 模式下的 Padding Oracle。攻击者通过服务端对不同密文的响应差异，逐步构造出服务端可接受的 rememberMe 密文，最终让恶
  意序列化对象进入反序列化流程。

  为什么 721 成本更高：

  因为 Padding Oracle 需要大量请求反复探测密文块，依赖稳定的响应差异和网络环境；同时服务端是否暴露 deleteMe、异常行为是否可区分、是否有限流或统一错误响应，都会影
  响利用成功率。
```

### RMI
****RMI 基础：****RMI 是 Java 远程方法调用机制，本质是客户端通过 Registry 获取远程对象 Stub，再经 JRMP 协议与服务端通信并完成参数/返回值序列化传输。

安全特征在于其天然依赖网络暴露、对象序列化和远程类/对象引用，因此 常作为 JNDI、反序列化、远程加载等漏洞链路的基础组件。                                                    

**  **RMI 攻击方式**：**RMI 攻击主要围绕 Client -> Registry、Client -> Server、Server/Registry -> Client 三类交互面展开，通过 bind/rebind/lookup、恶意远程对象、反序列化参数或返回值触发 Gadget 链。

典型特征是开放 1099/JRMP 服务、存在 Registry 交互、传输序列化对象，并可能结合远程类加载或本地依赖链实现 RCE。



### JNDI注入
  JNDI 是 Java 的命名和目录服务接口，统一封装了 LDAP、RMI、DNS、CORBA 等服务的查询方式。它本身不是漏洞，问题出在应用把用户可控地址或名称传给 lookup，导致攻击者控制查询目标和返回内容。

<font style="color:rgb(18, 18, 18);">JNDI 注入本质是应用将用户可控内容传入 InitialContext.lookup() 等 JNDI 查询点，攻击者通过构造 rmi://、ldap:// 等恶意地址，让目标访问外部命名服务并获取恶意 Reference、远程对象或序列化数据。 利用方式常见为搭建恶意 RMI/LDAP 服务，引导目标 lookup 触发远程类加载、工厂类实例化或本地 Gadget 链；</font>

**<font style="color:rgb(18, 18, 18);">特征 </font>**<font style="color:rgb(18, 18, 18);">是存在可控 lookup 参数、出网访问 RMI/LDAP、Reference/ClassFactory/codebase 或反序列化触发点，是 Fastjson、Log4j2、Spring 等漏洞链的重要基础。</font>



### Hession
Hessian 是二进制 RPC 序列化协议，反序列化时会按类型重建对象并触发集合类的 hashCode/equals/compareTo/readResolve 等方法，因此可通HashMap/HashSet/PriorityQueue/TreeMap 等容器包装 Gadget，在服务端 Hessian解码阶段触发执行链。                                                                          利用方式是把恶意对象作为 Hessian RPC 参数或接口请求体发送到使用 com.caucho:hessian 的服务端；特征是流量为Hessian 二进制格式、入口通常是 HessianServlet/RPC 接口，常见触发点集中在集合反序列化重建、比较器排序、哈希计算和 getter/方法调用型 Gadget。



### JDBC
<font style="color:rgb(18, 18, 18);">MySQL JDBC 反序列化的核心是：当攻击者能控制 JDBC 连接参数，并让客户端连接到恶意 MySQL 服务端时，MySQL Connector/J 在连接或查询过程中会执行一些内置 SQL，比如 SHOW SESSION STATUS 或 SHOW COLLATION。如果开启了 autoDeserialize=true，并且服务端返回的字段类型是 BLOB 且内容是 Java 序列化数据，驱动在 ResultSetImpl#getObject() 处理结果集时会走到 ObjectInputStream.readObject()，最终触发反序列化 RCE。</font>

<font style="color:rgb(18, 18, 18);"></font>

**<font style="color:rgb(18, 18, 18);">恶意 MySQL Server 控制查询返回值            </font>**<font style="color:rgb(18, 18, 18);">                                                             </font>

<font style="color:rgb(18, 18, 18);">  → JDBC URL 开启 autoDeserialize                                                                          </font>

<font style="color:rgb(18, 18, 18);">  → 通过 queryInterceptors / statementInterceptors 触发 ServerStatusDiffInterceptor                        </font>

<font style="color:rgb(18, 18, 18);">  → 执行 SHOW SESSION STATUS                                                                               </font>

<font style="color:rgb(18, 18, 18);">  → ResultSetUtil.resultSetToMap() 调用 ResultSetImpl#getObject()                                          </font>

<font style="color:rgb(18, 18, 18);">  → BLOB 字段被反序列化                                                                                    </font>

<font style="color:rgb(18, 18, 18);">  → 如果 classpath 里存在可利用 gadget，比如 CC 链，就能命令执行。</font>

<font style="color:rgb(18, 18, 18);">                                                                                                           </font>

**<font style="color:rgb(18, 18, 18);">  不同版本触发参数不一样：</font>**

<font style="color:rgb(18, 18, 18);">8.x 常见是                                                                     queryInterceptors=com.mysql.cj.jdbc.interceptors.ServerStatusDiffInterceptor；6.x 和部分 5.x 用          </font>

<font style="color:rgb(18, 18, 18);">  statementInterceptors；老版本包名可能是 com.mysql.jdbc.interceptors.ServerStatusDiffInterceptor；部分    </font>

<font style="color:rgb(18, 18, 18);">  5.1.x 版本还可以通过 detectCustomCollations=true 或仅 autoDeserialize=true 触发</font>

<font style="color:rgb(18, 18, 18);"></font>

**<font style="color:rgb(18, 18, 18);">  防护上主要是四点：</font>**<font style="color:rgb(18, 18, 18);">不要让用户控制 JDBC URL；禁用 autoDeserialize；限制应用只能连接可信数据库地址；升级    </font>

<font style="color:rgb(18, 18, 18);">  MySQL Connector/J，并减少危险 gadget 依赖、配置反序列化过滤。面试里重点讲清楚“触发点在 JDBC 驱动处理恶意 </font>

<font style="color:rgb(18, 18, 18);">  服务端返回结果时调用了 readObject()”，不要只背 payload。</font>

<font style="color:rgb(18, 18, 18);"></font>

### <font style="color:rgb(18, 18, 18);">Kryo</font>
Kryo 是高性能二进制序列化框架，风险点在于反序列化时会根据数据恢复对象。如果业务把不可信二进制数据交给 Kryo 处理，并且类路径中存在可触发链，就可能引发反序列化风险。                                                                                                                                                                                                        

  知识点总结：                                                                                                                                                  

  - Kryo 使用自定义二进制格式，常用于 Redis、消息传输等场景。                

  - 风险入口通常是框架封装的 decode/readObject 过程。                 

  - 文章中的链路利用了 Spring Integration 的 Kryo 编解码过程。           

  - Map 反序列化过程中可能触发 equals/hashCode/toString 等隐式方法。   

  - 防护上应禁止反序列化不可信数据，限制可反序列化类型，升级依赖并做白名单控制。





### tostring利用链
这类链的核心是把原生反序列化入口中的 equals/hashCode/readObject 调用，转换成任意对象的 toString 调用，再借助 FastJson、Jackson、ROME 等组件在 toString 中触发 getter，最终接到危险 sink。                                                                                                                                                  

  知识点总结：                                                                                                                                     

  - 本质打的是 Java 原生反序列化入口，不是 FastJson/Jackson 自身反序列化入口。           

  - 常见中转点包括 BadAttributeValueExpException、HotSwappableTargetSource、EqualsBean。     

  - 中间组件如 JSONObject、POJONode、ToStringBean 会在字符串化时访问对象 getter。               

  - sink 可包括 TemplatesImpl、JdbcRowSetImpl、LdapAttribute 等。                           

  - 不同组件 getter 调用顺序、安全检查和版本修复不同，链条可用性要具体调试确认。



## 框架
### struts系列
**struts2-002**

Struts2 S2-001 是早期 OGNL 表达式解析漏洞，altSyntax 开启时标签属性可以被二次解析，攻击者可将恶意 OGNL 注入到表单字段或参数中并在服务端渲染阶段执行。                                                   

利用方式是构造包含方法调用、静态方法访问或命令执行逻辑的 OGNL 表达式提交给存在漏洞的 Action/JSP 标签；特征是影响 WebWork/Struts2 早期版本，核心标识为 OGNL、%{}、altSyntax、标签属性二次求值。

```plain
  1. Struts2 历史漏洞为什么经常和 OGNL 表达式执行有关？
  2. OGNL 表达式执行和 Java 反射之间是什么关系？
  3. 如果你代码审计一个 Struts2 项目，会重点看哪些入口？
```

```plain
  Struts2 历史漏洞经常和 OGNL 有关，是因为 Struts2 把请求参数、Action 属性、ValueStack、标签渲染和表达式求值结合得比较深。一旦用户输入进入 OGNL 表达式解析流程，就
  可能从普通参数绑定变成表达式执行。

  OGNL 本身可以访问对象属性、调用方法、操作上下文对象。在安全限制不足或被绕过时，OGNL 可以通过反射调用 Java 方法，进一步访问 Runtime、ProcessBuilder、ClassLoader
  等危险能力，所以很多 Struts2 漏洞最终表现为 RCE。

  代码审计时可以这样说：

  我会重点看：
  Struts2 版本和历史 CVE；
  是否使用了危险插件或拦截器；
  Action 参数绑定和类型转换逻辑；
  标签属性中是否存在 %{...} 二次解析；
  文件上传、Content-Type、异常处理、重定向参数等入口；
  是否有对 ValueStack、ActionContext、OgnlUtil 的直接操作；
  以及全局 OGNL 安全配置是否被放宽。
```



### EL表达式
EL 表达式注入本质是应用将用户输入拼接进 ${...}、#{...} 等表达式上下文并交给 JSP/JSF/Spring EL 等引擎解   

析，导致攻击者可访问对象属性、调用方法，严重时通过反射、类加载或上下文对象实现命令执行。                 

利用方式是向可控参数、模板、错误信息、动态配置等位置注入 EL 语句触发表达式求值；特征是出现 ${}/#{} 语法、服务端表达式解析、可读取上下文变量，并可能伴随 Runtime.exec、ProcessBuilder、反射链或 Spring Bean 访问。



### Log4j2
Log4j2 漏洞本质是日志框架在记录用户可控内容时会解析 ${} Lookup 表达式，旧版本中 ${jndi:ldap/rmi://...} 会触发 JNDI 查询，进而访问攻击者控制的 LDAP/RMI 服务并加载恶意对象或触发本地 Gadget。                      

  利用方式是把恶意 JNDI 表达式放入请求头、参数、User-Agent、日志字段等会被记录的位置；特征是影响 Log4j2 2.0-beta9 到 2.14.1，关键标识为 ${jndi:...}、LDAP/RMI 出网、JNDI Lookup、Log4Shell/RCE。

```plain
JDK 高版本对 JNDI 远程加载做了限制后，为什么仍然可能存在利用思路？
```

```plain
  JDK 高版本默认限制了 JNDI 远程 codebase 加载，所以不能简单依赖远程加载恶意 class。但漏洞仍可能有风险，因为 JNDI 查询本身仍可造成出网探测、环境信息泄露、SSRF；如
  果目标 classpath 中存在可利用的本地 ObjectFactory、BeanFactory 或其他 gadget，也可能通过本地类触发危险逻辑。
```

### springboot
**认证与授权**：Spring Boot 常结合 Spring Security 实现登录认证和权限控制，认证解决“你是谁”，授权解决“你能访  问什么”。                                                                                                

**Spring Security 核心**：核心流程是请求进入过滤器链 SecurityFilterChain，经过认证过滤器、权限校验、异常处理等组件，最终决定放行或拒绝。                                                                             

**过滤器链**：Spring Security 本质基于一组 Servlet Filter，例如登录认证、JWT 校验、CSRF 校验、匿名用户处理异常处理等都在过滤器链中完成。                                                                           

**Authentication**：表示当前用户认证信息，包含用户身份、凭证和权限，认证成功后会存入 SecurityContext。  ** SecurityContext**：保存当前请求线程的认证状态，通常通过 SecurityContextHolder 获取当前登录用户。       **   UserDetailsService**：用于根据用户名加载用户信息，常结合数据库查询用户、密码、角色、权限。                

  ** PasswordEncoder：**用于密码加密和校验，推荐使用 BCryptPasswordEncoder，不能明文存储密码，也不应使用 MD5 直接存密码。                                                                                               

**   JWT 安全：**前后端分离项目常用 JWT 做无状态认证，服务端通过过滤器解析 Token、校验签名和过期时间，再写入 SecurityContext。                                                                                        

**CSRF 防护：**CSRF 是利用用户登录态伪造请求，传统 Session + Cookie 架构需要开启 CSRF 防护；纯 JWT 且不依赖  Cookie 的接口通常可关闭 CSRF。                                                                           

**CORS 跨域：**浏览器跨域请求需要配置 CORS，不能简单使用 * 搭配凭证，生产环境应限制可信域名、方法和请求头。  

**接口鉴权：**通过 URL、角色、权限注解控制访问，例如 hasRole、hasAuthority、@PreAuthorize，敏感接口必须服务端校验，不能只依赖前端隐藏按钮。                                                                           

**方法级权限：**使用 @EnableMethodSecurity 开启方法级鉴权，常配合 @PreAuthorize 控制业务方法访问。     **安全响应头：**应配置常见响应头，例如 X-Content-Type-Options、X-Frame-Options、Content-Security-Policy、Strict-Transport-Security，降低 XSS、点击劫持等风险。                                                    

**输入校验：**接口参数必须做白名单校验，常用 @Validated、@NotNull、@Size、@Pattern，防止非法参数进入业务和数据库层。                                                                                                 

**SQL 注入防护：**使用 MyBatis/JPA 参数绑定，避免字符串拼接 SQL；MyBatis 中优先使用 #{}，谨慎使用 ${}。  ** 文件上传安全：**限制文件类型、大小、后缀和存储路径，文件名要重命名，防止目录穿越、WebShell 上传和任意文件覆 盖。                                                                                                     

**敏感信息保护：**配置文件中的数据库密码、密钥、Token 不能硬编码或提交到仓库，日志中避免打印密码、身份证、手机号、Token 等敏感数据。                                                                                 

** Actuator 安全：**生产环境不要暴露全部 Actuator 端点，尤其是 /env、/beans、/heapdump、/shutdown，应限制端 点、加认证或只允许内网访问。                                                                             

**错误信息处理：**不要把异常堆栈、SQL、系统路径直接返回给前端，应统一异常处理并返回通用错误信息。          **反序列化风险：**谨慎使用不可信 JSON/XML/YAML 反序列化，限制多态类型，避免启用危险的默认类型解析。   **一句话总结：**Spring Boot 安全重点是认证授权、过滤器链、密码加密、JWT/Session 管理、CSRF/CORS、输入校验、SQL 注入防护、文件上传、敏感信息和 Actuator 暴露面控制。

## 审计
工具：jd-gui、jar-anayzer、javachains、CodeQl、dabby

SSTI：EL、OGNL

文件上传：路径绕过、软链接



### 静态分析
#### 概念
静态分析的核心原理是在不运行程序的情况下，把源码、字节码或中间表示解析成 AST、CFG、调用图、数据流图等结构，再基于规则或语义模型分析代码中的潜在缺陷；其中数据流分析关注“用户输入从 source 是否能流到危险 sink” 控制流分析关注代码执行路径，污点分析则用于判断外部可控数据是否经过校验或净化后进入敏感 API。             

利用方式通常是通过 CodeQL、Soot、Tabby、Semgrep、Fortify 等工具对项目进行规则扫描、调用链追踪和漏洞模式匹配，用于发现 SQL 注入、命令执行、反序列化、SSRF、权限绕过等问题；特征是覆盖面广、适合前置审计和批量发现问题，但存在误报/漏报，准确性依赖代码建模、框架识别、数据流规则和人工复核。



#### codex与claude区别
代码审计 Skill 本质上是把人工审计经验、漏洞模型、检查步骤和验证标准结构化成可复用的指令体系，让大模型在审计时按既定方法读取代码、建立调用链、定位 source/sink、判断可控性并验证漏洞；区别在于 Codex 更偏“执行和验证闭环”，会倾向于跑命令、检索、复现、补丁和测试，适合明确目标的审计验证，而 Claude   Code 更偏“上下文理解和长链推理”，更适合大仓库语义理解、多文件关联和复杂逻辑推断。                        

    利用方式是把审计流程沉淀为 Skill，让模型按漏洞类型分阶段执行信息收集、入口识别、数据流追踪、危险函数确认 和误报排除；特征是 Skill 不是简单 prompt，而是可复用的审计工作流，Codex 的优势在纪律性和可验证性，Claude Code 的优势在全局理解和召回率，实际审计中更适合结合使用：Claude 偏发现线索，Codex 偏落地验证。

### 如何审计一个陌生的项目
```plain
  第一步看项目类型和依赖：确认是 Spring、Struts、Servlet 还是其他框架，检查 pom.xml / build.gradle 中是否存在高风险依赖，比如 Fastjson、Shiro、
  CommonsCollections、SnakeYAML、Hessian、XStream、Log4j2、Dubbo、Spring 相关组件等。

  第二步找入口：看 Controller、Servlet、Filter、Interceptor、路由配置、文件上传接口、反序列化入口、JSON/XML/YAML 解析点、表达式解析点、模板渲染点、JNDI/RMI 调用
  点。

  第三步做 source 到 sink：从用户可控参数出发，追踪到危险函数，比如 readObject、parseObject、lookup、Runtime.exec、ProcessBuilder、ScriptEngine.eval、SpEL/OGNL/EL
  表达式解析、文件写入、SQL 拼接、模板解析等。

  第四步结合工具：用 Tabby 或代码搜索建立调用关系，用 Neo4j 查询 source 到 sink 的路径；同时用 AI 辅助总结路由、识别危险 API、解释复杂调用链，但关键结论必须自己验
  证。

  第五步优先验证低成本漏洞：硬编码密钥、任意文件读写、SpEL/OGNL/EL 注入、Fastjson autoType、Shiro rememberMe、反序列化入口、SQL 注入、路径穿越、文件上传绕过。
```



### AI辅助审计
```plain
  1. 你会让 AI 在代码审计中做哪些事情？
  2. 哪些事情不能完全交给 AI？
  3. 如何避免 AI 审计时产生幻觉或误报？

```

```plain
  我会让 AI 做几类辅助工作：快速理解项目结构、总结路由和入口、梳理 source 到 sink 的调用链、解释复杂业务逻辑、识别危险 API 使用点、对比依赖版本和历史漏洞、辅助生
  成验证 payload 或测试思路。

  但漏洞是否真实存在、是否可达、是否可控、是否可利用，不能完全交给 AI。尤其是权限条件、运行时配置、依赖版本、过滤规则、上下文约束、payload 是否实际触发，都必须自
  己通过代码阅读、调试或本地复现验证。

  避免幻觉：

  我会把 AI 的输出当成候选假设，而不是结论。具体做法是给 AI 提供明确上下文，比如关键文件、调用栈、依赖版本、路由信息；要求它标出证据位置；对每个结论回到源码确认；
  用 grep/Tabby/Neo4j/调试器验证可达性；最后用最小 payload 或单元测试验证漏洞是否真实触发。
```

## 研究


## IAST DAST SAST
SAST：静态应用安全测试                                                                                                                        

  不运行程序，直接分析源码、字节码或二进制文件，发现代码中的安全缺陷。           

  优点是能早期发现问题、定位到代码行；缺点是误报相对较多，难发现运行时问题。                                                                                                                                                                                                              

  DAST：动态应用安全测试                                                                                                                        

  在程序运行状态下，从外部模拟攻击请求进行安全测试，比如扫描 Web 接口漏洞。         

  优点是更接近真实攻击场景，误报相对低；缺点是难定位具体代码，覆盖率依赖测试流量。                                                                                                                   

  IAST：交互式应用安全测试                                                                                                                      

  在程序运行时通过 Agent、探针等方式监控代码执行、数据流和请求响应，结合静态与动态分析。 

  优点是定位准确、误报低、能看到真实调用链；缺点是需要部署探针，对环境有一定侵入。                                                                                                                                                                 

  一句话对比：                                                                                                                                  

  SAST 看代码，DAST 打应用，IAST 在应用运行时看内部执行过程。

### 新技术研究
#### 类型转换攻击：幽灵比特
<font style="color:rgb(18, 18, 18);">类型转换攻击的核心原理是利用 Java 中 char 到 byte 这类窄化类型转换的静默截断行为：char 是 16 位无符号整 数，而 byte 只有 8 位有符号范围，强转时高 8 位会被丢弃，只保留低 8 位；因此两个表面不同的字符可能在转成 byte 后得到相同值，形成所谓“幽灵比特”差异，导致过滤、校验、签名、编码转换与真实使用阶段看到的数据不一致。 </font>

<font style="color:rgb(18, 18, 18);">利用方式通常是构造高位不同但低 8 位相同的字符，绕过基于 char/String 的黑名单、权限判断或协议校验，再在后 续转成 byte[]、写入流、编码处理或底层解析时还原成危险字节语义；特征是漏洞不依赖特定框架，而出现在 char -> byte、String -> byte[]、自定义编码/解码、手写过滤器和二进制协议处理链路中，排查重点是窄化强转、隐式截断、 前后编码不一致和“校验对象”与“执行对象”不一致。</font>



### 内存马
<font style="color:rgb(18, 18, 18);">Java 内存马的核心原理是：攻击者在拿到一定代码执行能力后，利用 Java Web 容器或框架的动态注册机制，把恶意对 象注册进当前 JVM，例如 Filter、Servlet、Listener、Interceptor、Controller、Valve、Agent 等。之后每次请求 经过对应链路时，容器会调用这些对象的方法，恶意逻辑就能在内存中执行</font>



#### 常问知识点
**<font style="color:rgb(18, 18, 18);">典型流程：</font>**

<font style="color:rgb(18, 18, 18);"> 1. 获得执行入口 例如漏洞利用、反序列化、表达式注入、RCE、后台上传等。 </font>

<font style="color:rgb(18, 18, 18);">2. 动态注入组件 通过反射、类加载器、容器内部对象，把恶意类或实例挂到运行时结构里。 </font>

<font style="color:rgb(18, 18, 18);">3. 绑定请求触发点 比如 URL、Header、参数、Cookie 中携带特征值时才执行命令，平时保持隐蔽。</font>

<font style="color:rgb(18, 18, 18);"> 4. 驻留在 JVM 内存 不一定写入磁盘文件，重启后通常失效，除非结合持久化手段。 </font>

<font style="color:rgb(18, 18, 18);"></font>

**<font style="color:rgb(18, 18, 18);">常见类型：</font>**<font style="color:rgb(18, 18, 18);"> </font>

<font style="color:rgb(18, 18, 18);">- Filter 型：最常见，利用请求过滤链，优先级高，覆盖面广。 -</font>

<font style="color:rgb(18, 18, 18);"> Servlet 型：动态注册新的 Servlet 映射。 </font>

<font style="color:rgb(18, 18, 18);">- Listener 型：监听请求、会话、上下文事件。 -</font>

<font style="color:rgb(18, 18, 18);"> Interceptor 型：常见于 Spring MVC。 </font>

<font style="color:rgb(18, 18, 18);">- Controller 型：动态注册 Spring 路由。 </font>

<font style="color:rgb(18, 18, 18);">- Tomcat Valve 型：挂在 Tomcat Pipeline 上，更靠近容器底层。 </font>

<font style="color:rgb(18, 18, 18);">- Java Agent 型：通过 Instrumentation 修改字节码，隐蔽性更强。 </font>

<font style="color:rgb(18, 18, 18);"></font>

**<font style="color:rgb(18, 18, 18);">关键技术点： </font>**

<font style="color:rgb(18, 18, 18);">- 反射访问容器私有字段</font>

<font style="color:rgb(18, 18, 18);"> - ClassLoader 动态加载类 </font>

<font style="color:rgb(18, 18, 18);">- 修改 Tomcat/Spring 内部注册表 </font>

<font style="color:rgb(18, 18, 18);">- 请求链劫持 </font>

<font style="color:rgb(18, 18, 18);">- 字节码增强或运行时注入 </font>

<font style="color:rgb(18, 18, 18);"></font>

**<font style="color:rgb(18, 18, 18);">检测思路： </font>**

<font style="color:rgb(18, 18, 18);">- 排查异常 Filter/Servlet/Listener/Valve </font>

<font style="color:rgb(18, 18, 18);">- 比对运行时组件和配置文件是否一致 </font>

<font style="color:rgb(18, 18, 18);">- 检查内存中异常类、匿名类、动态生成类 </font>

<font style="color:rgb(18, 18, 18);">- 关注可疑反射、命令执行、Base64、加密通信逻辑 </font>

<font style="color:rgb(18, 18, 18);">- 使用 Arthas、jcmd、JMX、内存 dump 分析</font>

#### Agent内存马
Java Agent 内存马的核心原理是借助 JVM 提供的 java.lang.instrument 机制，在程序启动阶段通过 premain，或运 行阶段通过 agentmain + Attach API 获取 Instrumentation 对象；拿到该对象后可以注册 ClassFileTransformer， 在类加载或类重定义时拦截目标类字节码，把恶意逻辑插入到 Web 容器的请求处理流程中，例如 Tomcat Filter/ Servlet/Valve、Spring Controller/Interceptor 等。

利用方式通常是通过 Attach API 动态加载 Agent JAR，或在启动参数中指定 -javaagent，修改 Filter/Servlet/   Listener/Interceptor、Tomcat Valve、Spring Controller 等关键类；特征是无落地 WebShell、驻留 JVM 内存、依赖字节码修改/类重定义，排查重点是异常 Agent、Attach 行为、Transformer、被修改的容器核心类。

#### Filter内存马
  Tomcat Filter 内存马的核心是动态修改 Web 容器运行时结构，把恶意 Filter 注册进当前 Web 应用的过滤器链中。通常会通过 ServletContext、ApplicationContext 或反射拿到StandardContext，然后修改 filterDefs、filterMaps、filterConfigs 等对象，使请求进入 ApplicationFilterChain 时触发恶意 Filter#doFilter。



<font style="color:rgb(18, 18, 18);">Tomcat Filter 内存马的原理是利用 Tomcat 运行期的 Filter 注册与调度机制：请求进入容器后，StandardContext 会根据 filterDefs、filterMaps、filterConfigs 组装 ApplicationFilterChain，并按匹配规则依次调用 Filter#doFilter()；</font>

<font style="color:rgb(18, 18, 18);">攻击者通过反射或上下文对象获取当前 StandardContext，动态写入恶意 FilterDef、FilterMap 和 ApplicationFilterConfig，从而在不修改 web.xml 的情况下把恶意 Filter 插入请求链。 </font>

<font style="color:rgb(18, 18, 18);">利用方式通常是在反序列化、JNDI、文件上传等漏洞入口执行注入代码，将恶意 Filter 映射到 /* 或指定路径，在 doFilter() 中读取参数并执行命令、回显结果或转发控制；</font>

<font style="color:rgb(18, 18, 18);">特征是内存中出现异常 Filter 名称/类、可疑 /* 映射、 StandardContext 的 Filter 相关结构被动态修改，重启后一般失效，除非额外做持久化。</font>



#### 其他面试题
```plain
Agent 内存马和 Filter 内存马的区别是什么？
```

```plain
  Agent 内存马更偏 JVM 层。它利用 javaagent、Attach API 或 Instrumentation 对已加载类进行字节码增强，例如修改 Tomcat、Spring MVC、Controller、FilterChain、Servlet
  或业务方法的字节码，在方法入口插入恶意逻辑。

  Filter 内存马依赖 Web 容器的组件注册机制，主要存在于某个 Web 应用上下文里；Agent 内存马作用范围更底层，可能跨应用、跨框架，隐蔽性和影响面更大，但落地条件也更
  高，比如需要 attach 权限、Instrumentation 能力或可执行的 agent jar。
```

### 反射
#### Unsafe
Unsafe 反射 Bypass 的原理是利用 sun.misc.Unsafe/jdk.internal.misc.Unsafe具备直接读写对象内存、修改字段值、绕过构造方法等底层能力，绕开 JDK 9 以后模块化和 JDK 16/17强封装对普通反射的限制；当 setAccessible(true)、访问内部类或私有字段被 InaccessibleObjectException 拦截时，可以通过 Unsafe 获取字段偏移量并直接修改关键访问控制字段，从而间接恢复对私有成员或内部 API的访问能力。                                  利用方式通常是在高版本 JDK 环境下，通过反射先获取 Unsafe 实例，再配合字段偏移、内存读写、对象实例化等能力突破反射访问限制，常见于反序列化链、高版本 JDK 绕过、动态类加载或框架内部对象篡改场景；特征是代码中出现 Unsafe、theUnsafe、objectFieldOffset、putObject/putBoolean 等调用，目的往往是绕过模块封装、私有字段访问限制或构造方法约束。

#### JDK21强封装绕过
JDK21 强封装突破的核心原理是：JDK9 引入模块系统后，java.base 等核心模块默认不再向外开放内部包，JDK16/17以后进一步强化，普通 Field.setAccessible(true)、Method.setAccessible(true) 访问 JDK 内部类会直接触发InaccessibleObjectException；绕过思路通常是借助仍可触达的低层能力，如 Unsafe、MethodHandles.Lookup、模块 opens/exports 状态修改等，绕过正常反射的访问检查链，重新获得对私有成员或内部 API 的调用能力。            

 利用方式一般是在高版本 JDK 下先获取可突破访问边界的能力，再打开目标模块、构造高权限 Lookup 或直接操作对 象/字段，从而继续完成私有方法调用、内部类访问、动态类加载、反序列化链适配等操作；特征是普通反射路径失效，需要依赖 Unsafe、IMPL_LOOKUP、MethodHandles、Module 相关调用，常见报错特征是       InaccessibleObjectException，安全排查重点是异常模块开放、反射访问 JDK 内部包和高权限 Lookup 的获取行为。



### RASP
RASP 的核心原理是在应用运行时把防护逻辑嵌入 JVM 进程内部，通常通过 Java Agent 获取 Instrumentation，再利用字节码增强技术改写或 Hook 关键类/方法，例如命令执行、文件读写、SQL 执行、反序列化、表达式解析等敏感点；当请求触发危险调用时，RASP 能结合调用栈、参数、上下文和规则判断是否为攻击行为，并在应用内部完成告警或阻断。                                                                                                     

利用方式是启动时 -javaagent 挂载或运行时 Attach 注入 Agent，对目标方法插桩并加入检测逻辑；

特征是防护点更贴近真实执行链，能看到 WAF 看不到的运行时语义，但也依赖 Hook 覆盖面、规则质量和性能控制，排查重点包括异常Agent、ClassFileTransformer、被增强的核心类以及对敏感 API 的统一拦截逻辑。



#### JNI加载动态库
<font style="color:rgb(18, 18, 18);">JNI 加载动态库执行恶意代码的原理是利用 Java Native Interface 打通 Java 与本地 C/C++ 代码的边界：Java 层通 过 native 方法声明本地接口，再由 System.load() 或 System.loadLibrary() 将 .dll/.so 动态库加载进 JVM 进 程，随后 JVM 按 JNI 命名规则或注册表绑定 Java 方法与本地函数；一旦本地函数被调用，代码就脱离 Java 沙箱和 字节码层限制，直接以当前进程权限执行系统级操作。</font>

<font style="color:rgb(18, 18, 18);"> 利用方式通常是在文件上传、反序列化、表达式执行、Agent 注入等入口写入并加载恶意动态库，再调用对应 native 方法完成命令执行、内存操作、权限维持或绕过 Java 层检测；特征是出现异常 .dll/.so 文件、System.load/ loadLibrary 调用、native 方法声明、JNI 导出函数或 JVM 进程加载了可疑本地库，检测时应重点关注临时目录落地 库文件和 Java 进程的动态库加载行为。</font>

<font style="color:rgb(18, 18, 18);"></font>

#### <font style="color:rgb(18, 18, 18);">FFM API绕过</font>
FFM API 绕过 RASP 的原理是利用 JDK 新引入的 Foreign Function & Memory API 直接调用本地函数和操作堆外内存，它不再走传统的 Runtime.exec()、ProcessBuilder 或 JNI 动态库加载路径，而是通过 Linker、SymbolLookup、MemorySegment、FunctionDescriptor、MethodHandle 等接口解析并调用系统库函数；如果 RASP 只 Hook Java 层命令执行 API 或常见 JNI 加载点，就可能漏掉这种从 Java 直接进入 native 函数的执行路径。                       

利用方式通常是在高版本 JDK 环境下通过 FFM 查找 libc、kernel32 等系统库符号，构造函数签名后调用 system、CreateProcess 等本地函数完成命令执行或内存操作；特征是代码中出现 java.lang.foreign、               Linker.nativeLinker()、SymbolLookup、MemorySegment、downcallHandle 等调用，行为上表现为 Java 进程未触发常规命令执行 Hook 却产生子进程或 native 级敏感操作。



#### 其他面试题
```plain
  1. RASP 在 Java 应用中通常如何检测命令执行或反序列化攻击？
  2. 攻击者为什么会考虑用 JNI 或 FFM API 绕过？
  3. 如果你是防守方，会如何针对这类绕过做检测？
```

```plain
  JNI / FFM 绕过：

  攻击者考虑 JNI 或 FFM API，是因为很多 RASP 主要 Hook Java 层 API。如果攻击者不走 Runtime.exec 或 ProcessBuilder，而是通过 JNI 调 native 方法，或者在 JDK 22 前后
  的 Foreign Function & Memory API 中直接调用 libc/kernel32 等 native 函数，就可能避开只覆盖 Java 层 sink 的检测。

  防守角度：

  防守时不能只盯 Java 层 Runtime.exec。还要监控 System.load/System.loadLibrary、JNI native 方法注册、可疑 so/dll 加载、FFM Linker/nativeLinker
  调用、MemorySegment/FunctionDescriptor 使用、异常 ClassLoader、Attach 行为、Agent 注入、以及 JVM 进程产生子进程或异常网络连接等系统层行为。
```

### 利用链探测
#### Class探测
Class 探测的原理是利用 Java 反序列化过程中 ObjectInputStream 会根据序列化流里的类描述符调用resolveClass() 加载目标类：如果目标环境存在该类、serialVersionUID 匹配且未被反序列化过滤器拦截，反序列化 会继续向后执行；如果类不存在、版本不符或被过滤，则会在类解析阶段失败，因此可以通过可观测差异判断目标 classpath 中是否存在某些 Gadget 依赖。                                                                   

  利用方式通常是在黑盒反序列化入口构造探测型 payload，对候选类逐个探测，并结合 DNS/HTTP 回连、响应差异、异常回显或时间特征判断类是否存在，从而缩小可用链范围；特征是它本质属于信息探测而非直接 RCE，常用于确认依赖 Jar、版本、过滤规则和可用 Gadget，日志中可能出现 ClassNotFoundException、InvalidClassException、反序列化 过滤拦截或异常类加载记录。



#### 序列化炸弹
• 序列化炸弹探测的原理是利用反序列化在“类解析成功后”才会继续构造对象图这一点：payload 中先放入待探测类的类描述符，如果目标环境存在该类且未被过滤，反序列化会继续处理后续恶意构造的超大/递归对象结构，触发高 CPU、内存消耗、超时或连接中断；如果类不存在、serialVersionUID 不匹配或被过滤器拦截，则会在前置解析阶段失败，不会  进入炸弹逻辑。                                                                                           

 利用方式是在黑盒环境下构造“目标类描述符 + 序列化炸弹”的组合 payload，通过响应时间、连接是否卡死、服务异 常、资源消耗差异来判断目标类是否存在；特征是无需命令执行或回连，适合无回显场景，但副作用较大，可能造成DoS，排查时关注异常反序列化请求、短时间 CPU/内存飙升、OutOfMemoryError、StackOverflowError 或反序列化超时记录。

# 其他面试题
```plain
  1. Hessian 和 Kryo 的反序列化机制分别是什么？它们和 Java 原生反序列化的攻击面有什么区别？
  
  2. MySQL JDBC 反序列化通常会出现在什么场景？你会优先关注哪些参数、配置或调用方式？
  
  3. 你说的“特殊反序列化入口”除了 ObjectInputStream.readObject()，还会重点看哪些原生或框架入口？
  
  4. SAST、DAST、IAST 的核心差异是什么？如果只给你一种，你会优先用哪种做 Java 代码审计辅助，为什么？
  
  5. 你提到关注 Java 安全最新技术。你怎么理解 ghost 类型转换攻击这类问题？它和传统反序列化/表达式注入的思路有什么不同？
  
  6. 你对 AgentScope for java 的理解是什么？它更像安全产品、开发框架，还是审计辅助工具？
```

```plain
  1. Hessian / Kryo
     Hessian 是一种二进制 RPC/序列化协议，和 Java 原生反序列化不同，它走的是 Hessian2Input/Hessian2Output 这类协议接口。风险点在于：服务端把不可信 Hessian 数据还
     原成 Java 对象时，如果 classpath 里有可触发副作用的类，也可能形成利用。

  Kryo 是高性能二进制序列化库，通常通过 writeClassAndObject/readClassAndObject 重建对象图。它本身不是 Java 原生序列化，但如果配置宽松、允许任意类名或反射读取字
  段，再加上目标类存在危险副作用，也会有攻击面。JDK 9+ 强封装后，Kryo 这类库也更容易受到反射访问限制影响。

  2. MySQL JDBC 反序列化
     这里通常重点看 Connector/J 里历史上的 autoDeserialize 之类能力。标准判断是：应用是否会把数据库返回的 BLOB 或序列化字段直接还原成对象。只要输入数据可被攻击者
     间接控制，就可能出现反序列化风险。较新的 Connector/J 已经把这类功能逐步弃用或移除，所以面试里要强调“具体是否可利用，要看驱动版本、配置和数据流”。

  3. 特殊反序列化入口
     除了直接的 ObjectInputStream.readObject()，我还会重点看：
     readUnshared、Externalizable.readExternal()、RMI/JRMP 相关入口、框架封装的 Hessian/Kryo/Fastjson/Jackson/XML/YAML 解析入口，以及任何最终落到对象图重建的地
     方。
     面试里可以总结成一句：不只看 Java 原生入口，也看所有“把外部输入变成对象”的位置。

  4. SAST / DAST / IAST
     SAST 是静态分析，直接看源码或字节码，适合大范围找漏洞面。
     DAST 是黑盒测试，从外部发请求验证可达性，更适合确认接口是否真能打。
     IAST 是运行时插桩，能把请求、调用链和数据流结合起来，适合做“边跑边看”。

  如果做 Java 代码审计，通常我会先用 SAST 找面，再用 DAST 或 IAST 验证。只选一种的话，审计场景偏 SAST，实战验证偏 IAST。

  5. ghost 类型转换攻击
     如果你说的是最近常提的 Ghost Bits / Cast Attack 方向，标准理解就是：利用 Java 中类型窄化、编码转换或归一化差异，让不同层看到的输入不一致。比如某些字符在 char
     -> byte、writeBytes、编码转换里会被截断或重解释，WAF 看到的是“无害字符串”，后端却还原成了危险字节序列。
     它和传统反序列化不同，不依赖 gadget 链，核心是输入表示差异。

  6. AgentScope for Java
     AgentScope for Java 不是安全产品，而是 JVM 上的智能体框架。它提供 Agent、Tool、Harness、工作区、沙箱、MCP/A2A 支持，适合做 AI 审计助手、自动化分析、任务编排
     和多智能体协作。
     如果从安全面试角度说，可以把它理解成“可用于构建 Java 侧 AI 分析和自动化工作流的基础框架”。
```
