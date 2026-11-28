---
title: "Tomcat架构分析"
slug: shxrbzghzy8pty5d
doc_id: 261207232
category: "运行时安全"
path: "运行时安全 / 内存马"
created: 2026-03-15 03:01
updated: 2026-04-13 11:59
words: 18816
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/shxrbzghzy8pty5d
---
# <font style="color:rgb(89, 97, 114);">环境准备</font>
## 部署Tomcat项目
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773551405381-08a9ba6d-5e58-44bb-a328-1b44d7bab743.png)

**Tomcat配置**

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773551547426-44e69801-d1cd-47d1-84ab-76b52e1d1324.png)

**目录结构**

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773551565238-fd92deda-734d-4393-bb42-c5b6e878adc9.png)

[IDEA部署Tomcat(超详细)_idea tomcat-CSDN博客](https://blog.csdn.net/m0_51545690/article/details/123077550?ops_request_misc=elastic_search_misc&request_id=db7ee7047415aec6565733f259539f44&biz_id=0&utm_medium=distribute.pc_search_result.none-task-blog-2~all~top_positive~default-1-123077550-null-null.142^v102^pc_search_result_base3&utm_term=idea%E9%83%A8%E7%BD%B2tomcat%E9%A1%B9%E7%9B%AE&spm=1018.2226.3001.4187)

## 源码导入
下载源码和二进制包

[Apache Tomcat® - Apache Tomcat 9 Software Downloads](https://tomcat.apache.org/download-90.cgi)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773554186298-b857c63b-97c7-4df2-8c1a-6491032592d7.png)

解压源码到项目目录中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773554370397-ba41a818-097f-4327-9d3b-25c58b7e7761.png)

**添加二进制jar包**

选中下载好的二进制包中的lib目录

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773554513005-e6c72edb-d4d3-4fe2-88b1-6f47919abc4e.png)



# Java Web三大件
在学习Tomcat 内存马的时候，我们需要了解什么是Java Web三大件，也就是Servlet， Filter， Listener

## Servlet
<font style="color:rgb(80, 80, 92);">Java Servlet 是运行在 Web 服务器或应用服务器上的程序，它是作为来自 Web 浏览器或其他 HTTP 客户端的请求和 HTTP 服务器上的数据库或应用程序之间的中间层。</font>

### <font style="color:rgb(80, 80, 92);">请求处理流程</font>
<font style="color:rgb(80, 80, 92);">客户端发起一个 http 请求，比如 get 类型。</font>

<font style="color:rgb(80, 80, 92);">Servlet 容器接收到请求，根据请求信息，封装成 HttpServletRequest 和HttpServletResponse 对象。这步也就是我们的传参。</font>

<font style="color:rgb(80, 80, 92);">Servlet容器调用 HttpServlet 的 init() 方法，init 方法只在第一次请求的时候被调用。</font>

<font style="color:rgb(80, 80, 92);">Servlet 容器调用 service() 方法。</font>

<font style="color:rgb(80, 80, 92);">service() 方法根据请求类型，这里是get类型，分别调用doGet或者doPost方法，这里调用doGet方法。</font>

<font style="color:rgb(80, 80, 92);">doXXX 方法中是我们自己写的业务逻辑。</font>

<font style="color:rgb(80, 80, 92);">业务逻辑处理完成之后，返回给 Servlet 容器，然后容器将结果返回给客户端。</font>

<font style="color:rgb(80, 80, 92);">容器关闭时候，会调用 destory 方法。</font>

```java
package tomcat.test;

import javax.servlet.*;
import javax.servlet.annotation.WebServlet;
import java.io.IOException;

@WebServlet("/servlet")
public class ServletTest implements Servlet {
    @Override
    public void init(ServletConfig servletConfig) throws ServletException {
        System.out.println("servlet init");
    }

    @Override
    public ServletConfig getServletConfig() {
        return null;
    }

    @Override
    public void service(ServletRequest servletRequest, ServletResponse servletResponse) throws ServletException, IOException {

    }

    @Override
    public String getServletInfo() {
        return "";
    }

    @Override
    public void destroy() {

    }
}

```

### 生命周期
<font style="color:rgb(80, 80, 92);">1）服务器启动时 (web.xml 中配置 load-on-startup=1，默认为 0)或者第一次请求该 servlet 时，就会初始化一个 Servlet 对象，也就是会执行初始化方法 init(ServletConfig conf)。</font>

<font style="color:rgb(80, 80, 92);">2）servlet 对象去处理所有客户端请求，在 service(ServletRequest req，ServletResponse res) 方法中执行</font>

<font style="color:rgb(80, 80, 92);">3）服务器关闭时，销毁这个 servlet 对象，执行 destroy() 方法。</font>

<font style="color:rgb(80, 80, 92);">4）由 JVM 进行垃圾回收。</font>



## Filter
<font style="color:rgb(80, 80, 92);">filter 也称之为过滤器，是对 Servlet 技术的一个强补充，其主要功能是在 HttpServletRequest 到达 Servlet 之前，拦截客户的 HttpServletRequest ，根据需要检查 HttpServletRequest，也可以修改 HttpServletRequest 头和数据；在 HttpServletResponse 到达客户端之前，拦截 HttpServletResponse ，根据需要检查 HttpServletResponse，也可以修改 HttpServletResponse 头和数据。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1774401567363-ab6faa5c-a9bb-4d03-b48e-fd1163c86bd8.png)

如果我们能在Filter链头添加一个自定义的Filter，并写入恶意代码，那么我们的Filter就会最先执行，从而达到内存马的效果



### 基本原理
<font style="color:rgb(80, 80, 92);">1、Filter 程序是一个实现了特殊接口的 Java 类，与 Servlet 类似，也是由 Servlet 容器进行调用和执行的。</font>

<font style="color:rgb(80, 80, 92);">2、当在 web.xml 注册了一个 Filter 来对某个 Servlet 程序进行拦截处理时，它可以决定是否将请求继续传递给 Servlet 程序，以及对请求和响应消息是否进行修改。</font>

<font style="color:rgb(80, 80, 92);">3、当 Servlet 容器开始调用某个 Servlet 程序时，如果发现已经注册了一个 Filter 程序来对该 Servlet 进行拦截，那么容器不再直接调用 Servlet 的 service 方法，而是调用 Filter 的 doFilter 方法，再由 doFilter 方法决定是否去激活 service 方法。</font>

<font style="color:rgb(80, 80, 92);">4、但在 Filter.doFilter 方法中不能直接调用 Servlet 的 service 方法，而是调用 FilterChain.doFilter 方法来激活目标 Servlet 的 service 方法，FilterChain 对象时通过 Filter.doFilter 方法的参数传递进来的。</font>

<font style="color:rgb(80, 80, 92);">5、只要在 Filter.doFilter 方法中调用 FilterChain.doFilter 方法的语句前后增加某些程序代码，这样就可以在 Servlet 进行响应前后实现某些特殊功能。</font>

<font style="color:rgb(80, 80, 92);">6、如果在 Filter.doFilter 方法中没有调用 FilterChain.doFilter 方法，则目标 Servlet 的 service 方法不会被执行，这样通过 Filter 就可以阻止某些非法的访问请求。</font>



### 生命周期
<font style="color:rgb(80, 80, 92);">与 servlet 一样，Filter 的创建和销毁也由 Web 容器负责。Web 应用程序启动时，Web 服务器将创建 Filter 的实例对象，并调用其 init() 方法，读取 web.xml 配置，完成对象的初始化功能，从而为后续的用户请求作好拦截的准备工作（filter 对象只会创建一次，init 方法也只会执行一次）。开发人员通过init方法的参数，可获得代表当前filter配置信息的FilterConfig对象。 Filter 对象创建后会驻留在内存，当 Web 应用移除或服务器停止时才销毁。在 Web 容器卸载 Filter 对象之前被调用。该方法在 Filter 的生命周期中仅执行一次。在这个方法中，可以释放过滤器使用的资源。</font>

```java
<!DOCTYPE web-app PUBLIC
 "-//Sun Microsystems, Inc.//DTD Web Application 2.3//EN"
 "http://java.sun.com/dtd/web-app_2_3.dtd" >

<web-app>
  <display-name>Archetype Created Web Application</display-name>

  <filter>
    <filter-name>filterTest</filter-name>
    <filter-class>tomcat.test.FilterTest</filter-class>
  </filter>

  <filter-mapping>
    <filter-name>filterTest</filter-name>
    <url-pattern>/servlet</url-pattern>
  </filter-mapping>

</web-app>
```

```java
package tomcat.test;

import javax.servlet.*;
import java.io.IOException;

public class FilterTest implements Filter {
    @Override
    public void init(FilterConfig filterConfig) throws ServletException {
        System.out.println("filter init");
    }

    @Override
    public void doFilter(ServletRequest servletRequest, ServletResponse servletResponse, FilterChain filterChain) throws IOException, ServletException {
        System.out.println("start doFilter");
        filterChain.doFilter(servletRequest, servletResponse);
        System.out.println("end doFilter");
    }

    @Override
    public void destroy() {
        System.out.println("filter destroy");
    }
}

```



## Listener
<font style="color:rgb(80, 80, 92);">Java Web 开发中的监听器（Listener）就是 Application、Session 和 Request 三大对象创建、销毁或者往其中添加、修改、删除属性时自动执行代码的功能组件。</font>

<font style="color:rgb(80, 80, 92);">ServletContextListener：对Servlet上下文的创建和销毁进行监听； ServletContextAttributeListener：监听 Servlet 上下文属性的添加、删除和替换；</font>

<font style="color:rgb(80, 80, 92);">HttpSessionListener：对 Session 的创建和销毁进行监听。Session 的销毁有两种情况，一个中 Session 超时，还有一种是通过调用 Session 对象的 invalidate() 方法使 session 失效。</font>

<font style="color:rgb(80, 80, 92);">HttpSessionAttributeListener：对 Session 对象中属性的添加、删除和替换进行监听；</font>

<font style="color:rgb(80, 80, 92);">ServletRequestListener：对请求对象的初始化和销毁进行监听； ServletRequestAttributeListener：对请求对象属性的添加、删除和替换进行监听。</font>





# <font style="color:rgb(89, 97, 114);">架构分析</font>
<font style="color:rgb(89, 97, 114);">需要了解基于tomcat内存马实现还得去分析tomcat的一些处理机制以及结构。而在Tomcat中的内存马并不能和Weblogic的内存马实现通用，因为结构上就不一样。</font>

<font style="color:rgb(89, 97, 114);">下面对tomcat的体系结构与执行流程进行一系列的探究，下面来看张tomcat的架构图</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773543768353-1033f64c-8230-42da-a369-49c11dfe3558.png)

<font style="color:rgb(0, 0, 0);">从上图中可以看出 Tomcat 的心脏是两个组件：Connector 和 Container，关于这两个组件将在后面详细介绍。Connector 组件是可以被替换，这样可以提供给服务器设计者更多的选择，因为这个组件是如此重要，不仅跟服务器的设计的本身，而且和不同的应用场景也十分相关，所以一个 Container 可以选择对应多个 Connector。多个 Connector 和一个 Container 就形成了一个 Service，Service 的概念大家都很熟悉了，有了 Service 就可以对外提供服务了，但是 Service 还要一个生存的环境，必须要有人能够给她生命、掌握其生死大权，那就非 Server 莫属了。所以整个 Tomcat 的生命周期由 Server 控制。</font>

![](https://cdn.nlark.com/yuque/0/2026/jpeg/56615711/1773554987072-c0cddcb1-8028-47d1-bbf2-966c0d168843.jpeg)

+ **<font style="color:rgb(89, 97, 114);">Server：</font>**

> <font style="color:rgb(89, 97, 114);">Server，即指的WEB服务器,一个Server包括多个Service。		</font>
>

+ **<font style="color:rgb(89, 97, 114);">Service：</font>**

> <font style="color:rgb(89, 97, 114);">Service的作用是在</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Connector</font>`<font style="color:rgb(89, 97, 114);">和</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Engine</font>`<font style="color:rgb(89, 97, 114);">外面包了一层（可看上图），把它们组装在一起，对外提供服务。一个</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Service</font>`<font style="color:rgb(89, 97, 114);">可以包含多个</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Connector</font>`<font style="color:rgb(89, 97, 114);">，但是只能包含一个Container，其中</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Connector</font>`<font style="color:rgb(89, 97, 114);">的作用是从客户端接收请求，Container的作用是处理接收进来的请求。后面再来细节分析Service。</font>
>

+ **<font style="color:rgb(89, 97, 114);">Connector：</font>**

> <font style="color:rgb(89, 97, 114);">Tomcat有两个典型的</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Connector</font>`<font style="color:rgb(89, 97, 114);">，一个直接侦听来自browser的http请求，一个侦听来自其它WebServer的请求</font>
>
> <font style="color:rgb(89, 97, 114);">Coyote Http/1.1 Connector 在端口8080处侦听来自客户browser的http请求  
</font><font style="color:rgb(89, 97, 114);">Coyote JK2 Connector 在端口8009处侦听来自其它WebServer(Apache)的servlet/jsp代理请求。</font>
>

+ **<font style="color:rgb(89, 97, 114);">Engine：</font>**

> <font style="color:rgb(89, 97, 114);">Engine下可以配置多个虚拟主机（Host），每个虚拟主机都有一个域名，当</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Engine</font>`<font style="color:rgb(89, 97, 114);">获得一个请求时，它把该请求匹配到某个</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Host</font>`<font style="color:rgb(89, 97, 114);">上，然后把该请求交给该</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Host</font>`<font style="color:rgb(89, 97, 114);">来处理，</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Engine</font>`<font style="color:rgb(89, 97, 114);">有一个默认虚拟主机，当请求无法匹配到任何一个</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Host</font>`<font style="color:rgb(89, 97, 114);">上的时候，将交给该默认Host来处理。</font>
>

+ **<font style="color:rgb(89, 97, 114);">Host：</font>**

> <font style="color:rgb(89, 97, 114);">代表一个虚拟主机，每个虚拟主机和某个网络域名Domain Name相匹配  
</font><font style="color:rgb(89, 97, 114);">每个虚拟主机下都可以部署(deploy)一个或者多个Web App，每个Web App对应于一个Context，有一个Context path，当Host获得一个请求时，将把该请求匹配到某个Context上，然后把该请求交给该Context来处理。匹配的方法是“最长匹配”，所以一个path==""的Context将成为该Host的默认Context，所有无法和其它Context的路径名匹配的请求都将最终和该默认Context匹配。</font>
>

+ **<font style="color:rgb(89, 97, 114);">Context：</font>**

> <font style="color:rgb(89, 97, 114);">一个Context对应于一个Web Application，一个</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">WebApplication</font>`<font style="color:rgb(89, 97, 114);">由一个或者多个Servlet组成  
</font><font style="color:rgb(89, 97, 114);">Context在创建的时候将根据配置文件</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">$CATALINA_HOME/conf/web.xml</font>`<font style="color:rgb(89, 97, 114);">和</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">$WEBAPP_HOME/WEB-INF/web.xml</font>`<font style="color:rgb(89, 97, 114);">载入Servlet类，当Context获得请求时，将在自己的映射表(mapping table)中寻找相匹配的Servlet类。如果找到，则执行该类，获得请求的回应，并返回。</font>
>

**<font style="color:rgb(89, 97, 114);">下面来看详细说明：</font>**

## <font style="color:rgb(89, 97, 114);">Connector</font>
<font style="color:rgb(89, 97, 114);">Connector 连接器面向底层数据传输，主要完成以下核心功能：</font>

> <font style="color:rgb(89, 97, 114);">        处理 socket 通信，按照应用层协议解析处理数据，将网络数据封装成底层 Request/Response 对象</font>
>
> <font style="color:rgb(89, 97, 114);">        将底层 Request/Response 对象转换为 Servlet 容器能处理的标准 ServletRequest/ServletResponse，并将其投进 Container 容器进行处理</font>
>

<font style="color:rgb(89, 97, 114);">    为了实现以上功能，Tomcat 将 Connector 连接器分为两个组件，分别是 </font>**<font style="color:rgb(89, 97, 114);">ProtocolHandler</font>**<font style="color:rgb(89, 97, 114);"> 和 </font>**<font style="color:rgb(89, 97, 114);">Adapter</font>**<font style="color:rgb(89, 97, 114);">。其中 ProtocolHandler 又是由 EndPoint 和 Processor 组成。从一个请求的处理流程来看，Endpoint 负责提供请求字节流给 Processor，Processor 负责转换 Tomcat 定义的 Request 对象给 Adapter，Adapter 负责提供标准的 ServletRequest 对象给 Servlet 容器</font>

<font style="color:rgb(89, 97, 114);"></font>

<font style="color:rgb(89, 97, 114);">连接器 Connector 的重要属性如下，可以看到其构造方法中会使用反射创建 ProtocolHandler 协议处理器，默认的协议处理器为 Http11NioProtocol</font>

> <font style="color:rgb(89, 97, 114);">        protocolHandler: 协议处理器实例，负责处理底层网络数据</font>
>
> <font style="color:rgb(89, 97, 114);">        adapter: 适配器，会在连接器 Connector 初始化时创建</font>
>

```plain
Engine：最顶层容器组件，其下可以包含多个 Host。
Host：一个 Host 代表一个虚拟主机，其下可以包含多个 Context。
Context：一个 Context 代表一个 Web 应用，其下可以包含多个 Wrapper。
Wrapper：一个 Wrapper 代表一个 Servlet。
```

```plain
    /**
     * Defaults to using HTTP/1.1 NIO implementation.
     */
    public Connector() {
        this("HTTP/1.1");
    }


    public Connector(String protocol) {
        boolean apr = AprStatus.getUseAprConnector() && AprStatus.isInstanceCreated() &&
                AprLifecycleListener.isAprAvailable();
        ProtocolHandler p = null;
        try {
            p = ProtocolHandler.create(protocol, apr);
        } catch (Exception e) {
            log.error(sm.getString("coyoteConnector.protocolHandlerInstantiationFailed"), e);
        }
        if (p != null) {
            protocolHandler = p;
            protocolHandlerClassName = protocolHandler.getClass().getName();
        } else {
            protocolHandler = null;
            protocolHandlerClassName = protocol;
        }
        // Default for Connector depends on this system property
        setThrowOnFailure(Boolean.getBoolean("org.apache.catalina.startup.EXIT_ON_INIT_FAILURE"));
    }


    public Connector(ProtocolHandler protocolHandler) {
        protocolHandlerClassName = protocolHandler.getClass().getName();
        this.protocolHandler = protocolHandler;
        // Default for Connector depends on this system property
        setThrowOnFailure(Boolean.getBoolean("org.apache.catalina.startup.EXIT_ON_INIT_FAILURE"));
    }
```

### <font style="color:rgb(89, 97, 114);">ProtocolHandler</font>[<font style="color:rgb(45, 140, 240);">#</font>](https://www.cnblogs.com/nice0e3/p/14622879.html#protocolhandler)
<font style="color:rgb(89, 97, 114);">在</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Connector</font>`<font style="color:rgb(89, 97, 114);">中，包含了多个组件，</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Connector</font>`<font style="color:rgb(89, 97, 114);">使用</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">ProtocolHandler</font>`<font style="color:rgb(89, 97, 114);">处理器来处理请求。不同的</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">ProtocolHandler</font>`<font style="color:rgb(89, 97, 114);">代表不同连接类型。</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">ProtocolHandler</font>`<font style="color:rgb(89, 97, 114);">处理器可以用看作是</font>**<font style="color:rgb(89, 97, 114);">协议处理统筹者</font>**<font style="color:rgb(89, 97, 114);">，通过管理其他工作组件实现对请求的处理。</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">ProtocolHandler</font>`<font style="color:rgb(89, 97, 114);">包含了三个非常重要的组件,这三个组件分别是：</font>

```plain
- Endpoint: 负责接受，处理socket网络连接
- Processor： 负责将从Endpoint接受的socket连接根据协议类型封装成request
- Adapter:负责将封装好的Request交给Container进行处理,解析为可供Container调用的继承了		      ServletRequest接口、ServletResponse接口的对象。
```

<font style="color:rgb(89, 97, 114);">请求经Connector处理完毕后，传递给Container进行处理。</font>

### <font style="color:rgb(89, 97, 114);">Container</font>[<font style="color:rgb(45, 140, 240);">#</font>](https://www.cnblogs.com/nice0e3/p/14622879.html#container)
<font style="color:rgb(89, 97, 114);">Container容器则是负责封装和管理Servlet 处理用户的servlet请求，并返回对象给web用户的模块。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773543768425-6d9da671-4023-4470-8cf1-f54f372014f5.png)

<font style="color:rgb(89, 97, 114);">Container 处理请求，内部是使用</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Pipeline-Value</font>`<font style="color:rgb(89, 97, 114);">管道来处理的，每个</font><font style="color:rgb(89, 97, 114);"> </font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Pipeline</font>`<font style="color:rgb(89, 97, 114);"> </font><font style="color:rgb(89, 97, 114);">都有特定的</font><font style="color:rgb(89, 97, 114);"> </font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Value（BaseValue）</font>`<font style="color:rgb(89, 97, 114);">，</font>**<font style="color:rgb(89, 97, 114);">BaseValue 会在最后执行</font>**<font style="color:rgb(89, 97, 114);">。上层容器的</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">BaseValue</font>`<font style="color:rgb(89, 97, 114);"> </font><font style="color:rgb(89, 97, 114);">会调用下层容器的管道，</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">FilterChain</font>`<font style="color:rgb(89, 97, 114);"> </font><font style="color:rgb(89, 97, 114);">其实就是这种模式，</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">FilterChain</font>`<font style="color:rgb(89, 97, 114);">相当于</font><font style="color:rgb(89, 97, 114);"> </font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">Pipeline</font>`<font style="color:rgb(89, 97, 114);">，每个 Filter 相当于一个 Value。4 个容器的</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">BaseValve</font>`<font style="color:rgb(89, 97, 114);"> </font><font style="color:rgb(89, 97, 114);">分别是</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">StandardEngineValve</font>`<font style="color:rgb(89, 97, 114);">、</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">StandardHostValve</font>`<font style="color:rgb(89, 97, 114);"> </font><font style="color:rgb(89, 97, 114);">、</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">StandardContextValve 和StandardWrapperValve</font>`<font style="color:rgb(89, 97, 114);">。每个Pipeline 都有特定的Value ，而且是在管道的最后一个执行，这个Valve 叫</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">BaseValve</font>`<font style="color:rgb(89, 97, 114);">，</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">BaseValve</font>`<font style="color:rgb(89, 97, 114);"> </font><font style="color:rgb(89, 97, 114);">是不可删除的。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773543768552-1ec7ec80-2928-4af2-a933-5230469889e7.png)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773568624047-3c4a00c9-e8d5-48bb-a4ce-d939103547b2.png)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773543768902-109993e6-4f72-4e37-9da3-7bcef726ac50.png)

<font style="color:rgb(89, 97, 114);">这三张图其实就很好的解释了他的一个执行流程，看到最后一张图，在</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">wrapper-Pipline</font>`<font style="color:rgb(89, 97, 114);">执行完成后会去创建一个</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">FilterChain</font>`<font style="color:rgb(89, 97, 114);">对象也就是我们的过滤链。这里来解释一下过滤链。</font>

### <font style="color:rgb(89, 97, 114);">过滤链</font>
**<font style="color:rgb(89, 97, 114);">过滤链</font>**<font style="color:rgb(89, 97, 114);">：在一个 Web 应用程序中可以注册多个 Filter 程序，每个 Filter 程序都可以针对某一个 URL 进行拦截。如果多个 Filter 程序都对同一个 URL 进行拦截，那么这些 Filter 就会组成一个Filter 链（也称  
</font><font style="color:rgb(89, 97, 114);">过滤器链）。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773543768917-370456aa-9e91-4d30-a7db-59a2ff313073.png)

<font style="color:rgb(89, 97, 114);">如果做过Java web开发的话，不难发现在配置Filter 的时候，假设执行完了就会来到下一个Filter 里面，如果都</font>`<font style="color:rgb(89, 97, 114);background-color:rgb(241, 243, 244) !important;">FilterChain.doFilter</font>`<font style="color:rgb(89, 97, 114);">进行放行的话，那么这时候才会执行servlet内容。原理如上。</font>

<font style="color:rgb(89, 97, 114);">整体的执行流程，如下图：</font>



![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773543769117-147b1af3-47e1-4e41-a21f-d838d2fa8bdd.png)

```java
Server :
- Service 
-- Connector: 客户端接收请求
--- ProtocolHandler: 管理其他工作组件实现对请求的处理
---- Endpoint: 负责接受，处理socket网络连接
---- Processor: 负责将从Endpoint接受的socket连接根据协议类型封装成request
---- Adapter: 负责将封装好的Request交给Container进行处理,解析为可供Container调用的继承了		      ServletRequest接口、ServletResponse接口的对象。
--- Container: 负责封装和管理Servlet 处理用户的servlet请求，并返回对象给web用户的模块
-- Engine:处理接收进来的请求
--- Host: 虚拟主机
--- Host: 虚拟主机
--- Host: 虚拟主机
--- Context: 相当于一个web应用
--- Context：相当于一个web应用
--- Context：相当于一个web应用
```



# 问题思考
+ 如何理解Tomcat是一个Servlet容器
