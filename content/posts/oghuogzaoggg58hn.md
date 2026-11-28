---
title: "洞态IAST源码分析"
slug: oghuogzaoggg58hn
doc_id: 272684015
category: "运行时安全"
path: "运行时安全 / IAST"
created: 2026-06-05 03:41
updated: 2026-06-08 02:14
words: 3730
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/oghuogzaoggg58hn
---
# IAST简介
在分析之前，我们需要了解下什么是IAST，IAST是干什么的

根据官方文档的描述，IAST 相当于 DAST 和 SAST 的组合，是一种相互关联的运行时安全检测技术。 它通过使用部署在 Web 应用程序上的 Agent 来监控运行时发送的流量并分析流量流以实时识别安全漏洞。

 

**IAST 能提供更高的测试准确性,并详细的标注漏洞在应用程序代码中的确切位置，来帮助开发人员达到实时修复。**

IAST检测工具分为被动式IAST和主动式IAST，洞态IAST就属于被动式IAST



## 被动式IAST
原理：需要在安全测试环境中使用 Agent 对应用程序进行监控。它将利用功能测试如：`输入`、`请求`、`数据库访问`等来收集的数据后进行漏洞分析，因此**不需要主动运行专门的攻击测试**。

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780819109887-c788e863-0300-4cd1-9477-11365cd785ad.png)

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780819289979-53be1805-828d-46fc-848c-6afc515c4228.png)

+ 【不信任数据采集】：首先将采集到的数据放到一个数据池子中，定义为污点池。
+ 【不信任数据预处理】：接着从污点池里依定义的规则 hook 到函数的入参和出参。
+ 【不信任数据传播图】：将污点池中的数据以树形结构串连起来形成传播图。
+ 【不信任调用链查找】：最后以能够触达危险函数的链路即判定漏洞存在。

## 主动式IAST
原理：将 DAST 解决方案（Web 扫描器）和在应用程序服务器内部的 Agent 相结合, Agent 将根据 Web 扫描器提供的功能验证现有漏洞。

相当于输入URL就开始扫描，把攻击测试的payload也嵌入在IAST里了的意思

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780819195403-a70a2147-28fb-447e-94fc-7db53cd6159d.png)



# 环境部署
## server安装
环境使用jdk11，可以通过ubuntu自带的版本管理工具来管理自己服务器中的java版本

```plain
update-alternatives --config java
```

测试环境利用Docker部署，生产环境中需要通过k8s部署

```plain
git clone https://github.com/HXSecurity/DongTai.git
git pull#更新代码
cd DongTai/deploy/docker-compose/
```

安装时需要强制指定版本，否则拉取的镜像版本不对应

```plain
./dtctl install -v 1.15.0
```

需要改一下安装脚本中的docker-compose版本校验逻辑

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780821779488-94994062-2eba-493c-940d-170d00af569f.png)

修改成

```plain
check_docker_compose() {
  Info "Checking docker-compose service status..."

  # 检查 docker-compose 是否安装
  if ! command -v docker-compose >/dev/null 2>&1; then
    Error "docker-compose not installed."
    exit 1
  fi

  # 获取版本号字符串
  RAW_VER=$(docker-compose --version | grep -Eo 'v?[0-9]+\.[0-9]+\.[0-9]+(-[0-9]+)?')

  if [ -z "$RAW_VER" ]; then
    Error "Could not detect docker-compose version."
    exit 1
  fi

  # 清洗版本号：去掉前缀 v 和后缀 -xxx
  CLEAN_VER=$(echo "$RAW_VER" | sed -E 's/^v//' | cut -d'-' -f1)

  # 目标最低版本
  REQUIRED_VER="2.1.0"

  # 版本比较（CLEAN_VER >= REQUIRED_VER）
  if [ "$(printf '%s\n' "$REQUIRED_VER" "$CLEAN_VER" | sort -V | head -n1)" = "$REQUIRED_VER" ]; then
    Info "docker-compose version is $CLEAN_VER (OK)"
  else
    Error "docker-compose version $CLEAN_VER is too low. Please install version >= $REQUIRED_VER: https://github.com/docker/compose"
    exit 1
  fi
}

```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780823855928-22a2193c-ad99-436c-b97e-968767a02fe6.png)

部署成功后通过指定的port进行访问就可以了

+  默认账号及密码: `admin` / `admin`; 

添加Agent

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780824573762-e09e170d-65dd-4d72-988c-9ba07e4d5c7c.png)

## openrasp测试
为了验证OpenRASP的漏洞检测效果，或者IAST工具的漏洞检测能力，openRASP提供了多个测试用例，覆盖常见高危漏洞。

[https://rasp.baidu.com/doc/install/testcase.html](https://rasp.baidu.com/doc/install/testcase.html)

我们用这个测试用例去测试洞态IAST的效果

先安装Tomcat，洞态IAST只支持Tomcat 8/9，所以别装错了

去下面的链接下载openrasp测试用例，这里就下载vulns.war这个主要web漏洞的war包

[https://github.com/baidu-security/openrasp-testcases/releases](https://github.com/baidu-security/openrasp-testcases/releases)

把vulns.war放到tomcat的web目录，也就是webapps目录

然后配置agent.jar：[https://doc.dongtai.io/docs/getting-started/agent/install-java-agent](https://doc.dongtai.io/docs/getting-started/agent/install-java-agent)



停止 Tomcat，进入 Tomcat 根目录，新建文件夹 iast-tool，将下载的 agent.jar 放到 iast-tool 目录下。

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780825133680-fb677569-1748-4caa-8c05-502c040e0f5b.png)

在 tomcat/bin/catalina.sh，if [ "$1" = "debug" ]; 前面一行添加以下内容：

```plain
if [ "$1" = "start" -o "$1" = "run" ]; then
JAVA_OPTS="-javaagent:/${CATALINA_HOME}/iast-tool/dongtai-agent.jar ${JAVA_OPTS}"
fi
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780825508181-9664f6db-cfff-4bb0-b6d8-5930257ef14a.png)

启动Tomcat服务器

```plain
./bin/catalina.sh start
```

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780825311103-e37096c5-0f40-4b24-b4c4-eccc3b411209.png)

访问测试目录，Tomcat配置成功

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780829212729-8de72ca9-e3c0-443b-b82f-48d66351c1eb.png)

Agent加载成功后，我们的环境就正式配置好了

![](https://cdn.nlark.com/yuque/0/2026/png/56615711/1780884477086-efda1256-97ff-4e9e-8fc0-027fc6fcdd0d.png)



# 源码分析
先把源码下载下来：[https://github.com/HXSecurity/DongTai-agent-java](https://github.com/HXSecurity/DongTai-agent-java)
