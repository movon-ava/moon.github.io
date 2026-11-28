---
title: "Java字节码"
slug: zowoqdfhg8b1547h
doc_id: 257648139
category: "运行时安全"
path: "运行时安全 / JVM"
created: 2026-02-24 06:24
updated: 2026-03-27 09:19
words: 37291
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/zowoqdfhg8b1547h
---
# class文件格式
```plain
ClassFile {
    u4             magic;	字节码标识位
    u2             minor_version;	java次版本
    u2             major_version;	java主版本
    u2             constant_pool_count; 常量池长度
    cp_info        constant_pool[constant_pool_count-1];
    u2             access_flags;	访问修饰符
    u2             this_class;	类名
    u2             super_class;	父类
    u2             interfaces_count;	实现的接口数量
    u2             interfaces[interfaces_count];	实现接口
    u2             fields_count;	成员变量数量	
    field_info     fields[fields_count];	成员变量信息	
    u2             methods_count;	方法数量
    method_info    methods[methods_count];	方法信息
    u2             attributes_count;	
    attribute_info attributes[attributes_count];
}
```

<font style="color:rgb(77, 77, 77);">Java</font><font style="color:rgb(77, 77, 77);"> </font><font style="color:rgb(78, 161, 219) !important;">虚拟机</font><font style="color:rgb(77, 77, 77);">规范规定 Class 文件格式采用一种类似与 C 语言结构体的伪结构体来存储数据，这种伪结构体中只有两种数据类型：无符号数和表。</font>

+ <font style="color:rgb(51, 51, 51);">无符号数属于基本的数据类型，以 u1、u2、u4、u8来分别代表 1 个字节、2 个字节、4 个字节和 8个字节的无符号数，无符号数可以用来描述数字、索引引用、数量值或者按照 UTF-8 编码结构构成的字符串值。对于字符串，则使用u1数组进行表示。</font>
+ <font style="color:rgb(51, 51, 51);">表是由多个无符号数或者其他表作为数据项构成的复合数据类型，所有表都习惯性地以「_info」结尾。表用于描述有层次关系的复合结构的数据，整个 Class 文件就是一张ClassFile 表，它由下表中所示的数据项构成。</font>

![](https://github.com/Y4tacker/JavaSec/raw/main/1.%E5%9F%BA%E7%A1%80%E7%9F%A5%E8%AF%86/ASM%E5%AD%A6%E4%B9%A0/img/1.jpeg)![](https://cdn.nlark.com/yuque/0/2026/jpeg/56615711/1771917936522-3f9971bb-6d2c-43d8-8bf6-ee5d74b3d95f.jpeg)

## <font style="color:rgb(51, 51, 51);">Magic（魔数）</font>
<font style="color:rgb(51, 51, 51);">魔数是class文件的标识符，固定值为</font>`<font style="background-color:rgb(247, 247, 247);">0xCAFEBABE</font>`<font style="color:rgb(51, 51, 51);">，JVM加载class文件时会先读取4字节（</font>`<font style="background-color:rgb(247, 247, 247);">u4 magic;</font>`<font style="color:rgb(51, 51, 51);">）的魔数信息校验是否是一个class文件。</font>

## <font style="color:rgb(51, 51, 51);">Minor/Major Version（版本号)</font>
<font style="color:rgb(51, 51, 51);">class文件的版本号由两个</font>`<font style="background-color:rgb(247, 247, 247);">u2</font>`<font style="color:rgb(51, 51, 51);">组成（</font>`<font style="background-color:rgb(247, 247, 247);">u2 minor_version; u2 major_version;</font>`<font style="color:rgb(51, 51, 51);">），分别表示的是</font>`<font style="background-color:rgb(247, 247, 247);">minor_version</font>`<font style="color:rgb(51, 51, 51);">（副版本号）、</font>`<font style="background-color:rgb(247, 247, 247);">major_version</font>`<font style="color:rgb(51, 51, 51);"> （主版本号），我们常说的</font>`<font style="background-color:rgb(247, 247, 247);">JDK1.8</font>`<font style="color:rgb(51, 51, 51);">、</font>`<font style="background-color:rgb(247, 247, 247);">Java9</font>`<font style="color:rgb(51, 51, 51);">等说的就是主版本号</font>

**<font style="color:rgb(51, 51, 51);">Java版本对应表：</font>**

| **<font style="color:rgb(51, 51, 51);">JDK版本</font>** | **<font style="color:rgb(51, 51, 51);">十进制</font>** | **<font style="color:rgb(51, 51, 51);">十六进制</font>** | **<font style="color:rgb(51, 51, 51);">发布时间</font>** |
| --- | --- | --- | --- |
| <font style="color:rgb(51, 51, 51);">JDK1.1</font> | <font style="color:rgb(51, 51, 51);">45</font> | <font style="color:rgb(51, 51, 51);">2D</font> | <font style="color:rgb(51, 51, 51);">1996-05</font> |
| <font style="color:rgb(51, 51, 51);">JDK1.2</font> | <font style="color:rgb(51, 51, 51);">46</font> | <font style="color:rgb(51, 51, 51);">2E</font> | <font style="color:rgb(51, 51, 51);">1998-12</font> |
| <font style="color:rgb(51, 51, 51);">JDK1.3</font> | <font style="color:rgb(51, 51, 51);">47</font> | <font style="color:rgb(51, 51, 51);">2F</font> | <font style="color:rgb(51, 51, 51);">2000-05</font> |
| <font style="color:rgb(51, 51, 51);">JDK1.4</font> | <font style="color:rgb(51, 51, 51);">48</font> | <font style="color:rgb(51, 51, 51);">30</font> | <font style="color:rgb(51, 51, 51);">2002-02</font> |
| <font style="color:rgb(51, 51, 51);">JDK1.5</font> | <font style="color:rgb(51, 51, 51);">49</font> | <font style="color:rgb(51, 51, 51);">31</font> | <font style="color:rgb(51, 51, 51);">2004-09</font> |
| <font style="color:rgb(51, 51, 51);">JDK1.6</font> | <font style="color:rgb(51, 51, 51);">50</font> | <font style="color:rgb(51, 51, 51);">32</font> | <font style="color:rgb(51, 51, 51);">2006-12</font> |
| <font style="color:rgb(51, 51, 51);">JDK1.7</font> | <font style="color:rgb(51, 51, 51);">51</font> | <font style="color:rgb(51, 51, 51);">33</font> | <font style="color:rgb(51, 51, 51);">2011-07</font> |
| <font style="color:rgb(51, 51, 51);">JDK1.8</font> | <font style="color:rgb(51, 51, 51);">52</font> | <font style="color:rgb(51, 51, 51);">34</font> | <font style="color:rgb(51, 51, 51);">2014-03</font> |
| <font style="color:rgb(51, 51, 51);">Java9</font> | <font style="color:rgb(51, 51, 51);">53</font> | <font style="color:rgb(51, 51, 51);">35</font> | <font style="color:rgb(51, 51, 51);">2017-09</font> |
| <font style="color:rgb(51, 51, 51);">Java10</font> | <font style="color:rgb(51, 51, 51);">54</font> | <font style="color:rgb(51, 51, 51);">36</font> | <font style="color:rgb(51, 51, 51);">2018-03</font> |
| <font style="color:rgb(51, 51, 51);">Java11</font> | <font style="color:rgb(51, 51, 51);">55</font> | <font style="color:rgb(51, 51, 51);">37</font> | <font style="color:rgb(51, 51, 51);">2018-09</font> |
| <font style="color:rgb(51, 51, 51);">Java12</font> | <font style="color:rgb(51, 51, 51);">56</font> | <font style="color:rgb(51, 51, 51);">38</font> | <font style="color:rgb(51, 51, 51);">2019-03</font> |
| <font style="color:rgb(51, 51, 51);">Java13</font> | <font style="color:rgb(51, 51, 51);">57</font> | <font style="color:rgb(51, 51, 51);">39</font> | <font style="color:rgb(51, 51, 51);">2019-09</font> |
| <font style="color:rgb(51, 51, 51);">Java14</font> | <font style="color:rgb(51, 51, 51);">58</font> | <font style="color:rgb(51, 51, 51);">3A</font> | <font style="color:rgb(51, 51, 51);">2020-03</font> |
| <font style="color:rgb(51, 51, 51);">Java15</font> | <font style="color:rgb(51, 51, 51);">59</font> | <font style="color:rgb(51, 51, 51);">3B</font> | <font style="color:rgb(51, 51, 51);">2020-09</font> |
| <font style="color:rgb(51, 51, 51);">Java16</font> | <font style="color:rgb(51, 51, 51);">60</font> | <font style="color:rgb(51, 51, 51);">3C</font> | <font style="color:rgb(51, 51, 51);">2021-03</font> |
| <font style="color:rgb(51, 51, 51);">Java17</font> | <font style="color:rgb(51, 51, 51);">61</font> | <font style="color:rgb(51, 51, 51);">3D</font> | <font style="color:rgb(51, 51, 51);">2021-09</font> |
| <font style="color:rgb(51, 51, 51);">Java18</font> | <font style="color:rgb(51, 51, 51);">62</font> | <font style="color:rgb(51, 51, 51);">3E</font> | <font style="color:rgb(51, 51, 51);">2022-03</font> |
| <font style="color:rgb(51, 51, 51);">Java19</font> | <font style="color:rgb(51, 51, 51);">63</font> | <font style="color:rgb(51, 51, 51);">3F</font> | <font style="color:rgb(51, 51, 51);">2022-09</font> |


## <font style="color:rgb(51, 51, 51);">constant_pool_count （常量池计数器）</font>
`<font style="background-color:rgb(247, 247, 247);">u2 constant_pool_count;</font>`<font style="color:rgb(51, 51, 51);">表示的是常量池中的数量，</font>`<font style="background-color:rgb(247, 247, 247);">constant_pool_count</font>`<font style="color:rgb(51, 51, 51);">的值等于常量池中的数量加1，需要特别注意的是</font>`<font style="background-color:rgb(247, 247, 247);">long</font>`<font style="color:rgb(51, 51, 51);">和</font>`<font style="background-color:rgb(247, 247, 247);">double</font>`<font style="color:rgb(51, 51, 51);">类型的常量池对象占用两个常量位。</font>

## <font style="color:rgb(51, 51, 51);">constant_pool（常量池）</font>
`<font style="background-color:rgb(247, 247, 247);">cp_info constant_pool[constant_pool_count-1];</font>`<font style="color:rgb(51, 51, 51);">是一种表结构，</font>`<font style="background-color:rgb(247, 247, 247);">cp_info</font>`<font style="color:rgb(51, 51, 51);">表示的是常量池对象。</font>

`**<font style="background-color:rgb(247, 247, 247);">cp_info</font>**`**<font style="color:rgb(51, 51, 51);">数据结构：</font>**

```plain
cp_info {
   u1 tag;
   u1 info[];
}
```

`<font style="background-color:rgb(247, 247, 247);">u1 tag;</font>`<font style="color:rgb(51, 51, 51);">表示的是常量池中的存储类型，常量池中的</font>`<font style="background-color:rgb(247, 247, 247);">tag</font>`<font style="color:rgb(51, 51, 51);">说明：</font>

| **<font style="color:rgb(51, 51, 51);">常量池类型</font>** | **<font style="color:rgb(51, 51, 51);">Tag</font>** | **<font style="color:rgb(51, 51, 51);">章节</font>** |
| --- | --- | --- |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Utf8</font> | <font style="color:rgb(51, 51, 51);">1</font> | <font style="color:rgb(51, 51, 51);">§4.4.7</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Integer</font> | <font style="color:rgb(51, 51, 51);">3</font> | <font style="color:rgb(51, 51, 51);">§4.4.4</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Float</font> | <font style="color:rgb(51, 51, 51);">4</font> | <font style="color:rgb(51, 51, 51);">§4.4.4</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Long</font> | <font style="color:rgb(51, 51, 51);">5</font> | <font style="color:rgb(51, 51, 51);">§4.4.5</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Double</font> | <font style="color:rgb(51, 51, 51);">6</font> | <font style="color:rgb(51, 51, 51);">§4.4.5</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Class</font> | <font style="color:rgb(51, 51, 51);">7</font> | <font style="color:rgb(51, 51, 51);">§4.4.1</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_String</font> | <font style="color:rgb(51, 51, 51);">8</font> | <font style="color:rgb(51, 51, 51);">§4.4.3</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Fieldref</font> | <font style="color:rgb(51, 51, 51);">9</font> | <font style="color:rgb(51, 51, 51);">§4.4.2</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Methodref</font> | <font style="color:rgb(51, 51, 51);">10</font> | <font style="color:rgb(51, 51, 51);">§4.4.2</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_InterfaceMethodref</font> | <font style="color:rgb(51, 51, 51);">11</font> | <font style="color:rgb(51, 51, 51);">§4.4.2</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_NameAndType</font> | <font style="color:rgb(51, 51, 51);">12</font> | <font style="color:rgb(51, 51, 51);">§4.4.6</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_MethodHandle</font> | <font style="color:rgb(51, 51, 51);">15</font> | <font style="color:rgb(51, 51, 51);">§4.4.8</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_MethodType</font> | <font style="color:rgb(51, 51, 51);">16</font> | <font style="color:rgb(51, 51, 51);">§4.4.9</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Dynamic</font> | <font style="color:rgb(51, 51, 51);">17</font> | <font style="color:rgb(51, 51, 51);">§4.4.10</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_InvokeDynamic</font> | <font style="color:rgb(51, 51, 51);">18</font> | <font style="color:rgb(51, 51, 51);">§4.4.10</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Module</font> | <font style="color:rgb(51, 51, 51);">19</font> | <font style="color:rgb(51, 51, 51);">§4.4.11</font> |
| <font style="color:rgb(51, 51, 51);">CONSTANT_Package</font> | <font style="color:rgb(51, 51, 51);">20</font> | <font style="color:rgb(51, 51, 51);">§4.4.12</font> |


<font style="color:rgb(51, 51, 51);">每一种</font>`<font style="background-color:rgb(247, 247, 247);">tag</font>`<font style="color:rgb(51, 51, 51);">都对应了不同的数据结构，上述表格中标记了不同类型的tag值以及对应的</font>[<font style="color:rgb(65, 131, 196);">JVM规范章节</font>](https://docs.oracle.com/javase/specs/jvms/se15/html/jvms-4.html#jvms-4.4)<font style="color:rgb(51, 51, 51);">。</font>

## <font style="color:rgb(51, 51, 51);">access_flags （访问标志）</font>
`<font style="background-color:rgb(247, 247, 247);">u2 access_flags;</font>`<font style="color:rgb(51, 51, 51);">，表示的是某个类或者接口的访问权限及属性。</font>

| **<font style="color:rgb(51, 51, 51);">标志名</font>** | **<font style="color:rgb(51, 51, 51);">十六进制值</font>** | **<font style="color:rgb(51, 51, 51);">描述</font>** |
| --- | --- | --- |
| <font style="color:rgb(51, 51, 51);">ACC_PUBLIC</font> | <font style="color:rgb(51, 51, 51);">0x0001</font> | <font style="color:rgb(51, 51, 51);">声明为public</font> |
| <font style="color:rgb(51, 51, 51);">ACC_FINAL</font> | <font style="color:rgb(51, 51, 51);">0x0010</font> | <font style="color:rgb(51, 51, 51);">声明为final</font> |
| <font style="color:rgb(51, 51, 51);">ACC_SUPER</font> | <font style="color:rgb(51, 51, 51);">0x0020</font> | <font style="color:rgb(51, 51, 51);">废弃/仅JDK1.0.2前使用</font> |
| <font style="color:rgb(51, 51, 51);">ACC_INTERFACE</font> | <font style="color:rgb(51, 51, 51);">0x0200</font> | <font style="color:rgb(51, 51, 51);">声明为接口</font> |
| <font style="color:rgb(51, 51, 51);">ACC_ABSTRACT</font> | <font style="color:rgb(51, 51, 51);">0x0400</font> | <font style="color:rgb(51, 51, 51);">声明为abstract</font> |
| <font style="color:rgb(51, 51, 51);">ACC_SYNTHETIC</font> | <font style="color:rgb(51, 51, 51);">0x1000</font> | <font style="color:rgb(51, 51, 51);">声明为synthetic，表示该class文件并非由Java源代码所生成</font> |
| <font style="color:rgb(51, 51, 51);">ACC_ANNOTATION</font> | <font style="color:rgb(51, 51, 51);">0x2000</font> | <font style="color:rgb(51, 51, 51);">标识注解类型</font> |
| <font style="color:rgb(51, 51, 51);">ACC_ENUM</font> | <font style="color:rgb(51, 51, 51);">0x4000</font> | <font style="color:rgb(51, 51, 51);">标识枚举类型</font> |


## <font style="color:rgb(51, 51, 51);">this_class（当前类名称）</font>
`<font style="background-color:rgb(247, 247, 247);">u2 this_class;</font>`<font style="color:rgb(51, 51, 51);">表示的是当前class文件的类名所在常量池中的索引位置。</font>

## <font style="color:rgb(51, 51, 51);">super_class（当前类的父类名称）</font>
`<font style="background-color:rgb(247, 247, 247);">u2 super_class;</font>`<font style="color:rgb(51, 51, 51);">表示的是当前class文件的父类类名所在常量池中的索引位置。</font>`<font style="background-color:rgb(247, 247, 247);">java/lang/Object</font>`<font style="color:rgb(51, 51, 51);">类的</font>`<font style="background-color:rgb(247, 247, 247);">super_class</font>`<font style="color:rgb(51, 51, 51);">的为0，其他任何类的</font>`<font style="background-color:rgb(247, 247, 247);">super_class</font>`<font style="color:rgb(51, 51, 51);">都必须是一个常量池中存在的索引位置。</font>

## <font style="color:rgb(51, 51, 51);">interfaces_count（当前类继承或实现的接口数）</font>
`<font style="background-color:rgb(247, 247, 247);">u2 interfaces_count;</font>`<font style="color:rgb(51, 51, 51);">表示的是当前类继承或实现的接口数。</font>

## <font style="color:rgb(51, 51, 51);">interfaces[] （接口名称数组）</font>
`<font style="background-color:rgb(247, 247, 247);">u2 interfaces[interfaces_count];</font>`<font style="color:rgb(51, 51, 51);">表示的是所有接口数组。</font>

## <font style="color:rgb(51, 51, 51);">fields_count（当前类的成员变量数）</font>
`<font style="background-color:rgb(247, 247, 247);">u2 fields_count;</font>`<font style="color:rgb(51, 51, 51);">表示的是当前class中的成员变量个数。</font>

## <font style="color:rgb(51, 51, 51);">fields[]（成员变量数组）</font>
`<font style="background-color:rgb(247, 247, 247);">field_info fields[fields_count];</font>`<font style="color:rgb(51, 51, 51);">表示的是当前类的所有成员变量，</font>`<font style="background-color:rgb(247, 247, 247);">field_info</font>`<font style="color:rgb(51, 51, 51);">表示的是成员变量对象。</font>

**<font style="color:rgb(51, 51, 51);">field_info数据结构：</font>**

```plain
field_info {
   u2 access_flags;
   u2 name_index;
   u2 descriptor_index;
   u2 attributes_count;
   attribute_info attributes[attributes_count];
}
```

**<font style="color:rgb(51, 51, 51);">属性结构：</font>**

1. `<font style="background-color:rgb(247, 247, 247);">u2 access_flags;</font>`<font style="color:rgb(51, 51, 51);">表示的是成员变量的修饰符；</font>
2. `<font style="background-color:rgb(247, 247, 247);">u2 name_index;</font>`<font style="color:rgb(51, 51, 51);">表示的是成员变量的名称；</font>
3. `<font style="background-color:rgb(247, 247, 247);">u2 descriptor_index;</font>`<font style="color:rgb(51, 51, 51);">表示的是成员变量的描述符；</font>
4. `<font style="background-color:rgb(247, 247, 247);">u2 attributes_count;</font>`<font style="color:rgb(51, 51, 51);">表示的是成员变量的属性数量；</font>
5. `<font style="background-color:rgb(247, 247, 247);">attribute_info attributes[attributes_count];</font>`<font style="color:rgb(51, 51, 51);">表示的是成员变量的属性信息；</font>

## <font style="color:rgb(51, 51, 51);">methods_count（当前类的成员方法数）</font>
`<font style="background-color:rgb(247, 247, 247);">u2 methods_count;</font>`<font style="color:rgb(51, 51, 51);">表示的是当前class中的成员方法个数。</font>

## <font style="color:rgb(51, 51, 51);">methods[]（成员方法数组）</font>
`<font style="background-color:rgb(247, 247, 247);">method_info methods[methods_count];</font>`<font style="color:rgb(51, 51, 51);">表示的是当前class中的所有成员方法，</font>`<font style="background-color:rgb(247, 247, 247);">method_info</font>`<font style="color:rgb(51, 51, 51);">表示的是成员方法对象。</font>

**<font style="color:rgb(51, 51, 51);">method_info数据结构：</font>**

```plain
method_info {
   u2 access_flags;
   u2 name_index;
   u2 descriptor_index;
   u2 attributes_count;
   attribute_info attributes[attributes_count];
}
```

**<font style="color:rgb(51, 51, 51);">属性结构：</font>**

1. `<font style="background-color:rgb(247, 247, 247);">u2 access_flags;</font>`<font style="color:rgb(51, 51, 51);">表示的是成员方法的修饰符；</font>
2. `<font style="background-color:rgb(247, 247, 247);">u2 name_index;</font>`<font style="color:rgb(51, 51, 51);">表示的是成员方法的名称；</font>
3. `<font style="background-color:rgb(247, 247, 247);">u2 descriptor_index;</font>`<font style="color:rgb(51, 51, 51);">表示的是成员方法的描述符；</font>
4. `<font style="background-color:rgb(247, 247, 247);">u2 attributes_count;</font>`<font style="color:rgb(51, 51, 51);">表示的是成员方法的属性数量；</font>
5. `<font style="background-color:rgb(247, 247, 247);">attribute_info attributes[attributes_count];</font>`<font style="color:rgb(51, 51, 51);">表示的是成员方法的属性信息；</font>

## <font style="color:rgb(51, 51, 51);">attributes_count （当前类的属性数）</font>
`<font style="background-color:rgb(247, 247, 247);">u2 attributes_count;</font>`<font style="color:rgb(51, 51, 51);">表示当前class文件属性表的成员个数。</font>

## <font style="color:rgb(51, 51, 51);">attributes[]（属性数组）</font>
`<font style="background-color:rgb(247, 247, 247);">attribute_info attributes[attributes_count];</font>`<font style="color:rgb(51, 51, 51);">表示的是当前class文件的所有属性，</font>`<font style="background-color:rgb(247, 247, 247);">attribute_info</font>`<font style="color:rgb(51, 51, 51);">是一个非常复杂的数据结构，存储着各种属性信息。</font>

`**<font style="background-color:rgb(247, 247, 247);">attribute_info</font>**`**<font style="color:rgb(51, 51, 51);">数据结构：</font>**

```plain
attribute_info {
   u2 attribute_name_index;
   u4 attribute_length;
   u1 info[attribute_length];
}
```

`<font style="background-color:rgb(247, 247, 247);">u2 attribute_name_index;</font>`<font style="color:rgb(51, 51, 51);">表示的是属性名称索引，读取</font>`<font style="background-color:rgb(247, 247, 247);">attribute_name_index</font>`<font style="color:rgb(51, 51, 51);">值所在常量池中的名称可以得到属性名称。</font>

**<font style="color:rgb(51, 51, 51);">Java15属性表：</font>**

| **<font style="color:rgb(51, 51, 51);">属性名称</font>** | **<font style="color:rgb(51, 51, 51);">章节</font>** |
| --- | --- |
| <font style="color:rgb(51, 51, 51);">ConstantValue Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.2</font> |
| <font style="color:rgb(51, 51, 51);">Code Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.3</font> |
| <font style="color:rgb(51, 51, 51);">StackMapTable Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.4</font> |
| <font style="color:rgb(51, 51, 51);">Exceptions Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.5</font> |
| <font style="color:rgb(51, 51, 51);">InnerClasses Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.6</font> |
| <font style="color:rgb(51, 51, 51);">EnclosingMethod Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.7</font> |
| <font style="color:rgb(51, 51, 51);">Synthetic Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.8</font> |
| <font style="color:rgb(51, 51, 51);">Signature Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.9</font> |
| <font style="color:rgb(51, 51, 51);">SourceFile Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.10</font> |
| <font style="color:rgb(51, 51, 51);">SourceDebugExtension Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.11</font> |
| <font style="color:rgb(51, 51, 51);">LineNumberTable Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.12</font> |
| <font style="color:rgb(51, 51, 51);">LocalVariableTable Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.13</font> |
| <font style="color:rgb(51, 51, 51);">LocalVariableTypeTable Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.14</font> |
| <font style="color:rgb(51, 51, 51);">Deprecated Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.15</font> |
| <font style="color:rgb(51, 51, 51);">RuntimeVisibleAnnotations Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.16</font> |
| <font style="color:rgb(51, 51, 51);">RuntimeInvisibleAnnotations Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.17</font> |
| <font style="color:rgb(51, 51, 51);">RuntimeVisibleParameterAnnotations Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.18</font> |
| <font style="color:rgb(51, 51, 51);">RuntimeInvisibleParameterAnnotations Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.19</font> |
| <font style="color:rgb(51, 51, 51);">RuntimeVisibleTypeAnnotations Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.20</font> |
| <font style="color:rgb(51, 51, 51);">RuntimeInvisibleTypeAnnotations Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.21</font> |
| <font style="color:rgb(51, 51, 51);">AnnotationDefault Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.22</font> |
| <font style="color:rgb(51, 51, 51);">BootstrapMethods Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.23</font> |
| <font style="color:rgb(51, 51, 51);">MethodParameters Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.24</font> |
| <font style="color:rgb(51, 51, 51);">Module Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.25</font> |
| <font style="color:rgb(51, 51, 51);">ModulePackages Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.26</font> |
| <font style="color:rgb(51, 51, 51);">ModuleMainClass Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.27</font> |
| <font style="color:rgb(51, 51, 51);">NestHost Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.28</font> |
| <font style="color:rgb(51, 51, 51);">NestMembers Attribute</font> | <font style="color:rgb(51, 51, 51);">§4.7.29</font> |


### <font style="color:rgb(51, 51, 51);">属性对象</font>
<font style="color:rgb(51, 51, 51);">属性表是动态的，新的JDK版本可能会添加新的属性值。每一种属性的数据结构都不相同，所以读取到属性名称后还需要根据属性的类型解析不同属性表中的值。比如</font>`<font style="background-color:rgb(247, 247, 247);">Code Attribute</font>`<font style="color:rgb(51, 51, 51);">中存储了类方法的异常表、字节码指令集、属性信息等重要信息。</font>

<font style="color:rgb(51, 51, 51);"></font>

# <font style="color:rgb(51, 51, 51);">类字节码编辑</font>
## ASM
<font style="color:rgb(51, 51, 51);">Java字节码库允许我们通过字节码库的API动态创建或修改Java类、方法、变量等操作而被广泛使用</font>

<font style="color:rgb(51, 51, 51);">ASM是一种通用Java字节码操作和分析框架，它可以直接以二进制形式修改一个现有的类或动态生成类文件。ASM的版本更新快（</font>`<font style="background-color:rgb(247, 247, 247);">ASM 9.0</font>`<font style="color:rgb(51, 51, 51);">已经支持</font>`<font style="background-color:rgb(247, 247, 247);">JDK 16</font>`<font style="color:rgb(51, 51, 51);">）、</font>[<font style="color:rgb(65, 131, 196);">性能高</font>](https://asm.ow2.io/performance.html)<font style="color:rgb(51, 51, 51);">、功能全，学习成本也相对较高，ASM官方用户手册：</font>[<font style="color:rgb(65, 131, 196);">ASM 4.0 A Java bytecode engineering library</font>](https://asm.ow2.io/asm4-guide.pdf)<font style="color:rgb(51, 51, 51);">。</font>

<font style="color:rgb(51, 51, 51);">ASM提供了三个基于</font>`<font style="background-color:rgb(247, 247, 247);">ClassVisitor API</font>`<font style="color:rgb(51, 51, 51);">的核心API，用于生成和转换类：</font>

1. `<font style="background-color:rgb(247, 247, 247);">ClassReader</font>`<font style="color:rgb(51, 51, 51);">类用于解析class文件或二进制流；</font>
2. `<font style="background-color:rgb(247, 247, 247);">ClassWriter</font>`<font style="color:rgb(51, 51, 51);">类是</font>`<font style="background-color:rgb(247, 247, 247);">ClassVisitor</font>`<font style="color:rgb(51, 51, 51);">的子类，用于生成类二进制；</font>
3. `<font style="background-color:rgb(247, 247, 247);">ClassVisitor</font>`<font style="color:rgb(51, 51, 51);">是一个抽象类，自定义</font>`<font style="background-color:rgb(247, 247, 247);">ClassVisitor</font>`<font style="color:rgb(51, 51, 51);">重写</font>`<font style="background-color:rgb(247, 247, 247);">visitXXX</font>`<font style="color:rgb(51, 51, 51);">方法，可获取捕获ASM类结构访问的所有事件；</font>



![](https://github.com/Y4tacker/JavaSec/raw/main/1.%E5%9F%BA%E7%A1%80%E7%9F%A5%E8%AF%86/ASM%E5%AD%A6%E4%B9%A0/img/asm-core-classes.png)





### 依赖
```plain
<properties>
  <maven.compiler.source>8</maven.compiler.source>
  <maven.compiler.target>8</maven.compiler.target>
  <asm.version>9.3</asm.version>
</properties>
<dependencies>
  <dependency>
    <groupId>org.ow2.asm</groupId>
    <artifactId>asm</artifactId>
    <version>${asm.version}</version>
  </dependency>
  <dependency>
    <groupId>org.ow2.asm</groupId>
    <artifactId>asm-commons</artifactId>
    <version>${asm.version}</version>
  </dependency>
  <dependency>
    <groupId>org.ow2.asm</groupId>
    <artifactId>asm-util</artifactId>
    <version>${asm.version}</version>
  </dependency>
  <dependency>
    <groupId>org.ow2.asm</groupId>
    <artifactId>asm-tree</artifactId>
    <version>${asm.version}</version>
  </dependency>
  <dependency>
    <groupId>org.ow2.asm</groupId>
    <artifactId>asm-analysis</artifactId>
    <version>${asm.version}</version>
  </dependency>

</dependencies>
```

**样本类**

```plain
@Deprecated
public class TestHelloWorld implements Serializable {

    private static final long serialVersionUID = -7366591802115333975L;

    private long id = 1l;

    private String username;

    private String password;

    public String hello(String content) {
        String str = "Hello:";
        return str + content;
    }

    public static void main(String[] args) {
        TestHelloWorld test = new TestHelloWorld();
        String         str  = test.hello("Hello World~");

        System.out.println(str);
    }

    public long getId() {
        return id;
    }

    public void setId(long id) {
        this.id = id;
    }

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getPassword() {
        return password;
    }

    public void setPassword(String password) {
        this.password = password;
    }

    @Override
    public String toString() {
        return "TestHelloWorld{" +
                "id=" + id +
                ", username='" + username + '\'' +
                ", password='" + password + '\'' +
                '}';
    }

}
```

### ClassReader
`<font style="background-color:rgb(247, 247, 247);">ClassReader</font>`<font style="color:rgb(51, 51, 51);">类用于解析类字节码，创建</font>`<font style="background-color:rgb(247, 247, 247);">ClassReader</font>`<font style="color:rgb(51, 51, 51);">对象可传入类名、类字节码数组或者类输入流对象。</font>

<font style="color:rgb(51, 51, 51);">创建完</font>`<font style="background-color:rgb(247, 247, 247);">ClassReader</font>`<font style="color:rgb(51, 51, 51);">对象就会触发字节码解析（解析class基础信息，如常量池、接口信息等），所以可以直接通过</font>`<font style="background-color:rgb(247, 247, 247);">ClassReader</font>`<font style="color:rgb(51, 51, 51);">对象获取类的基础信息</font>

```plain
import org.objectweb.asm.ClassReader;

import java.io.IOException;
import java.util.Arrays;

public class TestByteCode {

    public static void main(String[] args) throws IOException {

        ClassReader classReader = new ClassReader("moon5.fun.sec.ByteCode.TestHelloWorld");

        System.out.println("类名：" + classReader.getClassName() +
                "\n实现接口" + Arrays.toString(classReader.getInterfaces()));


    }

}
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1771919440231-4076a680-b2f1-4699-ab34-59522c307b0a.png)

:::info
注意：

<font style="color:#080808;background-color:#ffffff;">jdk.internal.org.objectweb.asm.ClassReader是jdk自用的，不能使用</font>

<font style="color:#080808;background-color:#ffffff;">org.objectweb.asm.ClassReader是给开发者使用的</font>

<font style="color:#080808;background-color:#ffffff;">要注意不能导错包</font>

:::

### <font style="color:#080808;background-color:#ffffff;">ClassVisitor</font>
<font style="color:rgb(31, 35, 40);">ClassVisitor类是一个抽象类，比较常见的ClassVisitor子类有ClassWriter类（Core API）和ClassNode类（Tree API）</font>

#### <font style="color:rgb(31, 35, 40);">常用方法</font>
<font style="color:rgb(31, 35, 40);">在ClassVisitor类当中，有许多visitXxx()方法，常用的有：visit()、visitField()、visitMethod()和visitEnd()</font>

**<font style="color:rgb(31, 35, 40);">visit</font>**

```plain
    public void visit(int version, int access, String name, String signature, String superName, String[] interfaces) {
        if (this.api < 524288 && (access & 65536) != 0) {
            throw new UnsupportedOperationException("Records requires ASM8");
        } else {
            if (this.cv != null) {
                this.cv.visit(version, access, name, signature, superName, interfaces);
            }

        }
    }
```

**<font style="color:rgb(31, 35, 40);">visitField</font>**

```plain
    public FieldVisitor visitField(int access, String name, String descriptor, String signature, Object value) {
        return this.cv != null ? this.cv.visitField(access, name, descriptor, signature, value) : null;
    }
```

**<font style="color:rgb(31, 35, 40);">visitMethod</font>**

```plain
    public MethodVisitor visitMethod(int access, String name, String descriptor, String signature, String[] exceptions) {
        return this.cv != null ? this.cv.visitMethod(access, name, descriptor, signature, exceptions) : null;
    }
```

**<font style="color:rgb(31, 35, 40);">visitEnd</font>**

```plain
    public void visitEnd() {
        if (this.cv != null) {
            this.cv.visitEnd();
        }

    }
```

| **<font style="color:rgb(31, 35, 40);">方法名</font>** | **<font style="color:rgb(31, 35, 40);">说明</font>** |
| --- | --- |
| <font style="color:rgb(31, 35, 40);">visit</font> | <font style="color:rgb(31, 35, 40);">访问class的头部信息时，version为class版本（编译版本），access为访问修饰符，name为类名称，signature为class的签名，可能是null，superName为超类名称，interfaces为接口的名称</font> |
| <font style="color:rgb(31, 35, 40);">visitAnnotation</font> | <font style="color:rgb(31, 35, 40);">访问class的注解信息时，descriptor为签名描述信息，visible为是否运行时可见</font> |
| <font style="color:rgb(31, 35, 40);">visitAttribute</font> | <font style="color:rgb(31, 35, 40);">访问该类的属性</font> |
| <font style="color:rgb(31, 35, 40);">visitInnerClass</font> | <font style="color:rgb(31, 35, 40);">访问class中内部类的信息，而且这个内部类不一定是被访问类的成员（有可能是一段方法中的匿名内部类或者声明在一个方法中的类等等）。name为内部类的名称，outerName为内部类所在类的名称，innerName为内部类的名称</font> |
| <font style="color:rgb(31, 35, 40);">visitOuterClass</font> | <font style="color:rgb(31, 35, 40);">访问该类的外部类，仅当类具有封闭类时，才必须调用此方法。owner为拥有该类的class名称，name为包含该类的方法的名称，如果该类未包含在其封闭类的方法中，则返回null，descriptor为签名描述信息</font> |
| <font style="color:rgb(31, 35, 40);">visitEnd</font> | <font style="color:rgb(31, 35, 40);">结束访问class时调用</font> |
| <font style="color:rgb(31, 35, 40);">visitField</font> | <font style="color:rgb(31, 35, 40);">访问class中字段的信息，返回一个FieldVisitor用于操作字段相关的信息，access为访问修饰符，name为类名称，signature为class的签名，可能是null，descriptor为描述信息</font> |
| <font style="color:rgb(31, 35, 40);">visitMethod</font> | <font style="color:rgb(31, 35, 40);">访问class中方法的信息，返回一个MethodVisitor用于操作字段相关的信息，access为访问修饰符，name为方法名称，signature为方法的签名，可能是null，descriptor为描述信息，exceptions为异常</font> |
| <font style="color:rgb(31, 35, 40);">visitModule</font> | <font style="color:rgb(31, 35, 40);">访问对应的模块</font> |
| <font style="color:rgb(31, 35, 40);">visitTypeAnnotation</font> | <font style="color:rgb(31, 35, 40);">访问类的签名的注解</font> |
| <font style="color:rgb(31, 35, 40);">visitNestHost</font> | <font style="color:rgb(31, 35, 40);">访问类的nest host；(nest 指的一个共享私有成员变量的包名相同的class集合，nest中有一个host(主类)和多个members(成员类)，jdk11为了提供更大，更广泛的嵌套类型，并且为了补足访问控制检测不足，引进了两个新的class文件属性，nest host 和nest member,nest host中包含了一个nest members列表，用来确定其他静态nest members;nest member中包含了一个nest host属性用来确定它的nesthost;)</font> |
| <font style="color:rgb(31, 35, 40);">visitNestMember</font> | <font style="color:rgb(31, 35, 40);">访问嵌套类的nest member，只有host class被visited时才能调用该方法</font> |


#### <font style="color:rgb(31, 35, 40);">signature参数</font>
<font style="color:rgb(31, 35, 40);">在ClassVisitor的visit()方法、visitField()方法和visitMethod()方法中都带有signature参数。这个signature参数和“泛型”密切相关；换句话说，如果处理的是一个带有泛型信息的类、字段或方法，那么就需要给signature参数提供一定的值；如果处理的类、字段或方法不带有“泛型”信息，那么将signature参数设置为null就可以了。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1771995924296-cc44dc5d-cdc2-4d66-a79b-80932ec065a9.png)



#### 读取类/成员变量/方法信息
```plain
要求
1：解析类的类名，父类，实现接口
2：解析变量修饰符，变量名，描述符，默认值
3：解析方法修饰符，方法名，描述符，抛出的异常
```

```plain
package moon5.fun.sec.ByteCode.ASM;

import org.objectweb.asm.*;

import java.util.Arrays;

public class ClassVisitorTest {

    public static void main(String[] args) throws Exception {

        ClassReader cr = new ClassReader("moon5.fun.sec.ByteCode.TestHelloWorld");

        cr.accept(new ClassVisitor(Opcodes.ASM9) {
            @Override
            public void visit(int version, int access, String name, String signature, String superName, String[] interfaces) {

                System.out.println("类名：" + name +
                        "\t父类：" + superName +
                        "\t实现接口：" + Arrays.toString(interfaces));
                System.out.println("-----------------------------------------");

                super.visit(version, access, name, signature, superName, interfaces);
            }

            @Override
            public FieldVisitor visitField(int access, String name, String descriptor, String signature, Object value) {

                System.out.println("变量修饰符：" + access +
                        "\t变量名：" + name +
                        "\t描述符：" + descriptor +
                        "\t默认值：" + value);

                return super.visitField(access, name, descriptor, signature, value);
            }

            @Override
            public MethodVisitor visitMethod(int access, String name, String descriptor, String signature, String[] exceptions) {

                System.out.println("方法修饰符：" + access +
                        "\t方法名：" + name +
                        "\t描述符：" + descriptor +
                        "\t抛出的异常：" + Arrays.toString(exceptions));

                return super.visitMethod(access, name, descriptor, signature, exceptions);
            }


        },ClassReader.EXPAND_FRAMES);

    }

}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1772005785700-35aa6000-6f13-4e28-be4b-bb3df5a95889.png)

### <font style="color:rgb(31, 35, 40);">ClassWriter</font>
ClassWriter是ClassVisitor的子类。<font style="color:rgb(31, 35, 40);">在使用new关键字创建ClassWriter对象时，推荐使用COMPUTE_FRAMES参数</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1771996350830-e9f0b85b-3de8-4db1-ad5e-9134f224361b.png)

这两个参数是在用ASM动态生成字节码时，必须告诉ASM：计算工作（计算栈大小，计算栈帧）是由自己手动写的还是ASM自动算好的

**COMPUTE_MAXS:** 自动计算操作数栈（Operand Stack）的最大深度和局部变量表（Local Variables）的大小

**COMPUTE_FRAMES: **它包含了 COMPUTE_MAXS 的功能，**并且** 还会帮你计算 **Stack Map Frames（栈映射帧）**。

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1771996363240-d62693c2-b8ad-49b6-bb7c-44a97efe7c96.png)

flags参数可选值有：0，<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">ClassWriter.COMPUTE_MAXS，ClassWriter.COMPUTE_FRAMES，0表示不会自动计算任何东西</font>



#### 示例：class文件转ASM代码
```plain
package moon5.fun.sec.ByteCode.ASM;

import org.objectweb.asm.ClassReader;
import org.objectweb.asm.util.Printer;

import org.objectweb.asm.util.ASMifier;
import org.objectweb.asm.util.Textifier;
import org.objectweb.asm.util.TraceClassVisitor;

import java.io.*;

public class ASMPrint {
    public static void main(String[] args) throws IOException {
        
        String className = "moon5.fun.sec.ByteCode.TestHelloWorld";

        int parsingOptions = ClassReader.SKIP_FRAMES | ClassReader.SKIP_DEBUG;
        boolean asmCode = true;

        Printer printer = new ASMifier();
        PrintWriter printWriter = new PrintWriter(System.out, true);
        TraceClassVisitor traceClassVisitor = new TraceClassVisitor(null, printer, printWriter);
        
        new ClassReader(className).accept(traceClassVisitor, parsingOptions);
    }
}

```



#### <font style="color:rgb(51, 51, 51);">修改方法名称/方法修饰符</font>
```plain
1：修改hello方法的方法名为hi，修饰符为private
```

```plain
package moon5.fun.sec.ByteCode.ASM;

import org.apache.commons.io.FileUtils;
import org.objectweb.asm.*;

import java.io.File;

import static org.objectweb.asm.Opcodes.ACC_PRIVATE;

/**
 * 修改hello方法的方法名为hi，修饰符为private
 */
public class EditMethod {

    public static void main(String[] args) throws Exception {

        ClassReader cr = new ClassReader("moon5.fun.sec.ByteCode.TestHelloWorld");
        ClassWriter cw = new ClassWriter(cr, ClassWriter.COMPUTE_FRAMES);

        cr.accept(new ClassVisitor(Opcodes.ASM9,cw) {
            @Override
            public void visit(int version, int access, String name, String signature, String superName, String[] interfaces) {
                super.visit(version, access, name, signature, superName, interfaces);
            }

            @Override
            public MethodVisitor visitMethod(int access, String name, String descriptor, String signature, String[] exceptions) {

                if (name.equals("hello")) {
                    return super.visitMethod(ACC_PRIVATE, "hi", descriptor, signature, exceptions);
                }
                return super.visitMethod(access, name, descriptor, signature, exceptions);
            }
        },ClassReader.EXPAND_FRAMES);

        String filePath = "src/main/java/moon5/fun/sec/ByteCode/ASM/TestHelloWorld.class";
        byte[] byteArray = cw.toByteArray();
        FileUtils.writeByteArrayToFile(new File(filePath),byteArray);

    }

}
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1772008729243-1068667d-50d3-48da-bf0c-190231adde07.png)



### <font style="color:rgb(31, 35, 40);">FieldVisitor</font>
<font style="color:rgb(31, 35, 40);">通过调用</font>`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">ClassVisitor</font>`<font style="color:rgb(31, 35, 40);">类的</font>`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">visitField()</font>`<font style="color:rgb(31, 35, 40);">方法，会返回一个</font>`<font style="color:rgb(31, 35, 40);background-color:rgba(129, 139, 152, 0.12);">FieldVisitor</font>`<font style="color:rgb(31, 35, 40);">类型的对象。</font>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1771998235469-f27367ad-f16f-4218-9a0e-70f9c1ba65a9.png)

```plain
package moon5.fun.sec.ByteCode;

import org.objectweb.asm.*;

import java.io.FileOutputStream;
import java.io.IOException;


public class TestByteCode {
    public static void main(String[] args) throws IOException {

        ClassWriter classWriter = new ClassWriter(0);

        //定义类
        classWriter.visit(Opcodes.V1_8, Opcodes.ACC_PUBLIC, "Test",null,"moon5/fun/sec/ByteCode/ASM",null);

        //定义字段
        FieldVisitor fieldVisitor = classWriter.visitField(Opcodes.ACC_PUBLIC | Opcodes.ACC_STATIC, "a", "I", null, 1);

        //结束字段访问
        fieldVisitor.visitEnd();

        //结束类访问
        classWriter.visitEnd();

        //生成class文件
        byte[] byteArray = classWriter.toByteArray();
        FileOutputStream fos = new FileOutputStream("src/main/java/moon5/fun/sec/ByteCode/ASM/Test.class");
        fos.write(byteArray);
        fos.close();


    }
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1772000115014-91b5afad-2439-4a1f-803b-9e4f9fb6fd58.png)

**visitXxx方法调用顺序**

```plain
(
 visitAnnotation |  //生成注解
 visitTypeAnnotation |
 visitAttribute
)*
visitEnd
```

### <font style="color:rgb(31, 35, 40);">MethodVisitor</font>
**visit方法调用顺序**

```plain
[
    visitCode
    (
        visitFrame |
        visitXxxInsn |
        visitLabel |
        visitTryCatchBlock
    )*
    visitMaxs
]
visitEnd
```



#### 修改类方法
<font style="color:rgb(51, 51, 51);">实现以下两个需求：</font>

1. <font style="color:rgb(51, 51, 51);">在原业务逻辑执行前打印出该方法的参数值；</font>
2. <font style="color:rgb(51, 51, 51);">修改该方法的返回值；</font>

<font style="color:rgb(51, 51, 51);">原业务逻辑：</font>

```java
public String hello(String content) {
   String str = "Hello:";
   return str + content;
}
```

<font style="color:rgb(51, 51, 51);">修改之后的业务逻辑代码：</font>

```java
public String hello(String content) {
    System.out.println(content);
    String var2 = "moon";

    String str = "Hello:";
    String var4 = str + content;

    System.out.println(var4);
    return var2;
}
```

```java
package moon5.fun.sec.ByteCode.ASM;

import org.apache.commons.io.FileUtils;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.AdviceAdapter;

import java.io.File;
import java.lang.reflect.Method;

public class MethodVisitorTest {

    public static void main(String[] args) throws Exception {

        ClassReader cr = new ClassReader("moon5.fun.sec.ByteCode.TestHelloWorld");
        ClassWriter cw = new ClassWriter(cr, ClassWriter.COMPUTE_FRAMES);

        cr.accept(new ClassVisitor(Opcodes.ASM9,cw) {
            @Override
            public MethodVisitor visitMethod(int access, String name, String descriptor, String signature, String[] exceptions) {
                //只修改hello方法
                if (name.equals("hello")) {
                    MethodVisitor mv = super.visitMethod(access, name, descriptor, signature, exceptions);
                    //AdviceAdapter 是 ASM 提供的一个非常强大的工具类，专门用于在方法的“入口”和“出口”插入代码。
                    return new AdviceAdapter(api, mv, access, name, descriptor) {
                        //存放新变量索引
                        int newArgIndex;
                        //使用Type工具返回String类型在ASM中的描述符对象(Ljava/lang/String;)
                        private final Type stringType = Type.getType(String.class);
                        @Override
                        protected void onMethodEnter() {
                            //打印方法的第一个参数

                            //获取 System.out 静态字段
                            //栈变化: [] -> [System.out]
                            mv.visitFieldInsn(GETSTATIC, "java/lang/System", "out", "Ljava/io/PrintStream;");

                            //加载局部变量表索引为1的变量
                            //对于非静态方法：index 0 是 this，index 1 是第一个参数
                            //栈变化: [System.out] -> [System.out, arg1]
                            mv.visitVarInsn(ALOAD, 1);

                            // 消耗栈顶两个元素(out对象, arg1参数)，无返回值(V)
                            //栈变化: [System.out, arg1] -> []
                            mv.visitMethodInsn(INVOKEVIRTUAL,"java/io/PrintStream", "println", "(Ljava/lang/String;)V", false);

                            //在局部变量表中申请一个新的空闲位置
                            //newLocal 是 AdviceAdapter 特有的辅助方法，能防止覆盖原有变量
                            newArgIndex = newLocal(stringType);

                            //将常量字符串压入栈顶
                            //栈变化: [] -> ["moon"]
                            mv.visitLdcInsn("moon");

                            //将栈顶字符串存入刚才申请的局部变量位置
                            //栈变化: ["moon"] -> []
                            //此时局部变量表中：LocalVariableTable[newArgIndex] = "moon"
                            storeLocal(newArgIndex, stringType);
                        }

                        @Override
                        protected void onMethodExit(int opcode) {
                            //复制栈顶元素
                            // 因为后面的 storeLocal 会消耗掉一个值，为了不丢失返回值（或者为了打印它），我们需要复制一份
                            //栈变化 [string] -> [string, string]
                            dup();

                            //申请一个新的局部变量位置用于暂存返回值
                            int retrunValueIndex = newLocal(stringType);

                            //将栈顶的值存入新的局部变量
                            //栈变化 [string, string] -> [string]
                            storeLocal(retrunValueIndex,stringType);

                            //打印hello方法新的返回值
                            mv.visitFieldInsn(GETSTATIC,"java/lang/System","out", "Ljava/io/PrintStream;");
                            mv.visitVarInsn(ALOAD, retrunValueIndex);
                            mv.visitMethodInsn(INVOKEVIRTUAL,"java/io/PrintStream","println","(Ljava/lang/String;)V",false);

                            //替换返回值，返回var2
                            //压入在onMethodEnter创建的值到栈顶
                            loadLocal(newArgIndex);

                            //强制返回栈顶元素（引用类型）
                            mv.visitInsn(ARETURN);
                        }
                    };
                }
                return super.visitMethod(access, name, descriptor, signature, exceptions);
            }
        }, ClassReader.EXPAND_FRAMES);

        String filePath = "src/main/java/moon5/fun/sec/ByteCode/ASM/TestHelloWorld.class";
        byte[] byteArray = cw.toByteArray();
        FileUtils.writeByteArrayToFile(new File(filePath),byteArray);

        MethodClassLoader mc = new MethodClassLoader(byteArray);
        Class<?> testHelloWorld = mc.findClass("moon5.fun.sec.ByteCode.TestHelloWorld");
        Object o = testHelloWorld.newInstance();
        Method method = testHelloWorld.getMethod("hello", String.class);
        method.invoke(o, "moon");


    }

    static class MethodClassLoader extends ClassLoader {

        private byte[] bytes;

        public MethodClassLoader(byte[] bytes) {
            this.bytes = bytes;
        }

        @Override
        protected Class<?> findClass(String name) throws ClassNotFoundException {
            return defineClass(name, bytes, 0, bytes.length);
        }
    }

}


```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1772089212249-b26bc4b7-60a9-43f3-bde3-2032ffb795bc.png)
