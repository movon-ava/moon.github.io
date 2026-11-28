---
title: "RMI基础"
slug: nhdd8igtc3kb8ftn
doc_id: 263972902
category: "漏洞研究"
path: "漏洞研究 / 组件 / RMI"
created: 2026-04-01 13:22
updated: 2026-04-04 09:08
words: 29793
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/nhdd8igtc3kb8ftn
---
# RMI介绍
<font style="color:rgb(80, 80, 92);">RMI 全称 Remote Method Invocation（远程方法调用），即在一个 JVM 中 Java 程序调用在另一个远程 JVM 中运行的 Java 程序，这个远程 JVM 既可以在同一台实体机上，也可以在不同的实体机上，两者之间通过网络进行通信。</font>

<font style="color:rgb(80, 80, 92);">RMI 依赖的通信协议为 JRMP(Java Remote Message Protocol，Java 远程消息交换协议)，该协议为 Java 定制，要求服务端与客户端都为 Java 编写，规定了客户端和服务端通信要满足的规范。</font>

+ <font style="color:rgb(80, 80, 92);">RMI包括以下三个部分</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775108694734-4bb6165e-31c9-494f-b194-e6c21efd5f4d.png)

+ Server服务端：通过绑定远程对象，这个对象可以封装很多网络操作，也就是Socket
+ Client客户端：客户端会调用服务端的方法
+ Registry注册端：提供服务注册与服务获取。即Server端向Registry注册服务，比如地址、端口等一些信息。Client端Registry获取远程对象的一些信息，如地址、端口等，然后进行远程调用

# RMI实现
## 服务端
**1：先编写一个远程接口，定义自定义方法**

**要求：**

+ **接口定义域必须为public**
+ **接口必须继承Remote**
+ **自定义方法必须抛出RemoteException异常**

```java
package moon5.fun.deser.rmi.server;

import java.rmi.Remote;
import java.rmi.RemoteException;

public interface RemoteObj extends Remote {
    public String sayHello(String keywords) throws RemoteException;
}
```

**<font style="color:rgb(80, 80, 92);">2：定义该接口的实现类</font>**

**<font style="color:rgb(80, 80, 92);">要求：</font>**

+ **<font style="color:rgb(80, 80, 92);">实现远程接口</font>**
+ <font style="color:rgb(80, 80, 92);">继承 UnicastRemoteObject 类，用于生成 Stub（存根）和 Skeleton（骨架）。</font>
+ <font style="color:rgb(80, 80, 92);">构造函数需要抛出一个RemoteException错误</font>
+ <font style="color:rgb(80, 80, 92);">实现类中使用的对象必须都可序列化，即都继承</font>`<font style="color:rgb(83, 83, 96);">java.io.Serializable</font>`

```java
package moon5.fun.deser.rmi.server;

import java.rmi.RemoteException;
import java.rmi.server.UnicastRemoteObject;

public class RemoteObjImpl extends UnicastRemoteObject implements RemoteObj {
    protected RemoteObjImpl() throws RemoteException {
    }

    @Override
    public String sayHello(String keywords) throws RemoteException {
        String upperCase = keywords.toUpperCase();
        System.out.println(upperCase);
        return upperCase;
    }
}
```

**3：注册远程对象**

+ **port参数不写默认是1099**
+ **bind绑定只要和客户端查找的registry一致即可**

```java
package moon5.fun.deser.rmi.server;


import java.rmi.Naming;

public class RmiServer {
    public static void main(String[] args) throws Exception{
        //实例化远程对象
        RemoteObjImpl remoteObj = new RemoteObjImpl();
        //绑定对象实例到注册中心
        Naming.rebind("rmi://localhost:1099/remoteObj", remoteObj);
    }
}

```

## 客户端
客户端只需要从注册器中获取远程对象，然后调用方法即可。

客户端也需要一个远程对象的接口，不然不知道获取的对象是什么类型的

**定义远程对象的接口**

```java
package moon5.fun.deser.rmi.Client;

import java.rmi.Remote;
import java.rmi.RemoteException;

public interface RemoteObj extends Remote {
    public String sayHello(String keyWords) throws RemoteException;
}
```

**编写客户端的代码，获取远程对象，调用方法**

```java
package moon5.fun.deser.rmi.Client;

import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;

public class RmiCllient {
    public static void main(String[] args) throws Exception {
        //从注册器中获取远程对象
        Registry registry = LocateRegistry.getRegistry("211.154.17.178", 1099);
        RemoteObj remoteObj = (RemoteObj) registry.lookup("remoteObj");
        //调用方法
        remoteObj.sayHello("Hello");
    }
}

```

运行服务端和客户端

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775114831075-0ef151f2-aaf5-47a7-a3df-e0a72ed98515.png)

# Wireshark分析RMI通信原理
Wireshark抓取**Loopback: Npcap Loopback Adapter**的流量

## 数据段与注册中心建立通信
<font style="color:rgb(80, 80, 92);">客户端查询需要调用的函数的远程引用，注册中心返回远程引用和提供该服务的服务端 IP 与端口</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775115983302-fe26baf9-ef5d-467a-814d-cccac955f6e6.png)<font style="color:rgb(80, 80, 92);">数据端与注册中心（1099 端口）建立通讯完成后，RMI Server 向远端发送了⼀个 “Call” 消息，远端回复了⼀个 “ReturnData” 消息，然后 RMI Server 端新建了⼀个 TCP 连接，连到远端的 4296端⼝</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775116279753-257abae9-4fce-4408-801a-ac0b362d4e06.png)

## 客户端与服务端建立TCP通信
客户端会新起一个端口与服务端建立通讯，<font style="color:rgb(80, 80, 92);">客户端发送远程引用给服务端，服务端返回函数唯一标识符，来确认可以被调用</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775116634586-dc7ede5a-0217-4016-8b71-78c36cf78f0a.png)

以上两个过程对应下面两段代码

```java
Registry registry = LocateRegistry.getRegistry("127.0.0.1", 1099);  
RemoteObj remoteObj = (RemoteObj) registry.lookup("remoteObj"); // 查找远程对象
```

<font style="color:rgb(80, 80, 92);">这里会返回一个 Proxy 类型函数，这个 Proxy 类型函数会在我们后续的攻击中用到。</font>

## 客户端序列化数据至服务端
客户端会将序列化的调用函数的输入参数传输至服务端

这一步服务端也会返回序列化的执行结果至服务端

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775116863916-0c331b66-3799-4e41-bc1f-4d403643ccae.png)

上面通讯过程对应了下面的代码

```java
remoteObj.sayHello("hello");
```

可以发现所有的数据流都是使用序列化传输的，那必然在客户端和服务端都存在反序列化的语句

## 通信原理总结
<font style="color:rgb(80, 80, 92);">实际建⽴了两次 TCP 连接，第一次是去连 1099 端口的；第二次是由服务端发送给客户端的。</font>

<font style="color:rgb(80, 80, 92);">在第一次连接当中，是客户端连 Registry 的，在其中寻找 Name 为 </font><font style="color:#080808;background-color:#ffffff;">remoteObj</font><font style="color:rgb(80, 80, 92);"> 的对象，这个对应数据流中的 Call 消息；然后 Registry 返回⼀个序列化的数据，这个就是找到的 </font>`<font style="color:rgb(83, 83, 96);">Name=</font><font style="color:#080808;background-color:#ffffff;">remoteObj</font>`<font style="color:rgb(80, 80, 92);">的对象，这个对应数据流中的ReturnData消息。</font>

<font style="color:rgb(80, 80, 92);">到了第二次连接，服务端发送给客户端 Call 的消息。客户端反序列化该对象，发现该对象是⼀个远程对象，地址在 10.10.48.195:4296，于是再与这个地址建⽴ TCP 连接；在这个新的连接中，才执⾏真正远程⽅法调⽤，也就是 </font>`<font style="color:rgb(83, 83, 96);">sayHello()</font>`

<font style="color:rgb(80, 80, 92);">RMI Registry 就像⼀个⽹关，他⾃⼰是不会执⾏远程⽅法的，但 RMI Server 可以在上⾯注册⼀个 Name 到对象的绑定关系；RMI Client 通过 Name 向 RMI Registry 查询，得到这个绑定关系，然后再连接 RMI Server；最后，远程⽅法实际上在 RMI Server 上调⽤。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775117157413-45cb5401-61d5-4d94-bab0-47db4c29c4be.png)

总结下来RMI是一个基于序列化的Java远程方法调用机制

# IDEA调试分析RMI通信原理
## RMI流程总览
通过上面的分析我们可以得知RMI有三个部分：Registry、Server、Client

如果两两通信那就总共有六个交互过程，三个创建过程，一共九个过程

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775131375951-a5cf2183-c11d-492d-bdec-b749ebd6464c.png)

## 流程分析
### 创建远程服务
RmiServer中创建远程对象这里打断点

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775131557975-cf2ae480-e78d-4e54-98cf-2694570b55a7.png)

#### 发布远程对象
F7步入，首先会进入到RemoteObjImpl的构造函数

**现在我们需要分析它是如何被发布到网络上去的**

`**<font style="color:rgb(83, 83, 96);">RemoteObjImpl</font>**`<font style="color:rgb(80, 80, 92);"> 这个类是继承于 </font>`<font style="color:rgb(83, 83, 96);">UnicastRemoteObject</font>`<font style="color:rgb(80, 80, 92);"> 的，所以先会到父类的构造函数，父类的构造函数这里的 port 传入了 0，它代表一个随机端口。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775131982107-8ea97461-1000-46fe-a0ef-96be21e6753b.png)

**这里的port不是注册中心的端口，而是远程服务的**

<font style="color:rgb(80, 80, 92);">远程服务这里如果传入的是 0，它会被发布到网络上的一个随机端口，我们可以继续往下看一看。先 f8 到 </font>`<font style="color:rgb(83, 83, 96);">exportObject()</font>`<font style="color:rgb(80, 80, 92);">，再 f7 跳进去看。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775132059104-2e1d8d23-67c6-4bd9-830c-3efb9b8581c5.png)`<font style="color:rgb(83, 83, 96);">exportObject()</font>`<font style="color:rgb(80, 80, 92);"> 是一个静态函数，它就是主要负责</font>**<font style="color:rgb(80, 80, 92);">将远程服务发布到网络上</font>**

<font style="color:rgb(80, 80, 92);">我们来看这个静态函数，第一个参数是 obj 对象，第二个参数是 </font>`<font style="color:rgb(83, 83, 96);">new UnicastServerRef(port)</font>`<font style="color:rgb(80, 80, 92);">，第二个参数是用来处理网络请求的。继续往下面跟，去到了 </font>`<font style="color:rgb(83, 83, 96);">UnicastServerRef</font>`<font style="color:rgb(80, 80, 92);"> 的构造函数。这里跟的操作先 f7，然后点击 </font>`<font style="color:rgb(83, 83, 96);">UnicastServerRef</font>`<font style="color:rgb(80, 80, 92);"> 跟进，这是 IDEA 的小技巧。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775132280267-e081d65f-9ca7-423a-8b3f-fbaecfbfca26.png)

继续跟进，跳进this看一下![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775132345912-952577a0-30b4-4e1a-9d57-7bda328c7293.png)

跳进去后是个构造函数

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775132386186-450e500b-41f6-45d9-b9aa-b15afc4a6c41.png)<font style="color:rgb(80, 80, 92);">第一个参数 ID，第三个参数为 true，所以我们重点关注一下第二个参数。</font>

<font style="color:rgb(80, 80, 92);">TCPEndpoint 是一个网络请求的类，我们可以去看一下它的构造函数，传参进去一个 IP 与一个端口，也就是说传进去一个 IP 和一个端口，就可以进行网络请求。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775132514007-8fa3cc97-e431-4f7a-bed4-65fe89139d9e.png)<font style="color:rgb(80, 80, 92);">继续 f7 进到 LiveRef 的构造函数 this 里面</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775132530777-c2e43426-f758-4550-b565-5e2830fa5e17.png)<font style="color:rgb(80, 80, 92);">这时候我们可以看一下一些赋值，发现 host 和 port 是赋值到了 endpoint 里面，而 endpoint 又是被封装在 LiveRef 里面的，所以记住数据是在 LiveRef 里面即可，并且这一 LiveRef 至始至终只会存在一个。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775132775710-67c8c77f-39b3-4bff-ac54-fcefea059c80.png)

分析完LiveRef创建的过程后，shift+F8我们继续回到LiveRef(port)的地方

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775133015087-06004651-2e1d-438e-8ef5-5cff6c6b7350.png)<font style="color:rgb(80, 80, 92);">回到上文那个地方，继续 f7 进入 super 看一看它的父类 </font>`<font style="color:rgb(83, 83, 96);">UnicastRef</font>`<font style="color:rgb(80, 80, 92);">，这里就证明整个</font>**<font style="color:rgb(80, 80, 92);">创建远程服务</font>**<font style="color:rgb(80, 80, 92);">的过程只会存在一个 LiveRef。一路 f7 到一个静态函数 </font>`<font style="color:rgb(83, 83, 96);">exportObject()</font>`<font style="color:rgb(80, 80, 92);">，我们后续的操作过程都与 </font>`<font style="color:rgb(83, 83, 96);">exportObject()</font>`<font style="color:rgb(80, 80, 92);"> 有关，基本都是在调用它，这一段不是很重要，一路 f7 就好了。直到此处出现 Stub</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775133151313-24f03b2e-5262-4cf8-8b71-f75010049a39.png)

这里我们需要理解为什么会在创建远程服务的时候创建stub

首先我们需要知道什么是stub存根，当客户端想要调用远程服务器上的一个方法时，它不能直接调用，因为方法在另一个进程或机器上。这时，stub就充当了一个代理。

当客户端“创建”或获取远程服务的引用时，它实际上得到的是一个stub对象。这个stub代表了远程服务，客户端通过与stub交互来间接与远程服务交互。

RMI会先在服务端创建一个Stub，再把Stub传到RMI Registry中，最后让RMI Client去获取Stub。

---

**接下来我们研究Stub是如何产生的**

步入到createProxy方法中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775134959896-671dabd8-1245-4b1a-9f61-05cd7d1eed02.png)

可以看到这里获取到了远程对象的实现类以及LiveRef

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775135047423-bc4b55c0-fd53-4afe-b3bb-af21e63109cf.png)

继续往下走，可以发现这里进行了类加载

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775135125678-ae76a691-80f5-44d5-b3fb-5acc71bd205e.png)

<font style="color:rgb(80, 80, 92);">第一个参数是 AppClassLoader，第二个参数是一个远程接口，第三个参数是调用处理器，调用处理器里面只有一个 ref，它也是和之前我们看到的 ref 是同一个，创建远程服务当中永远只有一个 ref。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775135336730-89e44460-6c18-4ba3-b088-a03bea4989fe.png)

此时存根stub就被创建完成了

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775135413922-766f18d1-c3e9-456b-9dd3-25ed6cee3942.png)

继续F8，一直步入到Target中，Target相当于一个总的封装，将所有用到的东西都封装到一起

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775135618217-8c49d442-362e-4a3b-ae13-a97015d705ca.png)

<font style="color:rgb(80, 80, 92);">并且这里的几个 ref 都是同一个，通过 ID 就可以查看到它们是同一个。比如比较 disp 和 stub 的。一个是服务端 ，一个是客户端的，ID 是一样的，都是 796</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775135764752-190f8b0c-4ea2-4f3e-9f05-ac3493903618.png)

继续F8步入，回到实例化target的地方，这里会通过exportObject方法将这个封装好的对象发布出去

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775136284865-da19029a-e225-4ef4-ae18-c34f73135533.png)

跟进去查看这个方法的发布逻辑，F7步入

步入到这里

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775136388160-af4b0da3-98d2-49cf-a2c0-9ff0c51337be.png)

第一条语句listen会处理网络请求，跟进去

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775136881194-29d13b45-9c2b-4095-af07-accc11634c7c.png)<font style="color:rgb(80, 80, 92);">先获取 TCPEndpoint，然后我们继续 f8 往后看，直到 </font>`<font style="color:rgb(83, 83, 96);">server = ep.newServerSocket();</font>`<font style="color:rgb(80, 80, 92);"> 这里。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775137335175-a3589f25-16d0-4fa8-9ba3-579a3b4b01ce.png)<font style="color:rgb(80, 80, 92);">它创建了一个新的 socket，已经准备好了，等别人来连接，所以之后在 Thread 里面去做完成连接之后的事儿，newServerSocket方法会给port进行赋值</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775137803457-cdc5691b-27e4-410c-86ed-2f95d900881d.png)

#### 发布完成后
之后我们观察一下远程服务被发布到哪里去了

在这里步入进去

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775138395189-4f7d89be-8aa2-46c6-9b44-e3e8fd70d48f.png)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775138425576-e01edad4-d867-49b0-a5bd-052e46fd9e7d.png)

<font style="color:rgb(80, 80, 92);">第一个语句 </font>`<font style="color:rgb(83, 83, 96);">target.setExportedTransport(this);</font>`<font style="color:rgb(80, 80, 92);"> 是一个简单的赋值，我们就不看了，看下面的 </font>`<font style="color:rgb(83, 83, 96);">ObjectTable.putTarget(target);</font>`<font style="color:rgb(80, 80, 92);">，跟进去，一路 f8，因为都是一些赋值的语句，直到此处。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775181689473-4fda4421-485f-44dd-bdcc-5d092ad117a2.png)

RMI这里会把所有的信息保存到两个table里面

#### 小结
流程总体来说并不复杂，大概就是通过exportObject发布远程对象，指定到发布的IP和端口，端口是一个随机值，会进行各种各样的封装。

这一部分是服务器自己创建远程服务并发布，所以是不存在漏洞的

### 创建注册中心+绑定
创建注册中心是与服务端相互独立的

断点打在此处，开始调试

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775182126808-d3eab20c-44b8-42bb-9ba4-9a94503df11c.png)

#### 创建注册中心
<font style="color:rgb(80, 80, 92);">首先会经过一个静态方法 ———— </font>`<font style="color:rgb(83, 83, 96);">createRegistry</font>`<font style="color:rgb(80, 80, 92);">，继续往下，走到了 </font>`<font style="color:rgb(83, 83, 96);">RegistryImpl</font>`<font style="color:rgb(80, 80, 92);"> 这个对象下，f8 进去，会发现新建了一个 </font>`<font style="color:rgb(83, 83, 96);">RegistryImpl</font>`<font style="color:rgb(80, 80, 92);"> 对象。这里 122 行，判断 port 是否为注册中心默认的port 1099，以及是否开启了 SecurityManager，也就是一系列的安全检查，这部分不是很重要，继续 f8</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775182337766-a5161147-aec0-4e31-bf6f-fd5c83ba3234.png)<font style="color:rgb(80, 80, 92);">再往下走，它创建了一个 </font>`<font style="color:rgb(83, 83, 96);">LiveRef</font>`<font style="color:rgb(80, 80, 92);">，以及创建了一个新的 </font>`<font style="color:rgb(83, 83, 96);">UnicastServerRef</font>`<font style="color:rgb(80, 80, 92);">，这段代码就和我们上面讲的</font>[**<font style="color:rgb(80, 80, 92);">创建远程对象</font>**](https://drun1baby.top/2022/07/19/Java%E5%8F%8D%E5%BA%8F%E5%88%97%E5%8C%96%E4%B9%8BRMI%E4%B8%93%E9%A2%9801-RMI%E5%9F%BA%E7%A1%80/%E5%88%9B%E5%BB%BA%E8%BF%9C%E7%A8%8B%E6%9C%8D%E5%8A%A1)<font style="color:rgb(80, 80, 92);">是很类似的，我们可以跟进 </font>`<font style="color:rgb(83, 83, 96);">setup</font>`<font style="color:rgb(80, 80, 92);"> 看一下。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775182451476-b087ade9-10da-4ee6-9f94-1047520917b9.png)

这里也和之前一样，都是调用exportObject

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775182510379-6b044123-5794-4f50-a2cf-af97201e0760.png)

区别在与第三个参数permanent，创建远程对象时是false，此时时ture，这代表创建注册中心这个对象是一个永久对象，而之前的远程对象是一个临时对象

f7步入进去，到了创建stub阶段![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775182706024-31b93026-206b-4e9f-9ba1-7256cc91c6cd.png)

跟进createProxy方法分析一下这个stub是怎么创建的

首先这里会进行一个判断

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775182792696-9785e472-7b54-4566-90b5-c40d1b763354.png)

跟进stubClassExists，这里会判断Registry_stub这个类是否存在

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775182858939-10789a5f-76c0-499f-bbc4-79cbd20f2a8a.png)

对比发布远程对象的步骤，创建注册中心走到了createStub，而发布远程对象是通过类加载进行创建动态代理的

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775183015993-d8091be0-f863-4c65-99f1-140a0e412fed.png)

跟进这个方法，这里会通过反射去创建这个对象![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775183068633-e1f2a9d2-8d55-472e-bfed-934366bdf87e.png)

这个对象里面放的也是一个ref，和发布远程对象时通过动态代理创建的对象是一致的

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775183155860-aaf94b2b-c5f8-4b48-9624-35fec3625129.png)

F8继续往下，如果stub是服务端定义好的就会执行setSkeleton方法，跟进去

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775183509969-3a80318b-bf76-4a3e-bd22-39ad1b92cca8.png)

会调用createSkeleton方法创建Skeleton，Skeleton就是服务端的代理

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775183574249-e9e6aca5-d877-4035-a6dc-2189d2a11eb2.png)Skeleton是通过forName的方式创建的

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775183632386-9048743e-6d36-4b00-98fe-bf737e5a32ff.png)

继续往下走，来到了创建Target阶段，Target和创建远程服务时候的Target作用是一样的，都是用于存储封装的数据

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775183719239-4c2a3aa3-f838-4d50-96d2-79e727a53295.png)

多了一个skel

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775183924856-deeeab71-d7af-4072-a5ce-059805c77d83.png)

一路F7到如图的位置

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775183977268-d54000dc-8be8-452f-930b-d3f347b0e43c.png)

F7跟进去，跟进putTarget方法，它会把target封装好的数据放进去

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775184046399-bda19a30-62b9-4c3d-987d-eedfd3935c1d.png)

F8到如图位置，查看一下到底封装了哪些东西

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775184119915-2fc72824-c0fb-405d-84ff-e70c73748970.png)

点开static，在objTable中封装了三个Target，我们逐个分析一下![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775184204476-f5aabbf6-9ef4-4063-bd7c-3f1d0a6fe3b4.png)

<font style="color:rgb(80, 80, 92);">先点开这个 Target@943 的 value，主要关注几个参数：disp 中的 skel，以及 stub。它们的端口都是 1099，也就是说 1099 注册中心的一些端口数据都有了。这两个 ref 是同一个，可以对比着看一下。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775184370861-4899d82a-16c8-42a9-925a-0ecbd73d05aa.png)

再点开Target@1006的value，这个stub是$Proxy的

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775184504928-01756c34-f644-4b7d-abe9-33fa1b5ac3b1.png)<font style="color:rgb(80, 80, 92);">再点开 Target@1004 的 value 的 stub 值，发现它为 DGCImpl_Stub，是分布式垃圾回收的一个对象，它并不是我们刚才创建的。这个东西挺重要的。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775184570192-e863ed10-a2cf-421d-b8a1-7ad3f9ca5281.png)<font style="color:rgb(80, 80, 92);">一个Target封装了一个远程对象实例，所以这里就是起了几个远程服务，一个端口是固定了，另外两个端口是不固定的，随机产生的。</font>

#### 绑定
绑定也就是bind操作，断点下在这里，我们开始调试![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775184742143-6dbe4766-d253-479a-a093-662ca628fafa.png)

首先会检查是否是本地绑定，之后再检查bindings中是否有东西，如果有就抛出异常

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775184925805-88d8997b-6cc6-42af-a849-311697db3b67.png)

最后会把远程对象的IP和端口放进去，结束。

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775185052227-537ce7b3-4fdf-46f8-b0c3-3219c13e8e22.png)

#### 小结
注册中心的创建和远程服务的创建很相似，只是多了一个持久的对象，这个持久的对象也就成了注册中心。绑定也就是把远程服务的IP和端口放到注册中心里



### 客户端操作
这一部分的操作是存在漏洞的，在之前wireshark分析的时候说过，RMI是一个基于反序列化的远程方法调用机制，这部分有一些有问题的反序列化操作

#### 获取注册中心
这部分是不存在漏洞的，打断点调试分析一下

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775190111493-d56c638a-0e28-4155-a28a-28ac6687693b.png)

步入进getRegistry方法，这一部分和之前是很像的

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775190252508-72f2568f-5b8f-4964-848c-890e7fdb3b05.png)

这里会创建一个Ref，将需要的东西封装进Ref中，这里封装的是注册中的IP和端口。这样我们就拿到了注册中心的stub，下一步就是查找远程对象

#### 查找远程对象
步入进lookup方法

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775190564268-8e282ad0-0963-4770-a84f-d0a8e544e6f9.png)<font style="color:rgb(80, 80, 92);">先看我们变量里面多了一个 </font>`<font style="color:rgb(83, 83, 96);">param_1="remoteObj"</font>`<font style="color:rgb(80, 80, 92);">，这个东西就是传参的 String var1，这个 var1 最后是作为序列化的数据传进去的。注册中心后续会通过反序列化读取。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775190605620-8f68ebca-bb28-4db2-a865-3be4431594e0.png)<font style="color:rgb(80, 80, 92);">接着下一步，我们看到 </font>`<font style="color:rgb(83, 83, 96);">super.ref.invoke(var2);</font>`<font style="color:rgb(80, 80, 92);">，super 就是父类，也就是我们之前说的 </font>`<font style="color:rgb(83, 83, 96);">UnicastRef</font>`<font style="color:rgb(80, 80, 92);"> 这个类。这里的 </font>`<font style="color:rgb(83, 83, 96);">invoke()</font>`<font style="color:rgb(80, 80, 92);"> 方法是类似于激活的方法，</font>`<font style="color:rgb(83, 83, 96);">invoke()</font>`<font style="color:rgb(80, 80, 92);"> 方法里面会调用 </font>`<font style="color:rgb(83, 83, 96);">call.executeCall()</font>`<font style="color:rgb(80, 80, 92);">，它是真正处理网络请求的方法，也就是客户端的网络请求都是通过这个方法实现的。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775190840747-16d8114d-9586-435b-bd0b-ab0446d2ea6e.png)

在这里打个断点

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775190950161-db17711c-3f77-4e45-90b2-2d5f24d5567f.png)

步入进executeCall方法中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775191044477-cdda5309-83c8-4910-a103-07e995b0374e.png)

这里捕捉到异常的话会调用readObject方法，存在潜在攻击的可能性

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775191092732-b4de6de6-fdbf-4bf1-a6a6-70fbbac59a8f.png)

先看一下这个in是什么东西

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775191269121-e82cef8e-81cc-40cb-abb5-1c563f1de569.png)<font style="color:rgb(80, 80, 92);">不难理解，in 就是数据流里面的东西。这里获取异常的本意应该是在报错的时候把一整个信息都拿出来，这样会更清晰一点，但是这里就出问题了 ———— 如果一个注册中心返回一个恶意的对象，客户端进行反序列化，这就会导致漏洞。这里的漏洞相比于其他漏洞更为隐蔽。</font>

+ <font style="color:rgb(80, 80, 92);">也就是说，只要调用</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">invoke()</font>`<font style="color:rgb(80, 80, 92);">，就会导致漏洞。RMI 在设计之初就并未考虑到这个问题，导致客户端都是易受攻击的。</font>

<font style="color:rgb(80, 80, 92);">上述就是注册中心与客户端进行交互时会产生的攻击。</font>

<font style="color:rgb(80, 80, 92);">这一步的最后，客户端会获取到一个RemoteObj这个动态代理，其中包含一个Ref</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775191521788-f46666fd-860f-4559-916c-520b339c10d0.png)

#### 客户端请求服务端
这里就是客户端进行远程方法调用的逻辑，是存在漏洞的地方

<font style="color:rgb(80, 80, 92);">这里如果 Debug 有问题的话，可以先在 </font>`<font style="color:rgb(83, 83, 96);">RemoteObjectInvocationHandler</font>`<font style="color:rgb(80, 80, 92);"> 类下的 </font>`<font style="color:rgb(83, 83, 96);">invoke()</font>`<font style="color:rgb(80, 80, 92);"> 方法的 if 判断里面打个断点，这样才能走进去。调试开始</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775191651810-3a35fb35-4e0f-457e-bd48-9bd090e0507b.png)<font style="color:rgb(80, 80, 92);">步入到最后的invokeRemoteMethod方法中</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775191696506-6b16de45-dd4e-4c09-96a4-dc5ddd873083.png)<font style="color:rgb(80, 80, 92);">跟进到此处，</font>`<font style="color:rgb(83, 83, 96);">ref.invoke()</font>`<font style="color:rgb(80, 80, 92);">，这是一个重载的方法，跟进到重载的 </font>`<font style="color:rgb(83, 83, 96);">invoke()</font>`<font style="color:rgb(80, 80, 92);"> 方法里面。这个重载的 </font>`<font style="color:rgb(83, 83, 96);">invoke</font>`<font style="color:rgb(80, 80, 92);"> 方法作用是创建了一个连接，和之前也比较类似。我们可以看一下它具体的逻辑实现。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775191827346-866a3b41-f602-420e-a340-8d3ca1971790.png)

继续往下走，步入到循环中的marshalValue方法中，这个方法会将我们传入的参数Hello进行序列化

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775191928785-effdc2b3-6f6b-490f-bf9b-fa6874da610e.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775191956292-547cf8d1-adc8-4851-a8be-827cf65b0951.png)

<font style="color:rgb(80, 80, 92);">继续往前走，我们看到一个注释 </font>`<font style="color:rgb(83, 83, 96);">// unmarshal return</font>`<font style="color:rgb(80, 80, 92);">，后面接的是 </font>`<font style="color:rgb(83, 83, 96);">call.executeCall()</font>`<font style="color:rgb(80, 80, 92);">，之前我们也看到了这个方法，也就是说只要 RMI 处理网络请求，就一定会执行到这个方法，这里是存在危险的，原理上面已经代码跟过一遍了 ~</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775191992947-b0d1c18c-b3f5-4fb6-a374-591e14750804.png)

继续往下走，步入进unmarshalValue方法

<font style="color:rgb(80, 80, 92);">因为现在我们传进去的类型是 String，不符合上面的一系列类型，这里会进行反序列化的操作，把这个数据读回来，这里是存在入口类的攻击点的。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775192181582-1743ff22-50fd-456e-a4c4-35232f8272f9.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775192253014-28901496-0112-46f2-b4f2-654aa8734c99.png)

数据被重新读回来

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775192290822-599eafa2-2ca5-4c06-934e-f46bb7f174d3.png)

#### 小结
客户端的操作流程总共分为三步。先获取注册中心，再查找远程对象，查找远程对象会获取一个Ref，最后客户端发出请求与服务端建立连接，进行通信

存在攻击的点就是在获取远程对象的时候，会调用到call.executeCall()，里面抛出异常的时候会进行反序列化

### 注册中心处理请求
#### 调试分析
<font style="color:rgb(80, 80, 92);">先说说断点怎么打，因为客户端那里，我们操作的是 Stub，服务端这边操作的是 Skel。在有了 Skel 之后应当是存在 Target 里面的，所以我们的断点打到处理 Target 的地方。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775192804542-bdaa9f1f-d622-4efb-bd33-ee8e67364739.png)

先点Server的Debug，再去调试Client就可以了

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775192908074-41372f80-5921-45e1-a757-d5ce594f63f8.png)

继续往下走，看一下Target中封装了什么

Target中包含一个stub，stub中有个ref，这个ref对应的是注册中心的端口![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775192977977-bf5517d5-5dc2-4fee-8886-5f61b86f475c.png)

<font style="color:rgb(80, 80, 92);">再往下走 </font>`<font style="color:rgb(83, 83, 96);">final Dispatcher disp = target.getDispatcher();</font>`<font style="color:rgb(80, 80, 92);"> 是将 </font>`<font style="color:rgb(83, 83, 96);">skel</font>`<font style="color:rgb(80, 80, 92);"> 的值放到 disp 里面。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775193070321-3751340c-5e3d-40e4-ba50-b41cf21c2116.png)<font style="color:rgb(80, 80, 92);">继续往下走，它会调用 disp 的 dispatch 方法，我们跳进去看一下 </font>`<font style="color:rgb(83, 83, 96);">disp.dispatch()</font>`![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775193182597-f21559ed-565d-4dd8-b329-f391dddaa998.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775193195002-a44cab92-6863-48c2-9777-bbda2425e263.png)

<font style="color:rgb(80, 80, 92);">继续走，我们目前的 </font>`<font style="color:rgb(83, 83, 96);">skel</font>`<font style="color:rgb(80, 80, 92);"> 不为 null，会到 </font>`<font style="color:rgb(83, 83, 96);">oldDispatch()</font>`<font style="color:rgb(80, 80, 92);"> 这里，步入进去</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775193243614-a1c5122b-aa46-4fa3-bac8-5c0e32db8816.png)

<font style="color:rgb(80, 80, 92);">下面就是 </font>`<font style="color:rgb(83, 83, 96);">skel.dispatch()</font>`<font style="color:rgb(80, 80, 92);"> 的过程了，这里才是重点，这里就是很多师傅文章里面会提到的 </font>**<font style="color:rgb(80, 80, 92);">客户端打注册中心</font>**<font style="color:rgb(80, 80, 92);"> 的攻击方式。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775193750219-8c7e77af-7823-44c4-92a5-4a6c76ff8199.png)

步入进这个方法，分析一下这个源码

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775193862342-9a8a51ac-c2f6-4082-9cbf-d45dc159106d.png)<font style="color:rgb(80, 80, 92);">我们与注册中心进行交互可以使用如下几种方式：</font>

+ <font style="color:rgb(80, 80, 92);">list</font>
+ <font style="color:rgb(80, 80, 92);">bind</font>
+ <font style="color:rgb(80, 80, 92);">rebind</font>
+ <font style="color:rgb(80, 80, 92);">unbind</font>
+ <font style="color:rgb(80, 80, 92);">lookup</font>

<font style="color:rgb(80, 80, 92);">这几种方法位于</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">RegistryImpl_Skel#dispatch</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">中，也就是我们现在 dispatch 这个方法的地方。</font>

<font style="color:rgb(80, 80, 92);">如果存在对传入的对象调用</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">readObject</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">方法，则可以利用，</font>`<font style="color:rgb(83, 83, 96);">dispatch</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">里面对应关系如下：</font>

+ <font style="color:rgb(80, 80, 92);">0->bind</font>
+ <font style="color:rgb(80, 80, 92);">1->list</font>
+ <font style="color:rgb(80, 80, 92);">2->lookup</font>
+ <font style="color:rgb(80, 80, 92);">3->rebind</font>
+ <font style="color:rgb(80, 80, 92);">4->unbind</font>

<font style="color:rgb(80, 80, 92);">只要中间是有反序列化就是可以攻击的，而且我们是从客户端打到注册中心，这其实是黑客们最喜欢的攻击方式。我们来看一看谁可以攻击。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775193953387-daf9cb52-7c04-406b-89c6-be142e65e29f.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775193965079-23aab47f-67ef-4a6b-81f7-07d1c145589b.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775193976628-2fa36b49-4d01-43bb-9880-838260f7a38d.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775193987876-51721985-414c-48ab-8a5e-7c23732df75b.png)

除了list都是可以的

#### 小结
客户端发起请求，注册中心会对请求进行处理，也就是处理Target，进行Skel的生成与处理。

漏洞点在dispatch中，存在反序列化入口类，可以配合cc链来打

### 服务端处理请求
此处获取的Skel是动态代理$Proxy0这个类的，就是之前封装的三个Target的其中之一

在这两处打上断点

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775194369233-a1eea1d6-ca31-4929-914a-85d2f200c26b.png)

<font style="color:rgb(80, 80, 92);">也就是当前请求到的是服务端的 Target，我们开始调试。</font>

+ <font style="color:rgb(80, 80, 92);">调试这里有一点小坑，打完两个断点之后，我们得到的第一个 Target 中的 Stub 是RegistryImpl，并不是我们需要的Target</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775194673549-74733321-79b2-4d82-9e74-d22916433f8b.png)

#### <font style="color:rgb(80, 80, 92);">动态代理的stub</font>
在if处要按两下F9，直至有动态代理Proxy的stub为止![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775194783864-81ed5835-cb85-429c-accd-fee9789460b8.png)

之后我们进入到dispatch方法中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775194913861-22291cb0-25de-439f-9e7f-b1236139bcd3.png)

此处的skel为null，所以不会执行oldDispatch方法

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775194970999-9308ea1d-f2f4-40e5-9ca8-7f6912643d56.png)

继续往下走，这里获取到了Method，这个Method就是我们的sayHello方法

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775195051571-e99d6c22-594e-4f85-ac8e-11970aaac5e7.png)

继续往下走，到了unmarshalValue方法这里，这里我们之前说过，是一个存在漏洞的地方![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775195110408-bb57efae-3013-4bc7-bc24-57ec7ef3da5d.png)

步入进去![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775195165086-fc2a48c8-36bf-4daf-8956-2774c48a07a9.png)这里的步骤是和之前是一致的，，也就是我们将hello参数传递进去，序列化读进去，反序列化读出来

#### DGC的stub
这个stub就是之前说的处理垃圾信息的stub

重新开始调试，<font style="color:rgb(80, 80, 92);">在 </font>`<font style="color:rgb(83, 83, 96);">ObjectTable</font>`<font style="color:rgb(80, 80, 92);"> 类的 </font>`<font style="color:rgb(83, 83, 96);">putTarget()</font>`<font style="color:rgb(80, 80, 92);"> 方法里面下一个断点，去掉之前的断点</font>

<font style="color:rgb(80, 80, 92);">按F9直到Target中的stub是DGCImpl的即可</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775195519633-9dedf3fa-492c-4ced-a3d9-d83a96768d63.png)

接下来我们继续分析DGC的运行原理是什么

这里会将放到一个静态表中，这个静态表就是之前说过的，ObjectTable中封装了三个Target

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775195740062-65ccc50d-d38e-4121-9489-15a07de59b88.png)<font style="color:rgb(80, 80, 92);">这个 DGC 的 Target 挺奇妙的，是已经被封装到了 static 里面，我们去看 static 里面，发现它已经被封装进去了。</font>

<font style="color:rgb(80, 80, 92);">在DGC这个类在调用静态变量的时候，就好完成类的初始化</font>

<font style="color:rgb(80, 80, 92);">我们跟进到DGCImpl这个类中</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775195899587-23da41de-c9b4-4669-8e2b-16852f0c03d6.png)

发现里面有个静态代码块，作用是class initializer

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775195980681-838f39bf-ee92-4760-8491-b7fd2ef0c0b4.png)

我们在创建对象的地方打个断点，重新调试

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775196007057-99ddc995-2aad-47bf-9e4f-3b750e3012d7.png)



继续走到createProxy这里，这块和注册中心创建远程服务的特别像

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775196137724-a59d377e-fd4e-4ed7-a220-e8137488b1ce.png)

步入进去

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775196175440-88089af9-b3fe-490d-bed6-94b10c63bf33.png)

步入进createStub方法中

这里和注册中心创建远程服务一样，会尝试获取DGCImpl_Stub这个类

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775196243326-f66d0cb9-a0d1-4328-811a-8e55730b566f.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775196275179-38620197-e2b6-447e-8736-db53128d193c.png)<font style="color:rgb(80, 80, 92);">这一个 DGCImpl_Stub 的服务至此已经被创建完毕了，它也是类似于创建远程服务一样，但是它做的业务不一样。注册中心的远程服务是用于注册的，这个是用于内存回收的，且端口随机。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775196331421-cf7e7c51-6e11-471b-aba8-9bf9089c2ada.png)

继续往下走，`<font style="color:rgb(83, 83, 96);">setSkeleton()</font>`<font style="color:rgb(80, 80, 92);"> 这个过程就是在 disp 里面创建 </font>`<font style="color:rgb(83, 83, 96);">skel</font>`<font style="color:rgb(80, 80, 92);">，和之前是一样的。</font>我们重点观察DGC的Stub有漏洞的地方

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775196585315-4ff572ae-ff75-4695-be1b-73614401f78b.png)

<font style="color:rgb(80, 80, 92);">到 </font>`<font style="color:rgb(83, 83, 96);">DGCImpl_Stub</font>`<font style="color:rgb(80, 80, 92);"> 这个类下，它有两个方法，一个是 clean，另外一个是 dirty。clean 就是”强”清除内存，dirty 就是”弱”清除内存。</font>

<font style="color:rgb(80, 80, 92);">这里调用了 </font>`<font style="color:rgb(83, 83, 96);">readObject()</font>`<font style="color:rgb(80, 80, 92);"> 方法，存在反序列化的入口类。</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775196837345-4f62e990-fef6-405e-9da3-539c7b81889b.png)

统一在DGCImpl_Stub类下也存在反序列化漏洞

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775196893013-913b8b9c-732c-4a5c-9677-409756b7dcbc.png)

#### 小结
是自动创建的一个过程，用于清理内存。

<font style="color:rgb(80, 80, 92);">漏洞点在客户端与服务端都存在，存在于</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">Skel</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">与</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">Stub</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">当中。这也就是所谓的 JRMP 绕过</font>

## 总结
单独攻击RMI的意义不大，通常需要配合其他利用链。<font style="color:rgb(80, 80, 92);">RMI 多数的利用还是在后续的 fastjson，strust2 这种类型的攻击组合拳比较多</font>

<font style="color:rgb(80, 80, 92);"></font>

# <font style="color:rgb(80, 80, 92);">参考资料</font>
[Java反序列化之RMI专题01-RMI基础 | Drunkbaby’s Blog](https://drun1baby.top/2022/07/19/Java%E5%8F%8D%E5%BA%8F%E5%88%97%E5%8C%96%E4%B9%8BRMI%E4%B8%93%E9%A2%9801-RMI%E5%9F%BA%E7%A1%80/)
