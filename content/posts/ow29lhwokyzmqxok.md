---
title: "环境"
slug: ow29lhwokyzmqxok
doc_id: 284040582
category: "代码审计"
path: "代码审计 / tabby"
created: 2026-09-05 02:04
updated: 2026-09-05 02:05
words: 222
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/ow29lhwokyzmqxok
---
# neo4j 5.14.0 安装
docker启动

```java
docker run -d \
  --name neo4j-5.14 \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/moonlight \
  -e NEO4J_dbms_security_procedures_unrestricted=apoc.*,tabby.* \
  -v /moon/neo4j_plugins/tabby-path-finder/target:/plugins \
  neo4j:5.14.0
```
