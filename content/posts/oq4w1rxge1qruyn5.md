---
title: "JeecgBoot安全审计报告_白盒漏洞挖掘思路_2026-08-17"
slug: oq4w1rxge1qruyn5
doc_id: 281692961
category: "代码审计"
path: "代码审计 / 开源项目审计 / jeecg boot"
created: 2026-08-17 09:51
updated: 2026-08-17 09:51
words: 6841
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/oq4w1rxge1qruyn5
---
# JeecgBoot 3.9.3 安全审计报告（白盒漏洞挖掘思路）
## 审计元信息
| 项目 | 内容 |
| --- | --- |
| 审计对象 | `F:\codeAudit\JeecgBoot`（JeecgBoot 3.9.3，Spring Boot 4.1.0，Java 17） |
| 审计方式 | 源码静态审计 + 依赖 Jar 反编译验证 + 关键逻辑实证（JDBC URL 解析）+ 官方 master 对照 |
| 审计时间 | 2026-08-17 |
| 审计结果 | 确认存在高危漏洞 2 项、高危越权 2 项、中危风险若干；经典历史漏洞多数已修复或收敛 |
| 工作区状态 | 本次为只读审计，未修改项目任何文件（`git status` 干净） |


本报告参考语雀《JEECG-白盒漏洞挖掘》系列思路组织：先梳理对外攻击面，再按历史经典漏洞清单逐点核对 3.9.3 源码，最后对仍存在的问题给出证据与修复优先级。

## 一、结论摘要
| 编号 | 问题 | 风险等级 | 状态 |
| --- | --- | --- | --- |
| 1 | JimuReport 2.5.0 报表未授权导出（`POST /jmreport/auto/export` 等） | 严重 | 未修复 |
| 2 | JDBC URL 危险参数黑名单可被 URL 编码绕过（后台 RCE 前置） | 严重（需后台权限） | 未修复 |
| 3 | OpenAPI 凭据管理接口无权限控制，任意登录用户可增删改查 AK/SK | 高 | 未修复 |
| 4 | `/sys/selectDepart` 可跨用户/跨租户写库，无归属校验 | 高 | 未修复 |
| 5 | SSRF 防护不完整：仅拦 loopback/link-local，放行 RFC1918，重定向不复查 | 中 | 部分修复 |
| 6 | 默认口令/硬编码密钥：JWT、signatureSecret、Druid、Knife4j | 中高（配置类） | 需运维整改 |


## 二、攻击面梳理（对应语雀《对外服务整理》）
### 2.1 服务暴露面
+ 该系统对外仅暴露 8088 一个 Web 端口，无其他独立对外服务端口；攻击面集中在 HTTP 接口。
+ 依赖组件：JimuReport 2.5.0（报表）、Druid（监控）、Knife4j（接口文档）、Redis（会话/缓存）。

### 2.2 免登录（anon）接口清单（`ShiroConfig.java:80-128`）
审计重点的免鉴权入口：

| 路径 | 风险说明 |
| --- | --- |
| `/jmreport/**` | 整段 anon；叠加 JimuReport 自身 `@JimuNoLoginRequired`，构成未授权访问（见 4.1） |
| `/sys/common/static/**`、`/sys/common/pdf/**`、`/generic/**` | 静态资源/预览免 token，已做下载类型校验 |
| `/openapi/call/**` | 开放平台调用免 token，凭据泄露后可直接被滥用 |
| `/sys/user/checkOnlyUser` | 用户名枚举 |
| `/sys/login`、`/sys/mLogin`、`/sys/thirdLogin/**`、`/sys/sms`、`/sys/phoneLogin` | 登录/认证相关 |
| `/druid/**`、`/swagger**/**`、`/v3/**`、`/doc.html` | 监控与接口文档入口（见 4.6） |


## 三、经典漏洞点逐一核对（白盒思路核心）
| 经典漏洞点 | 历史风险 | 3.9.3 现状 | 证据 |
| --- | --- | --- | --- |
| `queryFieldBySql` 数据集 SQL 解析 RCE | 直接拼接 SQL 导致注入/RCE | 已收敛：纳入低代码防火墙，prod 模式仅 admin/lowdeveloper 可用；但 dev 模式默认放开，且 `JdbcSecurityUtil` 黑名单可编码绕过 | `LowCodeUrlsEnum.java:64`、`LowCodeModeInterceptor.java` |
| `testConnection` 数据源连接测试 RCE | 恶意 JDBC URL 触发反序列化 RCE | `/sys/dataSource` 已移除 testConnection；`bigscreen/drag` 的 testConnection 走 `JdbcSecurityUtil.validate`，但黑名单可编码绕过 | `LowCodeUrlsEnum.java:52/62`、`SysDataSourceController.java:129/151` |
| `jmreport/loadTableData` SSTI 注入 | 报表模板 SSTI | JimuReport 2.5.0 仍引入；更严重的是 `auto/export` 免登录导出（见 4.1） | Jar 反编译（见第五章） |
| `queryTableData` SQL 注入 | 表/字段直接拼接 | 已修复：表名、字段过 `getSqlInjectTableName` 白名单 + 表字典白名单/黑名单 + `filterContentMulti` | `SysDictServiceImpl.java:710-735` |
| `getDictItemsByTable` SQL 注入 | 表/字段直接拼接 | 已移除（代码被注释） | `NgAlainController.java:82-83` |
| `loadDict` keyword 盲注（Issue #9491） | keyword 未转义直接拼 SQL | 已修复：单引号转义 `''`；`[orderby:字段,方向]` 用 `getSqlInjectField/getSqlInjectOrderType` 白名单（Issue #9570） | `SysDictServiceImpl.java:556-580` |
| `qurestSql` SQL 注入 | 任意 SQL 执行 | 3.9.3 已移除该端点（全仓库无匹配） | 全仓库检索 |
| `sys/duplicate/check` 注入 | 表名/字段注入 | 已修复：白名单 + `filterContentMulti` + 表字典白名单/黑名单 | `SysDictServiceImpl.java:77-108` |
| `commonController` 任意文件上传 | 可上传 jsp/php 等 WebShell | 已加后缀白名单 + 文件头校验（jsp/php/class/sql 头被拒）；但 `svg` 仍在白名单，存在存储型 XSS 面 | `CommonController.java:66/75`、`SsrfFileTypeFilter.java:24-56` |
| 任意文件下载/路径遍历 | 读取任意文件 | 已加固：下载接口不再 anon，静态资源下载校验文件类型 | `ShiroConfig.java:102-106`、`SsrfFileTypeFilter.checkDownloadFileType` |


结论：语雀/公开情报中的经典 SQL 注入与上传漏洞点，在 3.9.3 大多已修复；当前真正仍然成立的高危问题集中在 JimuReport 组件、JDBC 数据源校验、OpenAPI 越权与 selectDepart 越权，详见第四章。

## 四、确认仍存在的问题（详情与证据）
### 4.1 JimuReport 2.5.0 未授权报表导出 —— 严重（CVE-2026-58375）
+ 依赖实际为 `jimureport-spring-boot4-starter:2.5.0`（jeecg Maven 仓库中唯一 2.5.x 版本，官方暂无修复版）。
+ 证据链：
    1. `ShiroConfig.java:142` 将 `/jmreport/**` 配置为 `anon`（Shiro 不做鉴权）；
    2. 反编译 Jar 确认 `JimuReportAutoController` 的 `POST /jmreport/auto/export` 标注 `@JimuNoLoginRequired`；
    3. `JimuReportTokenInterceptor.preHandle` 对 `@JimuNoLoginRequired` 直接跳过 token 校验；
    4. 攻击者可未认证遍历报表 ID，导出任意报表完整内容（含报表 SQL 查询结果与数据源中嵌入的凭据）。
+ 同 Jar 内其他免登录端点：`GET /jmreport/excelQueryByTemplate`、`GET /jmreport/query/report/folder/template`（模板列表泄露）、`GET /jmreport/verificationToken`、`GET /jmreport/img/**`。
+ 修复方向：升级 JimuReport（暂无 2.5.1）；或反向代理/WAF 层封锁上述免登录端点，并将 `/jmreport/**` 从 Shiro anon 中移除、接入统一鉴权。

### 4.2 JDBC URL 危险参数黑名单可 URL 编码绕过 —— 严重（后台 RCE 前置）
+ `JdbcSecurityUtil.validate()` 只对原始 URL 做 `toLowerCase().contains()` 黑名单匹配，未先做 URL 解码。
+ 实证（mysql-connector-j 8.0.32，测试类：`%TEMP%\jimureport_audit\JdbcUrlTest.java`）：
    - 输入 `jdbc:mysql://127.0.0.1:3306/db?%61utoDeserialize=true`：黑名单匹配返回 false，但驱动解析后的属性为 `autoDeserialize=true`；
    - 输入 `...?%71ueryInterceptors=com.mysql.cj.jdbc.interceptors.ServerStatusDiffInterceptor`：同样绕过黑名单且被驱动识别。
+ 受影响入口：`/sys/dataSource/add|edit`（`SysDataSourceController.java:129/151`）、大屏/仪表盘数据源新增与连接测试、`DynamicDBUtil.getJdbcDataSource` 二次校验同样可绕过。
+ 利用前提：具有多数据源管理（或大屏/报表数据源）权限的登录用户。配合恶意 MySQL 服务端 `autoDeserialize + queryInterceptors + detectCustomCollations` 可触发反序列化 RCE。
+ 修复方向：对 URL 解码后再匹配参数名与危险值黑名单，并禁止 `autoDeserialize/queryInterceptors/customInterceptors` 等参数。

### 4.3 OpenAPI 凭据管理接口无权限控制 —— 高（CVE-2026-58377）
+ `OpenApiAuthController`（`/openapi/auth/*`）与 `OpenApiPermissionController`（`/openapi/permission/*`）类与方法均无 `@RequiresPermissions/@RequiresRoles`，任意登录用户可对 OpenAPI AK/SK 做完整增删改查。
+ `/openapi/call/**` 又是 `anon`，攻击者拿到凭据即可调用开放接口。
+ 已与官方 GitHub master 同文件对比：master 同样无权限注解（公开 CVE 描述中“3.9.3 已修复”与源码不符）。
+ 修复方向：为 `/openapi/auth/**`、`/openapi/permission/**` 补充 Shiro 权限注解（仅管理员）。

### 4.4 `/sys/selectDepart` 跨用户/跨租户上下文注入 —— 高（CVE-2026-9580 疑似未修）
+ `LoginController.selectDepart`（PUT `/sys/selectDepart`，`LoginController.java:287-288`）接受请求体任意 `username`，配合 `orgCode`/`loginTenantId` 直接调用 `updateUserDepart` 写库，无归属校验。
+ 可修改他人当前登录部门/租户；多租户 + 数据权限场景下可越权或制造 DoS。
+ 已与官方 master 对比：本地与 master 代码一致，均未加归属校验。
+ 修复方向：强制使用当前登录用户名，并校验 `orgCode`/`loginTenantId` 归属当前用户。

### 4.5 SSRF 防护不完整 —— 中
+ `SsrfFileTypeFilter.checkSsrfHttpUrl`（`SsrfFileTypeFilter.java:317-346`）仅拦截 loopback（127.x/::1）与 link-local（169.254.x、fe80:），明确放行 RFC1918 内网（10/172.16/192.168），用于兼容企业内网文件服务。
+ 下载使用 `HttpURLConnection` 默认跟随重定向且不重新校验目标，存在“公网域名 → 重定向 169.254.169.254 / 内网”绕过及 DNS 重绑定（TOCTOU）风险。
+ 涉及：`/sys/common/uploadImgByHttp`、`/airag/chat/send` 附件解析、`FileDownloadUtils` 等。

### 4.6 配置类风险 —— 中高
1. JWT 签名密钥即用户密码哈希（`JwtUtil.sign(username, syspassword)`）：默认/弱口令用户可被离线伪造 token。
2. `jeecg.signatureSecret: dd05f1c54d63749eda95f9fa6d49v442a` 硬编码于 dev/prod yml 及 `db/tables_nacos.sql`，公网可获取，可用于伪造接口签名。
3. Druid 监控：`/druid/**` 为 anon，prod 默认 `stat-view-servlet.enabled=true` 且 `loginUsername=admin / loginPassword=123456`。
4. Knife4j/Swagger：`/swagger**/**`、`/v3/**` 为 anon，prod 默认 basic 口令 `jeecg/jeecg1314`（硬编码）。
5. 未认证信息接口：`/sys/user/checkOnlyUser` 为 anon（用户名枚举）。
6. 低代码默认配置：dev 环境 `lowCodeMode=dev`、`dataSourceSafe=false`，任何登录用户可访问 SQL 解析/数据源类接口；prod 配置已开启防护（仅 admin/lowdeveloper）。

## 五、验证测试记录
1. **JDBC URL 编码绕过（实机验证）**：使用 mysql-connector-j 8.0.32 编写最小测试类，解析 `%61utoDeserialize=true` 与 `%71ueryInterceptors=...` 两种编码 URL，确认黑名单放行但驱动识别危险参数。
2. **JimuReport Jar 反编译**：从 jeecg Maven 仓库下载 `jimureport-spring-boot4-starter-2.5.0.jar`，`javap -v` 确认 `POST /jmreport/auto/export` 带 `@JimuNoLoginRequired`，并确认拦截器跳过逻辑；同时确认同 Jar 其他免登录端点。
3. **官方 master 对照**：`LoginController`、`OpenApiAuthController`、`OpenApiPermissionController`、`SysDictMapper.xml` 等关键文件与官方 GitHub master 一致。
4. **未搭建完整运行环境**（需 MySQL/Redis/Nacos，且本机 Java 17 环境不完整），未做动态攻击复现；上述 PoC 建议在隔离测试环境验证后再评估。

## 六、修复优先级建议
1. **P0**：封锁 JimuReport 免登录端点（`/jmreport/auto/export`、`/jmreport/excelQueryByTemplate` 等），并将 `/jmreport/**` 移出 Shiro anon；跟进升级 JimuReport 修复版。
2. **P0**：`JdbcSecurityUtil.validate` 增加 URL 解码后二次校验，禁止 `autoDeserialize`、`queryInterceptors`、`customInterceptors`、`detectCustomCollations` 等参数。
3. **P1**：为 `/openapi/auth/**`、`/openapi/permission/**` 补权限注解；`/sys/selectDepart` 强制使用当前登录用户名并校验归属。
4. **P1**：更换全部默认口令/密钥（JWT 独立服务端密钥、signatureSecret、Druid、Knife4j），限制 `/druid/**`、`/swagger**/**`、`/v3/**` 网络可达范围。
5. **P2**：SSRF 加固——重定向后重新校验目标、禁用 DNS 重绑定（校验解析结果与实际连接 IP 一致），评估移除 svg 上传白名单或加 Content-Disposition。
6. **P2**：生产环境保持 `lowCodeMode=prod`、`dataSourceSafe=true`，并对低代码相关接口做操作审计。

## 七、参考与说明
+ 语雀原文《6. JEECG-白盒漏洞挖掘》（`https://www.yuque.com/pmiaowu/gpy1q8/ltvq65dstthesh0b`）正文为前端 JS 渲染且文档接口需登录，本次未能直接抓取正文；已通过同作者公开的《对外服务整理》系列文章及公开“Jeecg-boot 常见漏洞汇总”清单（queryFieldBySql、testConnection、loadTableData SSTI、queryTableData、getDictItemsByTable、qurestSql、commonController 上传等）还原其核对思路，并在本地 3.9.3 源码逐一验证。
+ 本报告所列 CVE 编号来自公开漏洞情报库/Issue 检索（CVE-2026-58375、CVE-2026-58377、CVE-2026-9580、CVE-2026-8114、CVE-2026-2945、CVE-2026-19000、CVE-2025-14909），与源码比对结论以本报告实际代码证据为准。
