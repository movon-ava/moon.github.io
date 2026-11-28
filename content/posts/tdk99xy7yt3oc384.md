---
title: "shiro 721"
slug: tdk99xy7yt3oc384
doc_id: 263797173
category: "漏洞研究"
path: "漏洞研究 / 组件 / shiro"
created: 2026-03-31 11:40
updated: 2026-04-01 13:19
words: 6628
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/tdk99xy7yt3oc384
---
在shiro 550中。Cookie使用的AES加密秘钥为硬编码，所以我们可以通过构造恶意序列化数据并使用固定的加密秘钥进行加密恶意序列发送给服务端，进而达到攻击的目的，但在shiro的后续版本，官方修复了这个漏洞，对于每一个Cookie，都是用不同的加密秘钥进行加解密



# 环境搭建
下载对应的war包，将后缀改成zip解压出来

[SHIRO-721/samples-web-1.4.1.war at master · jas502n/SHIRO-721](https://github.com/jas502n/SHIRO-721/blob/master/samples-web-1.4.1.war)

之后下载CommonsCollections3.2.1的jar包

[https://repo1.maven.org/maven2/commons-collections/commons-collections/3.2.1/commons-collections-3.2.1.jar](https://repo1.maven.org/maven2/commons-collections/commons-collections/3.2.1/commons-collections-3.2.1.jar)

替换WEB-INF/lib下的commons-collection-3.2.2.jar包

新建一个Tomcat项目，解压出来的包放到webapp目录下

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1774958464910-ae6fab9b-8e2b-487d-94c4-e8de5123571e.png)

再将WEB-INF/lib加入Libraies中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1774958573088-2fe4ae41-6bef-402c-bd59-70d6d9bc1f64.png)



# 漏洞分析
## 利用条件
<font style="color:rgb(80, 80, 92);">漏洞影响版本是 1.2.5 <= Apache Shiro <= 1.4.1</font>

+ 可以获取合法用户的Cookie RememberMe值
+ RememberMe值使用AES-CBC模式加密
+ 密文可控

## Padding Oracle Attack加密分析
<font style="color:rgb(80, 80, 92);">这里简单说下 Padding Oracle Attack 加密数据整体过程：</font>

1. <font style="color:rgb(80, 80, 92);">选择一个明文</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">P</font>`<font style="color:rgb(80, 80, 92);">，用来生成你想要的密文</font>`<font style="color:rgb(83, 83, 96);">C</font>`<font style="color:rgb(80, 80, 92);">；</font>
2. <font style="color:rgb(80, 80, 92);">使用适当的 Padding 将字符串填充为块大小的倍数，然后将其拆分为从 1 到 N 的块；</font>
3. <font style="color:rgb(80, 80, 92);">生成一个随机数据块（</font>`<font style="color:rgb(83, 83, 96);">C[n]</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">表示最后一个密文块）；</font>
4. <font style="color:rgb(80, 80, 92);">对于每一个明文块，从最后一块开始：</font>
    1. <font style="color:rgb(80, 80, 92);">创建一个包括两块的密文C’，其是通过一个空块（00000…）与最近生成的密文块</font>`<font style="color:rgb(83, 83, 96);">C[n+1]</font>`<font style="color:rgb(80, 80, 92);">（如果是第一轮则是随机块）组合成的；</font>
    2. <font style="color:rgb(80, 80, 92);">这步容易理解，就是Padding Oracle的基本攻击原理：修改空块的最后一个字节直至Padding Oracle没有出现错误为止，然后继续将最后一个字节设置为2并修改最后第二个字节直至Padding Oracle没有出现错误为止，依次类推，继续计算出倒数第3、4…个直至最后一个数据为止；</font>
    3. <font style="color:rgb(80, 80, 92);">在计算完整个块之后，将它与明文块</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">P[n]</font>`<font style="color:rgb(80, 80, 92);"> </font><font style="color:rgb(80, 80, 92);">进行XOR一起创建</font><font style="color:rgb(80, 80, 92);"> </font>`<font style="color:rgb(83, 83, 96);">C[n]</font>`<font style="color:rgb(80, 80, 92);">；</font>
    4. <font style="color:rgb(80, 80, 92);">对后续的每个块重复上述过程（在新的密文块前添加一个空块，然后进行Padding Oracle爆破计算）；</font>

<font style="color:rgb(80, 80, 92);">简单地说，每一个密文块解密为一个未知值，然后与前一个密文块进行XOR。通过仔细选择前一个块，我们可以控制下一个块解密来得到什么。即使下一个块解密为一堆无用数据，但仍然能被XOR化为我们控制的值，因此可以设置为任何我们想要的值。</font>

<font style="color:rgb(80, 80, 92);"></font>

## <font style="color:rgb(80, 80, 92);">漏洞代码分析</font>
在shiro721中，秘钥是动态生成的

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775002941614-e280d4f4-2d6b-49fa-a863-59ae02f93dbc.png)

秘钥是通过generateNewKKey获取的，接下来我们在此打个断点，进行调试分析

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775030218928-d2c65de6-9e24-405d-8332-8912944a24ac.png)

这里获取到了一个随机数生成器，跟进init

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775030352466-98406590-21e5-4558-a027-59ea80d70908.png)

这里的var4是AESKeyGenerator，跟进engineInit方法，进行了AES初始化

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775030404013-79e09746-538f-4394-ba7e-c39785bb1b08.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775030433157-715acc44-d55b-4f3c-8b91-dc1eae5f6fda.png)<font style="color:rgb(80, 80, 92);">回到 </font>`<font style="color:rgb(83, 83, 96);">org.apache.shiro.crypto.AbstractSymmetricCipherService#generateNewKey()</font>`<font style="color:rgb(80, 80, 92);">，跟进 </font>`<font style="color:rgb(83, 83, 96);">generateKey()</font>`<font style="color:rgb(80, 80, 92);"> 方法</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775030473097-a49d0f9e-d2db-4565-a9a7-714a8903978a.png)

手动在AESKeyGenerator#engineGenerateKey()方法下个断点

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775030538148-7f2e9d07-c341-482c-9ffa-15e6f31cfc2c.png)

可以看到这里生成了一个16位的秘钥序列，并且返回一个SecretKeySpec对象，再使用getEncoded方法获取key秘钥序列

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775030763196-37095e54-8f6c-4afb-9bee-5e5ed0d3a63e.png)

至此就是Shiro721完整的密钥生成过程



## Padding Oracle Attack攻击
在Shiro 721场景中，Padding Oracle Attack攻击需要服务器返回两个不同的特征来判断IV是否正确

+ IV错误时，服务器响应报文的Set-Cookie头字段返回rememberMe=deleteMe
+ IV正确时，服务端返回正确的响应报文

我们可以通过响应头来判断明文填充是否正确，进而爆破出中间值



接下来我们来分析对于不正确的Cookie，Shiro是怎么处理的

### Padding错误处理
解密方法在<font style="color:#080808;background-color:#ffffff;">AbstractRememberMeManager#decrypt()</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775044128015-fe2cc114-0c06-4af6-a64d-d2fe535a826c.png)

跟进cipherService.decrypt()方法，最终到crypt方法中调用doFinal方法

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775044540398-e3532c60-5d21-4987-8ef9-dac7386b53aa.png)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775044570238-a609c56f-9e59-4f74-b4d4-2a011b015edf.png)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775044576117-938ad31e-46d2-42df-9dea-6bf7f42ba816.png)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775044600671-5cecb484-98ec-430b-992f-475ac77c663a.png)

doFinal方法会返回两个异常，分别用于捕获块大小异常和填充错误异常。异常最终会被<font style="color:#080808;background-color:#ffffff;">getRememberedPrincipals()方法捕获，并执行onRememberedPrincipalFailure()方法</font>![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775044927590-117d9375-b3be-4b10-9353-591b885bd974.png)`<font style="color:rgb(83, 83, 96);">onRememberedPrincipalFailure()</font>`<font style="color:rgb(80, 80, 92);"> 方法调用了 </font>`<font style="color:rgb(83, 83, 96);">forgetIdentity()</font>`<font style="color:rgb(80, 80, 92);">。在 Shiro550 中我们分析过，该方法会调用 </font>`<font style="color:rgb(83, 83, 96);">removeFrom()</font>`<font style="color:rgb(80, 80, 92);">，并且会在response头部添加字段 </font>`<font style="color:rgb(83, 83, 96);">Set-Cookie: rememberMe=deleteMe</font>`

<font style="color:rgb(80, 80, 92);">倘若Padding结果不正确的话，响应包就会返回 </font>`<font style="color:rgb(83, 83, 96);">Set-Cookie: rememberMe=deleteMe</font>`<font style="color:rgb(80, 80, 92);"> 。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775045128316-ed51b184-ee57-45c1-bd92-a5c734788855.png)

### Padding正确，反序列化处理
Shiro中关于反序列化的处理早DefaultSerializer#deserialize()中

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775045474341-13222173-65a7-47e4-b4ef-2ea380483050.png)

如果反序列化错误，也会抛出异常，最终被getRemeberedPrincipals方法捕获，并返回rememberMe=deleteMe

<font style="color:rgb(80, 80, 92);">但是对于 Java 来说，反序列化是以 Stream 的方式按顺序进行的，向其后添加或更改一些字符串并不会影响正常反序列化。</font>

<font style="color:rgb(80, 80, 92);"></font>

# <font style="color:rgb(80, 80, 92);">漏洞利用</font>
## 靶场搭建
通过Docker来快速搭建漏洞利用环境

```java
docker pull docker.io/vulfocus/shiro-721:latest
docker run -d -p 10000:8080 vulfocus/shiro-721:latest
```

## 攻击流程
### 工具利用
获取合法用户RememberMe cookie

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775049298805-a879473d-fa72-44ed-b5a9-076c66072f16.png)

利用shiro反序列化工具进行攻击

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775049487211-539d4313-cd3f-4d7f-9363-2c5cf418489d.png)
