---
title: "环境搭建"
slug: buk3kpwsuq0f03qf
doc_id: 281620490
category: "代码审计"
path: "代码审计 / 开源项目审计 / JEECG"
created: 2026-08-17 02:02
updated: 2026-08-17 05:16
words: 4095
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/buk3kpwsuq0f03qf
---
# 0x01 源码下载
```plain
https://gitee.com/jeecg/jeecg/tree/master
```

# 0x02 系统环境
```plain
系统: MAC
JDK: 1.8.0_271
Tomcat版本: apache-tomcat-9.0.48
IDEA版本: IntelliJ IDEA 2020.1.4 (Ultimate Edition)
```

# 0x03 安装JEECG
## 0x03.1 修改源码Maven地址
```plain
因为不维护的关系,导致JEECG的Maven默认是有问题的,这里需要改一下
打开: ./jeecg/pom.xml
搜索“http://maven.jeewx.com”修改为“https://maven.jeecg.org”
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675072932436-59656fe8-2ee1-4ca1-89d1-dd1dfc4cb380.png)

## 0x03.2 IDEA导入项目
```plain
使用IDEA导入项目之后会自动下载依赖,等待依赖下载完毕即可
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675065348895-3fbe7c48-b449-495a-ad1d-f543050fd1a2.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675065474108-6761c6fe-098a-4871-a145-088a690bbff4.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675066361229-414c205c-c975-483e-a67d-d7ce19177a19.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675066339983-452b11f6-d5f1-4f87-a6c1-49d4a90d24c5.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675066289437-765dd9cd-7a3b-4a12-bccd-4c6b0262fe3b.png)

## 0x03.3 创建JEECG数据库
```plain
数据库文件地址: ./jeecg/docs/jeecg_4.0_mysql.sql

步骤:
1. 搭建个MySql服务器(下载个phpStudy即可)
2. 创建jeecg数据库
3. 使用DataGrip导入jeecg_4.0_mysql.sql
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675066805384-8aaa37b6-ec52-40d7-9bbc-e5a13f0f12ba.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1786932818550-b85428e7-d17c-4026-9c8c-add077c11d19.png)

## 0x03.4 数据库配置文件修改
```plain
打开: ./jeecg/src/main/resources/dbconfig.properties
修改数据库配置
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675067569618-d56c6246-3641-4f77-a4fe-1e0612e60574.png)

## 0x03.5 WEB上传路径修改
```plain
打开: ./jeecg/src/main/resources/sysConfig.properties
修改“webUploadpath”参数,让系统的功能可以正常
如果你的环境与我一样的话,那么和我设置的一样就行
注意: 按这套源码默认的意思,这个路径下的文件默认外部是无法访问的,所以要设置成外部无法访问的路径

修改为: webUploadpathF:\\codeAudit\\jeecg\\src\\main\\webapp\\META-INF
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1786933757876-abf2cb44-9071-49c1-814a-3200be055ca4.png)

## 0x03.6 WEB本地文件路径修改
```plain
打开: ./jeecg/src/main/resources/chat_config.properties
修改“local_path”参数,让系统的功能可以正常
如果你的环境与我一样的话,那么和我设置的一样就行
注意: 按这套源码默认的意思,这个路径下的文件默认外部是无法访问的,所以要设置成外部无法访问的路径

修改为: local_path=F:\\codeAudit\\jeecg\\src\\main\\webapp\\META-INF
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1786933801513-c152543d-016c-4517-89b9-87a7d6f1f28c.png)

## 0x03.7 Tomcat配置
![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675067671262-a1ce8988-a839-46a4-9bbe-9f6e436790ac.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675067705721-49175781-82af-44fa-bcb9-96136095d4df.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675067868392-9fd9797f-2f69-43c0-a917-92ad0caeda12.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675067892006-3541de28-7b0f-4404-b714-de292f121f37.png)![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675067960565-1fe37248-95cc-4933-9e8c-3724d0af9798.png)

## 0x03.8 访问测试
![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675067988092-c1b8a0b6-dec8-4502-b3a3-2d3ef9ce12ab.png)

```plain
访问: http://localhost:8088/jeecg_war/loginController.do?login
账号: admin 
密码: 123456
```

![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675075204615-92decfbe-f096-4e9a-a5cf-6b320c658ca6.png)

## 0x03.9 获得WAR包
```plain
在经过IDEA以后,在“./jeecg/target/”目录,会出现一个“jeecg.war”
该文件就是JEECG的WAR包,可以直接这个WAR包可以被直接部署到一个容器中
如Apache/Tomcat服务器等....
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1786941124876-5aa4c5d6-7cc6-4e87-a3ef-ff7aa4be2649.png)





# 0x04 报错解决
## 0x04.1 依赖下载失败
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1786934138562-f128a43a-0d69-48f5-b40a-27caab3f313f.png)

```plain
高版本maven默认禁用了所有http协议的私有仓库，通过配置 HTTPS 协议的镜像来替代原本失效的 HTTP 链接。
```

+ 找到你 Maven 安装目录下的 conf/settings.xml 文件。
+ 在 <mirrors> 标签对中添加如下配置（**注意：一定要确保使用的是 https**）：

```plain
    <!-- 阿里云公共仓库，包含绝大部分通用 jar 包 -->
    <mirror>
        <id>aliyunmaven</id>
        <mirrorOf>central</mirrorOf>
        <name>阿里云公共仓库</name>
        <url>https://maven.aliyun.com/repository/public</url>
    </mirror>

    <!-- Jeecg 专属仓库镜像，注意 mirrorOf 改为 * 以拦截所有未命中阿里云的请求，或者指定仓库 ID -->
    <mirror>
        <id>jeecg-mirror</id>
        <mirrorOf>jeecg,jeecg-snapshots</mirrorOf>
        <name>Jeecg Mirror</name>
        <url>https://maven.jeecg.org/nexus/content/repositories/jeecg</url>
    </mirror>
    
    <!-- 专门针对快照版的仓库 -->
    <mirror>
        <id>jeecg-snapshots-mirror</id>
        <mirrorOf>jeecg-snapshots</mirrorOf>
        <url>https://maven.jeecg.org/nexus/content/repositories/snapshots</url>
    </mirror>
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1786940982865-82fced5c-b315-40e9-9cc5-221b9807b367.png)

+ 保存文件后，在 IntelliJ IDEA 中点击 Maven 面板的 **刷新（Reload）** 按钮。
