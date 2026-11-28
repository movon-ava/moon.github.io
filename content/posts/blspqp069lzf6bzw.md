---
title: "工厂模式"
slug: blspqp069lzf6bzw
doc_id: 260086571
category: "安全开发"
path: "安全开发 / 设计模式"
created: 2026-03-08 03:13
updated: 2026-03-08 04:34
words: 3026
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/blspqp069lzf6bzw
---
# 简单工厂模式
## 定义
<font style="color:rgb(77, 77, 77);">简单工厂模式是属于创建型模式，又叫做静态工厂方法（</font><font style="color:rgb(78, 161, 219) !important;">Static</font><font style="color:rgb(77, 77, 77);"> Factory Method）模式，但不属于23种GOF设计模式之一。简单工厂模式提供一个创建对象实例的功能，而无需关心其具体的实现。被创建实例的类型可以是接口，抽象类，也可以是具体的类。简单工厂模式是工厂模式家族中最简单实用的模式，可以理解为不同工厂模式的一个特殊实现</font>

<font style="color:rgb(77, 77, 77);"></font>

> + **<font style="color:rgba(0, 0, 0, 0.75);"> 1.定义一个工厂类，他可以根据参数的不同返回不同类的实例，被创建的实例通常都具有共同的父类</font>**
> + <font style="color:rgba(0, 0, 0, 0.75);">在简单工厂模式中用于被创建实例的方法通常为</font>[**<font style="color:rgb(78, 161, 219);">静态(static)方法</font>**](https://baike.baidu.com/item/%E9%9D%99%E6%80%81%E6%96%B9%E6%B3%95)<font style="color:rgba(0, 0, 0, 0.75);">,因此简单工厂模式又被成为</font>**<font style="color:rgba(0, 0, 0, 0.75);">静态工厂方法(Static Factory Method)</font>**
> + <font style="color:rgba(0, 0, 0, 0.75);">需要什么，只需要传入一个正确的参数，就可以获取所需要的对象，而无需知道其实现过程</font>
> + **<font style="color:rgba(0, 0, 0, 0.75);">例如，我开一家网店，我需要根据不同的获得来选定折扣，返利，最终确定商品的成交的价格。这时候，网店就可以看做工厂（Factory），而商品价格就是产品（Product），折扣率、是否返现就是参数，工厂可以根据参数的不同来返回不同的商品价格，这就是简单工厂模式</font>**
>

<font style="color:rgb(77, 77, 77);"></font>

## <font style="color:rgb(77, 77, 77);">结构和实现</font>
![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1772940383125-617a1ef1-997a-455b-b870-0e1b035b0374.png)

利用简单工厂模式来设计一个根据折扣，返利来决定价格的收银系统



**父类**

```java
abstract class CashSuper {

    abstract double acceptCash(double money);

}
```

**原价类**

```java
//普通类，原价
public class CashNormal extends CashSuper{
    @Override
    double acceptCash(double money) {
        return money;
    }
}
```

**折扣类**

```java
//折扣类
public class CashRebate extends CashSuper {

    private double rebate = 1d;

    public CashRebate(double rebate) {
        this.rebate = rebate;
    }

    @Override
    double acceptCash(double money) {
        return money * rebate;
    }
}

```

**满减类**

```java
//满减类,每满300减100
public class CashReturn extends CashSuper {

    private double moneyCondition = 0d;

    private double moneyReturn = 0d;

    public CashReturn(double moneyCondition, double moneyReturn) {
        this.moneyCondition = moneyCondition;
        this.moneyReturn = moneyReturn;
    }


    @Override
    double acceptCash(double money) {

        double result = money;

        if (money > moneyCondition) {
            result = money - Math.floor(money / moneyCondition) * moneyReturn;
        }

        return result;
    }
}
```

**工厂类**

```java
//工厂类
public class CashFactroy {

    public static CashSuper createCashAdacept(String type) {

        return switch (type) {
            case "原价" -> new CashNormal();
            case "八折" -> new CashRebate(0.8);
            case "满300减100" -> new CashReturn(300, 100);
            default -> throw new IllegalStateException("Unexpected value: " + type);
        };

    }

}
```

**测试类**

```java
public class SimpleFactoryTrest {

    public static void main(String[] args) {

        Scanner scanner = new Scanner(System.in);

        System.out.println("请输入用户购买商品的总价格：");
        double money = scanner.nextDouble();

        System.out.println("请输入对应的优惠：");
        System.out.println("原价      八折     满300减100");
        String choice = scanner.next();

        CashSuper cashSuper = CashFactroy.createCashAdacept(choice);

        System.out.println("优惠后的价格为：");
        System.out.println(cashSuper.acceptCash(money));

    }

}
```

## 优缺点及适用环境
**简单工厂模式的优点**

（1）工厂类包含必要的逻辑判断，可以决定在什么时候创建哪一个产品的实例。客户端可以免除直接创建产品对象的职责

（2）客户端无需知道所创建具体产品的类名，只需知道参数即可

（3）也可以引入配置文件，在不修改客户端代码的情况下更换和添加新的具体产品类。



**简单工厂模式的缺点**

（1）工厂类集中了所有产品的创建逻辑，职责过重，一旦异常，整个系统将受影响

（2）使用简单工厂模式会增加系统中类的个数(引入新的工厂类)，增加系统的复杂度和理解难度

（3）系统扩展困难，一旦增加新产品不得不修改工厂逻辑，在产品类型较多时，可能造成逻辑过于复杂

（4）简单工厂模式使用了static工厂方法，造成工厂角色无法形成基于继承的等级结构。



**简单工厂模式的适用环境**

(1)工厂类负责创建对的对象比较少，因为不会造成工厂方法中的业务逻辑过于复杂

(2)客户端只知道传入工厂类的参数，对如何创建对象不关心
