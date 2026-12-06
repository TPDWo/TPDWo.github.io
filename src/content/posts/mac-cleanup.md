---
title: "清理 Mac 磁盘的一点记录"
heroImage: "/images/covers/mac.jpg"
description: "不装清理软件，手动找出真正占空间的东西。"
pubDate: 2026-11-28
tags: ["Mac"]
---

256G 的机器用久了总会见红。我试过几个清理软件，最后发现它们的套路差不多：把缓存当垃圾一把扫掉，看着清理出好几个 G，其实过两天又长回来。

真正占地方的东西，软件一般不敢动。

## 先看清楚

在终端里跑一句，按大小排序看目录：

```bash
du -sh ~/Library/* 2>/dev/null | sort -h | tail -15
```

大多数人的前几名都是这几个：`Caches`、`Containers`、`Application Support`、`Developer`。

## 可以放心删的

- `~/Library/Caches` 里各应用的缓存，删掉后第一次启动会变慢一点
- 旧版本的安装包，通常躺在 `~/Downloads`
- Xcode 的 `DerivedData`，几 G 起步
- 各种「更新包」：有些应用会在这里留一个完整的新版安装包

## 不要动的

- `~/Library/Keychains`：钥匙串，删了密码全没
- `Application Support` 里带数据的应用目录：聊天记录、笔记库都在里面
- 正在运行的 App 的 `code_sign_clone`：这是系统保护的运行副本，删了应用会崩

## 一条经验

磁盘快满的时候，先看「大文件」而不是「垃圾」。一个 4G 的旧虚拟机镜像，抵得上一百个缓存目录。

清理软件能做的，其实就是上面几条命令。知道原理之后，自己动手更快，也不会误删东西。