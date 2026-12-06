---
title: "Markdown 写作速查"
description: "标题、列表、引用、代码块、表格，写博客最常用的几种语法。"
heroImage: "/images/covers/writing.jpg"
pubDate: 2026-12-06
tags: ["写作", "Markdown"]
---

这篇文章本身就是一份 Markdown 语法演示，以后忘了怎么写回来翻一眼就行。

## 标题

用一到六个 `#` 表示不同层级的标题，一篇文章只用一个一级标题。

## 强调

`**加粗**` 得到 **加粗**，`*斜体*` 得到 *斜体*，`` `行内代码` `` 得到 `行内代码`。

## 列表

无序列表用 `-`：

- 第一项
- 第二项
  - 可以嵌套
  - 缩进两个空格

有序列表用数字：

1. 先写标题
2. 再写正文
3. 最后推送

## 引用

> 写作是把想清楚的事情写下来，也是把没想清楚的事情想清楚。

## 代码块

围栏代码块会带语法高亮，右上角支持折叠和行号：

```js
const posts = await getCollection("posts")
posts.sort((a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf())
```

## 表格

| 语法 | 效果 |
| --- | --- |
| `**粗体**` | 粗体 |
| `[链接](url)` | 链接 |
| `![图](url)` | 图片 |

## 图片

把图片放进 `public/images/`，然后这样引用：

```md
![描述](/images/example.jpg)
```

写完存成 `.md` 放进 `src/content/posts/`，frontmatter 里的 `title`、`description`、`pubDate` 三项是必填的。