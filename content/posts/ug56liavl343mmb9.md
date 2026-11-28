---
title: "注解详解"
slug: ug56liavl343mmb9
doc_id: 261151238
category: "安全开发"
path: "安全开发"
created: 2026-03-14 13:09
updated: 2026-03-14 13:27
words: 330
yuque: https://www.yuque.com/jiangyueshi-xoot8/eptvim/ug56liavl343mmb9
---
# A
# B
# C
## @Column
```plain
用于更详细的定义字段如何映射到数据表的列
如果不写Java会默认映射到同名的列
一般数据库中字段以xxx_xxx形式命名，java字段以xxxXxx命名，Column可以更好的映射字段和列
```

# D
# E
## @Entry
```plain
告诉 Spring Data JPA，这个 Java 类是一个“实体”，它对应着数据库中的一张表。
JPA 会为这个类创建代理，并管理它的生命周期（查询、持久化等）。
```

# F
# G
# H
# I
## Id
```plain
声明这个字段是表的主键
每个实体类都必须有且只有一个@Id
```

# J
# K
# L
# M
# N
# O
# P
# Q
# R
# S
# T
## Table
```plain
明确指定实体类对应数据库中的哪一张表

示例：@Table(name = "extensions")
表示它映射到名为extensions的数据表
```

# U
# V
# W
# X
# Y
# Z
