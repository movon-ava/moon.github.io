---
title: "代码结构梳理"
slug: kmsgxhspbk08f3hc
doc_id: 281645144
category: "代码审计"
path: "代码审计 / 开源项目审计 / JEECG"
created: 2026-08-17 05:05
updated: 2026-08-17 05:05
words: 1045
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/kmsgxhspbk08f3hc
---
# 0x01 前言
```plain
在正式代码审计之前,认识目录结构与源码结构可以更快的了解该系统
```

```plain
翻了一下官方手册发现有手册: http://idoc.jeecg.com/1275932
```

# 0x02 项目通用命名规范
```plain
在企业中一个项目的命名程序员们一般都会遵循一些命名规则,方便入门
在不同的项目中,可能命名会有一定程度的变化,但是大致命名会遵循如下规则

常⻅的命名(文件/文件夹都有可能带这些关键字):
过滤器: filter
监听器: listener、interceptors
控制器(web接口相关): controller、servlet、web、action(Struts2里面就有这个)
持久层(操作数据库相关): dao、persist、mapper
实体类: pojo、entity、model、bean、javabean
业务逻辑层: service、biz
工具类: util
异常类: exception
接口类: 以"I"开头,后面跟接口名。例如: IUserService表示用户服务接口
抽象类: 以"Abstract"开头,后面跟类名。例如:AbstractAnimal表示动物抽象类
枚举类: 以"Enum"结尾。例如: ColorEnum表示颜色枚举类
工厂类: 以"Factory"结尾。例如: UserFactory表示用户工厂类。
常量类: 以"Constant"结尾。例如: UserConstant表示用户相关的常量类。
测试类: 以"Test"结尾。例如: UserDaoTest表示用户DAO层测试类。
实现类: 以"Impl"结尾。例如: UserServiceImpl表示用户服务实现类。
全局配置: global
框架等配置文件: config
```

# 0x03 配置文件目录结构
![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675093342748-a28c3eac-c9b2-450c-8add-af74fad5a19a.png)

# 0x04 Java源码目录结构
![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675096035451-ebd90432-b15a-444c-9206-3ae18038a544.png)

# 0x05 JSP页面目录结构
![](https://cdn.nlark.com/yuque/0/2023/png/297422/1675096493571-425ba332-d3e7-4f99-a89d-edaa041cdb63.png)
