---
title: "路由规则分析"
slug: yvyregvimzvr1c84
doc_id: 281648015
category: "代码审计"
path: "代码审计 / 开源项目审计 / JEECG"
created: 2026-08-17 05:32
updated: 2026-08-17 05:39
words: 8605
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/yvyregvimzvr1c84
---
# 0x01 前言
```plain
在正式代码审计之前,我们必须先了解准备审计的这个项目的WEB接口路由是如何构造的
因为审计的大部分时间都是在和WEB接口路由打交道,毕竟外部可访问的东西,才是我们可控的
```

# 0x02 确定WEB框架的思路
## 0x02.1 思路一 - 查看官方文档介绍
```plain
这种方式适合开源代码,一般都是会在开发文档的开头介绍清楚
比如: http://idoc.jeecg.com/1275919
```

```plain
通过下面这段话基本可以确定,WEB接口路由就是SpringMVC+JSP这种模式
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675097967817-809652fb-b619-4304-95d5-d0a66162e4f5.png)

## 0x02.2 思路二 - 通过源代码确定
```plain
访问: ./jeecg/pom.xml
发现里面有引入了spring-webmvc这个包
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675098580105-fc80bdb4-70ef-4517-99c4-b53403741e89.png)

```plain
在访问: ./jeecg/src/main/webapp/WEB-INF/web.xml
发现: <servlet-class>org.springframework.web.servlet.DispatcherServlet</servlet-class>

```

```plain
额外知识学习:
SpringMVC框架,普通情况下先查找一下web.xml,找到SpringMVC的配置文件

它在web.xml中的一般的基础配置如下:
<servlet>
    <servlet-name>ServletTestSpringMVC</servlet-name>
    <servlet-class>org.springframework.web.servlet.DispatcherServlet</servlet-class>
    <init-param>
        <param-name>contextConfigLocation</param-name>
        <param-value>classpath:[xxx].xml</param-value>
    </init-param>
    <load-on-startup>1</load-on-startup>
</servlet>
<servlet-mapping>
    <servlet-name>ServletTestSpringMVC</servlet-name>
    <url-pattern>/</url-pattern>
</servlet-mapping>
其中<param-value>classpath:[xxx].xml</param-value>
这个<param-value>标签里面的值是SpringMVC的配置文件
根据程序员的约定俗成一般名字叫: springmvc.xml/spring-mvc.xml

注意:
依照规范,当没有显式配置contextConfigLocation时
程序会自动寻找“/WEB-INF/<servlet-name>-servlet.xml”,作为配置文件
比如上面的<servlet-name>的值为,ServletTestSpringMVC,所以当没有显式配置时
程序会自动找到“/WEB-INF/ServletTestSpringMVC-servlet.xml”配置文件
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675098616939-9079ba1c-6697-4a36-923c-e74686e16d38.png)

```plain
两者结合起来确定WEB接口路由就是SpringMVC+JSP这种模式
```

## 0x02.3 思路三 - 通过访问站点确定
```plain
这个方法在有站点可以访问的情况下会比较快速与舒服,只需要搜索即可确定WEB接口路由与对应WEB框架
```

```plain
比如如下,抓取个登录接口的请求包,然后通过源码反推路由,在通过搜索引擎确定对应WEB框架
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675099227188-51766c40-8a6e-4967-b9ca-6cf61ce790b2.png)

```plain
http://192.168.31.32:8088/jeecg_war/loginController.do?checkuser
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675099276977-6d45b356-e914-41f4-a9e4-1cf7abd3734e.png)

```plain
通过IDEA搜索功能搜索: loginController关键字
对应文件: ./jeecg/src/main/java/org/jeecgframework/web/system/controller/core/LoginController.java
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675099618660-a22781c2-5bad-4d66-a70d-68049e8cee0b.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675099729513-2da15001-7e05-4893-ad1f-73af23437ca1.png)

```plain
通过IDEA搜索功能搜索: checkuser关键字
对应文件: ./jeecg/src/main/java/org/jeecgframework/web/system/controller/core/LoginController.java
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675099902160-78417935-19d3-44a7-b369-ec88ccb9239c.png)

```plain
提取关键词去搜索引擎搜索:
@Controller
@RequestMapping

可以确定是SpringMVC特有的
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675100072748-2ccbecab-d22c-475b-a1dd-0fb852d006e6.png)

```plain
最终结合起来就确定了,WEB接口路由就是SpringMVC+JSP这种模式
```

# 0x03 构造路由的思路
```plain
现在我们知道了该项目的WEB框架,就可以考虑构造学习路由了
```

```plain
打开: ./jeecg/src/main/webapp/WEB-INF/web.xml
这里web.xml明确规定了只有“*.do”或是“/rest/*”结尾的
才会被SpringMVC的前端调度器拦截,然后根据路由,进入到具体的控制器方法
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675099512342-c4fa50ec-a9be-4e8c-a714-e803798baec1.png)

```java
// 这里路由的构造需要注意一个小问题
// 根据类方法的“@RequestMapping”设置的不同,我们的路由构造也要不同,但是总的就分成两种就是了

// 假设有如下类:
// 记住这样构造就行
// 方法一构造的路由: http://127.0.0.1:8088/jeecg_war/AbController.do?c
// 方法二构造的路由: http://127.0.0.1:8088/jeecg_war/AbController/d.do
// 方法三构造的路由: http://127.0.0.1:8088/jeecg_war/AbController/e.do
@Controller
@RequestMapping("/AbController")
public class AbController {
    // 方法一
    @RequestMapping(params = "c")
    @ResponseBody
    public String c() {
        return "ccc";
    }

    // 方法二
    @RequestMapping("/d")
    @ResponseBody
    public String d() {
        return "ddd";
    }

    // 方法三
    @RequestMapping(value = {"e"})
    @ResponseBody
    public String e() {
        return "eee";
    }
}
```



```plain
如果对于这个路由构造还是不理解的可以访问如下文章,进行学习
路径: Java安全慢游记->Java Web基础->Spring MVC->Spring MVC Request(请求)->Spring MVC @Controller和@RequestMapping注解
链接: https://www.yuque.com/pmiaowu/gpy1q8/km8d0i
```



```plain
比如下面这个实际例子:
源码路径: ./jeecg/src/main/java/com/jeecg/demo/controller/JeecgDemoExcelController.java
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675160317619-413eac45-1fd6-43cb-adda-8f1be0f62611.png)

```plain
注意: 要登录以后才能正常访问
方法一构造的路由: http://127.0.0.1:8088/jeecg_war/jeecgDemoExcelController.do?upload
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675160633943-d9daea2b-7dd5-4822-9f53-cb2ffe00ecf6.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675160658380-80412674-188c-4173-84fc-5a344bb1053d.png)

```plain
注意: 要登录以后才能正常访问
方法二构造的路由: http://127.0.0.1:8088/jeecg_war/jeecgDemoExcelController/ftl2word.do
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675160679243-3e820748-62ea-4010-a533-68765b2ffb05.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675160722268-d9c72646-d61a-48c7-861a-81fbd8fb0fb1.png)

# 0x04 解决-jar包内容搜索问题
## 0x04.1 概述
```plain
问题描述:
在日常代码审计的时候,如果一个源码它的部分业务是封装成一个jar包的
那么如果我们想通过编辑器(如:IDEA)去搜索jar包里面的代码内容是不行的
因为编辑器(如:IDEA)最多只能搜索到jar包的类名与方法名
此时就容易漏掉jar包里面的这部分路由,这个时候就可以使用该方法解决这个问题

解决思路:
把需要审计的jar包批量反编译然后导出到一个文件夹中,接着在通过关键字搜索这样就不会漏掉
```

## 0x04.2 获取项目jar包
### 0x04.2.1 思路一(推荐)
```plain
注意: 本地测试的话,第一次需要启动项目完成部署,如果源码是从线上环境拉下来的那就不需要

这种就是在实战中常见的了,实战中项目都是部署在apache-tomcat中的
一般在“./apache-tomcat-*/webapps/项目名/WEB-INF/lib”里面可以见到所有的jar包

比如下图路径: ./apache-tomcat-9.0.48/webapps/jeecg_war/WEB-INF/lib
把jeecg-*.jar,全部复制出来,等一下要用到

正常情况下把本项目的jar包反编译出来就行,这样比较快,不耗时间
如果怕遗漏的那就把jar包全部反编译出来也可以,但是这样反编译会很慢,非常耗时间
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675236751945-1ee1e159-b602-417a-9385-2696382bfc39.png)

### 0x04.2.2 思路二(推荐)
```plain
注意: 本地测试的话,第一次需要启动项目完成部署,如果源码是从线上环境拉下来的那就不需要

这种就是在实战中常见的了,实战中项目都是部署在apache-tomcat中的
一般在“./apache-tomcat-*/webapps/项目名/WEB-INF/lib”里面可以见到所有的jar包
```

![](https://cdn.nlark.com/yuque/0/2024/png/297422/1724809248146-9926d284-cc26-48d7-ba5c-11fa4794f74c.png)![](https://cdn.nlark.com/yuque/0/2024/png/297422/1724752114238-cd9717d9-5b16-4af9-ba4b-12d947a24ff2.png)

```plain
在进行分析后,发现以“package com.jeecg”开头的路径包含业务代码,因此只需提取符合条件的jar包
执行如下命令搜索出所有带了业务代码的jar包,然后反编译这些jar包即可: 
命令: cd ./apache-tomcat-9.0.48/webapps/jeecg_war/
命令: find ./ -name "*.jar" -exec grep -l "com.jeecg" {} \;
```

![](https://cdn.nlark.com/yuque/0/2024/png/297422/1724755166620-e54cf5af-2aa0-4e49-8453-3056e65f92fe.png)

### 0x04.2.3 思路三
```plain
这个方法适合开源项目的源码,有pom.xml,可以正常下载依赖,并且启动项目的那种

注意: 本地测试的话,第一次需要启动项目完成部署

JEECG项目在使用IDEA本地启动时会在项目的根目录上生成一个target目录
一般在“./target/项目名/WEB-INF/lib”里面可以见到所有的jar包

比如下图路径: ./jeecg/target/jeecg/WEB-INF/lib
把jeecg-*.jar,全部复制出来,等一下要用到

正常情况下把本项目的jar包反编译出来就行,这样比较快,不耗时间
如果怕遗漏的那就把jar包全部反编译出来也可以,但是这样反编译会很慢,非常耗时间
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675235235323-b3db9f12-cd2c-4040-bee3-28a6b7019360.png)

### 0x04.2.4 思路四
```plain
这个方法适合开源项目的源码,有pom.xml,可以正常下载依赖,并且启动项目的那种

通过IDEA里面的Libraries(外部库)查找要导出的jar包的绝对路径然后一个一个收集起来

个人不推荐,因为要一个个找绝对路径,然后复制出来很是麻烦
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675240171810-847a39d8-54d1-43bc-a040-28abf6cc6205.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675240426748-adfadbf0-165a-4eb4-a355-0228de6620e9.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675240628544-3721ee97-e7f9-4def-8f6d-62c7c04d6513.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675241062151-c6576d57-b268-44d8-b838-bb5d723d4035.png)

## 0x04.3 反编译jar包
```plain
解决方案:
1. 进入JEECG源码目录,创建一个libCode文件夹(注:你也可以起别的名字,这是我个人习惯而已)
2. 把所有要解压的“.jar”文件,复制到一个临时的文件夹(例如名字就叫:jarTest)
3. 把这些“.jar”文件,打包成一个“.zip”文件
4. 下载jd-gui-xxx.jar(下载地址:https://github.com/java-decompiler/jd-gui/tags)
5. 打开jd-gui-xxx.jar->“.zip”文件拖进jd-gui-xxx.jar->导航栏->File->Save ALL Sources
7. 把这个“zip”里面能看到的所有“zip”全部解压,放到源码目录的libCode文件夹
7. 打开IDEA,当做正常的“.java”文件进行搜索即可
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675241497623-fc3aa4a3-c31b-455d-94ae-db94508d7f27.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675241807400-71ba9c8a-4ffa-4ca7-b78e-8187cffd3abd.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675241984729-95e18c5a-66a1-4816-95da-5b9cb1809e1d.png)

```plain
jd-gui-xxx.jar会导出一个zip
把这个zip放到前面在JEECG项目中创建的libCode文件夹里面
然后进行解压就可以了,后面就是把它们当正常的代码进行搜索
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675242456694-37c2539c-05e0-467c-9f85-7602be9d8fab.png)

# 0x05 快速搜索路由的思路
```plain
在通过上面的讲解我们学会了如何查找WEB接口路由的思路
也确定了,该源码就是SpringMVC+JSP这种模式,还知道了如何构造WEB接口路由
那么假设现在我们想要快速的把该站点所有WEB接口路由都找出来就可以通过该方法
```

## 0x05.1 通过关键字搜索路由(推荐)
```plain
无论什么时候,我个人推荐该方法

选项位置: 导航栏->编辑->查找->在路径中查找 / 对准源码顶级目录右键
快捷键: Shift + Command + F

搜索: @Controller
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675242614145-dece915f-b25d-4697-a40d-f1d8f466f2bc.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675242855784-2c7799e1-f9f7-41a2-82f5-b43852647053.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675243061057-23a47a89-0e33-4f09-b16d-7621f49e8904.png)

## 0x05.2 通过IDEA自动索引路由
```plain
在源码是完整的并且可以正常启动的情况下,可以使用,但是无法索引到jar包里面的路由
个人不太推荐,但是前期刚开始审计的时候可以用来确定非jar包里面的路由

选项位置: 导航栏->视图->工具窗口->Endpoints
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675100564357-cb414945-ea1d-4bcc-91d9-61b92fb8912b.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675100878373-7b04f29b-c48b-41cc-be38-d386f87cd558.png)



## 0x05.3 通过工具分析
将war包拖进jar-anayzer这个工具中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1786945027803-50d6236b-9bff-452c-a3db-8916fbf7fd61.png)

可以看到所有的controller和servlet

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1786945149276-fb89248c-6b4b-40d8-b26d-1cff068b13c6.png)
