---
title: "Padding Oracle Attack"
slug: cdoa7kxmlyol3s5e
doc_id: 263957818
category: "密码学"
path: "密码学"
created: 2026-04-01 10:50
updated: 2026-04-01 11:09
words: 761
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/cdoa7kxmlyol3s5e
---
# 简介
填充预言机攻击（Padding Oracle Attack）是一种利用分组密码算法中填充（Padding）验证机制的侧信道攻击（Side-channel attack）。攻击者在无需知道加密密钥的情况下，通过向服务器发送精心构造的密文，并观察服务器返回的错误信息，就能够逐字节地解密密文或者加密任意明文



+ 攻击需要满足的条件
    - 采用PKCS5填充标准，填充值为需要填充的字节的个数
    - 分组模式为CBC模式
+ 供给制的能力
    - 攻击者能够获得密文，以及附带在密文前面的初始向量IV
    - 攻击者可以和padding oracle进行交互，通过发送密文获知padding是否正确
+ 攻击达到的效果
    - 在不知道key前提下解密任意给定的密文



# PKCS5标准
我们需要填充的字节的值和长度是分组长度的字节减去明文的字节

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775040995492-108d3cc6-e859-4a9e-83e4-4f28068954b2.png)



# CBC分组模式
## 加密模式
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775041155501-ea31c53b-340c-4206-902b-99e22a0b28e4.png)

## 解密模式
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775041425731-b15110ee-be66-4ad8-95a8-8d211114f7bf.png)



# 攻击策略
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1775041415399-f037d69a-bdb8-43b4-8850-7774d1bb9f1a.png)
