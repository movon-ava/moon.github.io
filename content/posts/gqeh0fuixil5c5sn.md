---
title: "责任链模式"
slug: gqeh0fuixil5c5sn
doc_id: 260635102
category: "安全开发"
path: "安全开发 / 设计模式"
created: 2026-03-11 06:13
updated: 2026-03-11 12:07
words: 5923
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/gqeh0fuixil5c5sn
---
责任链模式定义：使多个对象都有机会处理请求，从而避免请求的发送者和接收者之间的耦合关系。将这些对象连成一条链，并沿着这条链传递该请求，知道有一个对象处理它为止

 它通过将请求沿着一条处理链传递，直到某个对象处理它为止。这种模式的核心思想是 **解耦请求的发送者和接收者**，使多个对象都有机会处理请求，避免请求发送者与具体处理者之间的紧耦合。  

# 问题的提出
假设你正在为一家公司开发一个OA（办公自动化）系统，其中一个核心功能是**处理员工的出差报销申请**。

公司的审批规则如下：

+ 报销金额 **≤ 1000元**，由**直属主管（Manager）**审批即可。
+ 报销金额 **> 1000元 且 ≤ 5000元**，主管审批不了，需要提交给**部门总监（Director）**审批。
+ 报销金额 **> 5000元**，总监也审批不了，需要提交给**总经理（CEO）**亲自审批。



# 责任链设计模式
由于要用一系列类来处理一个请求，这些类之间就是一个松散的耦合，而唯一的联系就是类之间共同处理的请求。

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773212168507-948a121a-6404-493a-ac22-cefe53c488bf.png)



## 关键角色
+ 抽象处理者角色：定义一个处理请求的接口或者抽象类。可以定义一个方法，以设定和返回对下一节点的引用
+ 具体处理者角色：具体处理者接收到请求后，可以选择奖请求处理完毕，或者将请求传递给下一节点
+ 客户角色：负责形成具体处理者的节点功能链，并传递初始请求



## 示例代码
请求类

```plain
//请求类
public class Request {

    int day;

    public Request(int day) {
        this.day = day;
    }
}
```

抽象处理者类

```plain
public abstract class Handler {

    //定义后继处理者变量
    private Handler next;

    public void setNext(Handler next) {
        this.next = next;
    }

    public Handler getNext() {
        return next;
    }

    //定义抽象请求方法，判断请求是否被处理
    public abstract boolean handler(Request req);
}
```

具体处理者--组长类

```plain
//组长类
public class ZuZhang extends Handler{
    //最大处理天数
    static int limit = 1;

    @Override
    public boolean handler(Request req) {
        if (req.day <= limit) {
            System.out.println("zuzhang agrees the request");
            return true;
        }
        return getNext().handler(req);
    }
}

```

具体处理者--主任类

```plain
//主任类
public class ZhuRen extends Handler{
    static int limit = 2;
    @Override
    public boolean handler(Request req) {
        if (req.day <= limit) {
            System.out.println("zhuren agress the request");
            return true;
        }
        return getNext().handler(req);
    }
}
```

具体处理者--经理类

```plain
//经理类
public class JingLi extends Handler {
    @Override
    public boolean handler(Request req) {
        System.out.println("jingli agress the request");
        return true;
    }
}
```

客户角色类

```plain
//定义客户角色
public class Client {

    private Handler one = new ZuZhang();
    private Handler two = new ZhuRen();
    private Handler three = new JingLi();

    //定义整体责任链
    public void createChain() {
        one.setNext(two);
        two.setNext(three);
    }

    //定义初始请求
    public void handler(Request req) {
        one.handler(req);
    }

}
```

测试类

```plain
public class Test {
    public static void main(String[] args) {
        //初始请求
        Request request = new Request(3);
        Client client = new Client();
        //创建责任链
        client.createChain();
        //给定初始请求
        client.handler(request);
    }
}
```

## 反射技术
上述的责任链是固定的，如果需求发生变化，就需要在客户角色类中添加或删除节点，不易于维护。我们可以通过“配置文件+反射”技术来达到不修改程序，又能满足需求



**配置文件格式**

在本包中添加，键为chain，值为各个节点类的全限定名，由逗号分隔，顺序为责任链节点对象的顺序

```plain
chain = moon5.fun.designMode.ResponsibilityChain.ZuZhang,moon5.fun.designMode.ResponsibilityChain.ZhuRen,moon5.fun.designMode.ResponsibilityChain.JingLi
```

**修改后的客户角色类**

```plain
package moon5.fun.designMode.ResponsibilityChain;

import java.io.FileInputStream;
import java.io.InputStream;
import java.util.Properties;

//定义客户角色
public class Client {

    private Handler[] handlers;

    public void createChain() throws  Exception {
        //读取配置文件
        InputStream rs = this.getClass().getResourceAsStream("/config.txt");
        if (rs == null) {
            throw new RuntimeException("找不到配置文件");
        }
        Properties p = new Properties();
        p.load(rs);

        //获取所有责任链
        String chains = p.getProperty("chain");
        String unit[] = chains.split(",");

        //初始化责任链数组
        int len = unit.length;
        handlers = new Handler[len];

        //利用反射初始化所有责任链对象
        for (int i = 0; i < unit.length; i++) {
            handlers[i] = (Handler) Class.forName(unit[i]).newInstance();
        }

        //设置节点前后关系
        for (int n = 0; n < unit.length - 1; n++) {
            handlers[n].setNext(handlers[n + 1]);
        }

        rs.close();
    }

    public void handler(Request req) {
        handlers[0].handler(req);
    }

}

```

## 回调技术
回调技术简单来说就是类对象方法之间相互调用，利用回调技术也能实现责任链模式

### 同步回调
模拟Tomcat Servlet Filter

**1：定义request和response**

```plain
//模拟请求
public class Request {
    public Request() {
    }
    public String request = "请求数据";
}


//模拟响应
public class Response {
    public Response() {}
    public String response = "响应数据";
}
```

**2：定义抽象过滤接口**

```plain
public interface Filter {
    void doFilter(Request req, Response rep, FilterChain chain);
}
```

**3：定义过滤器链**

```plain
public class FilterChain {
    //定义责任链集合
    private List<Filter> filters = new ArrayList<>();
    //定义当前节点索引
    private int index;

    //链式调用添加Filter
    public FilterChain addFilter(Filter filter) {
        filters.add(filter);
        return this; //返回本身，方便回调
    }

    public void chainDoFilter(Request req, Response rep) {
        //如果节点索引是最后一个，结束回调
        if (index == filters.size()) {
            System.out.println("回调结束");
            return;
        }

        //获取当前filter
        Filter filter = filters.get(index);
        index++;

        //执行当前filter，并将链条对象传进去
        filter.doFilter(req, rep, this);
    }


}
```

**4：定义具体过滤器--日志过滤器，安全过滤器**

```plain
//日志过滤器
public class LogFilter implements Filter{
    @Override
    public void doFilter(Request req, Response rep, FilterChain chain) {
        //前置处理：请求进入时
        System.out.println("记录请求日志");

        //回调链条，放行给下一个过滤器
        chain.chainDoFilter(req, rep);

        //后置处理，响应回去时
        System.out.println("记录响应日志");
    }
}
```

```plain

//安全过滤器
public class AuthFilter implements Filter{
    @Override
    public void doFilter(Request req, Response rep, FilterChain chain) {
        System.out.println("检验token是否合法");
        chain.chainDoFilter(req, rep);
        System.out.println("为响应头添加安全跨域标识");
    }
}

```

**5：测试类**

```plain
public class Client {

    public static void main(String[] args) {
        //定义请求和响应对象
        Request req = new Request();
        Response rep = new Response();
        //定义过滤器对象
        Filter logFilter = new LogFilter();
        Filter authFilter = new AuthFilter();
        //定义过滤器链对象
        FilterChain chain = new FilterChain();
        //添加过滤器
        chain.addFilter(logFilter);
        chain.addFilter(authFilter);
        //执行过滤
        chain.chainDoFilter(req, rep);}
}
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773229550070-d10d995e-8a36-4a11-8a92-f171ec66f182.png)

### 异步回调
同步回调如果具体处理者花费的时间太多，那么程序就不能执行其他功能了，我们可以通过多线程技术来实现异步回调，即可解决这个问题



主要修改过滤器链并添加线程类

**过滤器链**

```plain
package moon5.fun.designMode.ResponsibilityChain.filter;

import java.util.ArrayList;
import java.util.List;

public class FilterChain2 {

    private List<Filter> filters = new ArrayList<>();
    private  int index;

    public FilterChain2 addFilter(Filter filter) {
        filters.add(filter);
        return this;
    }

    public void chainDoFilter(Request req, Response rep) {
        if (index == filters.size()) {
            System.out.println("回调结束");
            return;
        }

        Filter filter = filters.get(index);
        index++;

        //开启线程
        MyThread myThread = new MyThread(req, rep, filter, this);
        myThread.start();
    }

}

```

**线程类**

```plain
package moon5.fun.designMode.ResponsibilityChain.filter;

public class MyThread extends Thread{
    Request req;
    Response rep;
    Filter filter;
    FilterChain2 fc;

    public MyThread(Request req,  Response rep, Filter filter, FilterChain2 fc) {
        this.fc = fc;
        this.rep = rep;
        this.filter = filter;
        this.req = req;
    }

    public void run() {
        filter.doFilter(req, rep, fc);
    }
}

```

**模拟请求超时，查看程序是否能正常运行**

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773230781419-15bf35d5-40fa-41be-8954-7d08d7325504.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773230793286-2bd53d76-fb0e-4eaf-b41d-130cd5f65763.png)![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1773230800557-01658e6a-66ff-4b61-b136-46f0b65da92d.png)
