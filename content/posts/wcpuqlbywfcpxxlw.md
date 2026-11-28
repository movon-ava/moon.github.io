---
title: "策略模式"
slug: wcpuqlbywfcpxxlw
doc_id: 260235753
category: "安全开发"
path: "安全开发 / 设计模式"
created: 2026-03-08 23:57
updated: 2026-03-09 06:34
words: 2279
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/wcpuqlbywfcpxxlw
---
# 定义
 策略设计模式是一种行为型设计模式，它允许在运行时根据不同的情况选择算法或策略。  
这种模式提供了一种灵活的方法来改变算法或策略，而无需修改代码。  

>  策略模式（Strategy Pattern）**的核心思想是：**定义一系列算法，将它们一个个封装起来，并且使它们可以互相替换。** 简单来说，就是“面对同一个问题，提供多种不同的解决办法，并在运行时决定使用哪一种”。
>

这个模式主要由三个角色组成：Context（上下文）、Strategy（策略）和 ConcreteStrategy（具体策略）。

> **Context（上下文）：**它是包含了一个Strategy接口的引用，用来调用具体策略的方法。上下文可以根据需要改变策略。
>
> **Strategy（策略）：**它是一个接口，定义了一个算法族，这些算法可以相互替换。具体策略可以实现这个接口，这样就可以提供不同的实现方式。
>
> **ConcreteStrategy（具体策略）：**它是具体的策略实现，实现了策略接口中定义的方法。每个具体策略都实现了一种算法。
>

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773015104125-874db213-90df-42a1-a52b-1238014d3576.png)



# 实现
## 普通实现


>  假设有一个在线支付系统，支持多种支付方式，如支付宝、微信支付、银联支付等。为了方便用户选择支付方式，系统提供了一个支付方式选择页面，用户可以在该页面选择一种支付方式并进行支付。  
>

**定义策略接口**

```java
/**
 * 策略接口
 */
public interface Strategy {
    //支付
    void pay(double money);

}
```

**定义具体的策略实现**

```java
/*
* 支付宝支付策略
* */
public class AlipayStrategy implements Strategy{
    @Override
    public void pay(double money) {
        System.out.println("使用了支付宝支付了" + money);
    }
}

/*
* 微信支付策略
* */
public class WeChatStrategy implements Strategy {
    @Override
    public void pay(double money) {
        System.out.println("使用微信支付了" + money);
    }
}


/*
* 银联支付策略
* */
public class UnionPayStrategy implements Strategy{
    @Override
    public void pay(double money) {
        System.out.println("使用银联支付了" + money);
    }
}

```

**定义策略上下文**

```java
/*
* 定义策略上下文
* */
public class StrategyContext {

    //定义策略集合
    Map<String, Strategy> strategyMap = new HashMap<>();

    //通过无参构造来初始化策略集合
    public StrategyContext() {
        strategyMap.put("zfg", new AlipayStrategy());
        strategyMap.put("wx", new WeChatStrategy());
        strategyMap.put("yl", new UnionPayStrategy());
    }

    /**
     * 根据支付类型返回对应策略
     * @param type 支付类型
     * @return 具体策略
     */
    public Strategy getStrategy(String type) {
        return strategyMap.get(type);
    }
}

```

**测试类**

```java
public class StrategyTest {

    public static void main(String[] args) {

        //创建策略上下文对象
        StrategyContext strategyContext = new StrategyContext();

        Scanner scanner = new Scanner(System.in);

        System.out.println("请选择支付方式");
        System.out.println("zfg     wx      yl");
        String payType = scanner.next();
        //获取所选支付方式对应的策略
        Strategy strategy = strategyContext.getStrategy(payType);

        System.out.println("请输入要支付的金额：");
        double payMoney = scanner.nextDouble();
        //调用对应的策略实现
        strategy.pay(payMoney);

    }

}
```



# 优缺点
**优点**

+ 遵循开闭原则 (OCP)：新增策略/算法时，只需新增一个具体实现类，无需修改原有上下文或客户端代码，系统扩展性极强。
+ 消除多重条件分支：完美替代业务逻辑中臃肿的 if-else 或 switch-case 语句，大幅降低代码圈复杂度，提升可读性。
+ 算法自由切换：将算法的定义与使用分离，上下文（Context）可在运行时根据外部条件动态切换具体的策略行为。
+ 高内聚与高可测试性：每种具体策略封装了独立的算法细节，互不干扰，非常便于编写独立的单元测试。



**缺点**

+ 类数量膨胀：每一种具体策略都需要声明为一个独立的类。若业务策略极其丰富，会导致系统中类的绝对数量急剧增加（可结合享元模式或混合策略缓解）。
+ 客户端必须知晓所有策略：调用方（或策略工厂）必须了解各策略的区别，才能进行正确的实例化与分配。这使得上层模块对策略的具体实现存在一定的感知（可结合注解+反射自动注册或配置文件来解耦）。
