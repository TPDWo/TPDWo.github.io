---
title: 写 Markdown 的几个小技巧
date: 2026-12-06
description: 用这套格式写文章时，几个能立刻用上的语法。
tags: [教程, Markdown]
draft: false
---

这篇文章本身就是一份格式示例，你可以直接复制它来新建文章。

## 基本结构

文件开头必须有这三条横线包起来的头部：

```markdown
---
title: 文章标题
date: 2026-12-06
description: 一句话摘要，会显示在首页列表里
tags: [标签一, 标签二]
draft: false
---
```

`draft: true` 的文章只会在本地预览时出现，不会发布到线上。

## 常用语法

**加粗**、*斜体*、`行内代码`、[链接](https://astro.build)。

列表：

- 无序列表用减号
- 缩进两个空格可以嵌套
  - 像这样

1. 有序列表用数字
2. 数字乱写也会自动纠正

引用：

> 引用块适合放别人的话，或者给自己的提醒。

代码块记得标语言，高亮才正常：

```js
const posts = await getCollection('blog');
console.log(posts.length);
```

表格：

| 语法 | 效果 |
| --- | --- |
| `**文字**` | 加粗 |
| `` `代码` `` | 行内代码 |

## 图片怎么放

把图片丢进 `public/images/`，然后：

```markdown
![图片说明](/images/example.jpg)
```

路径以斜杠开头，直接对应 `public` 目录。

就这些，够用了。