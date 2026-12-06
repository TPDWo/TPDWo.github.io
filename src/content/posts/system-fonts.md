---
title: "系统字体的克制"
description: "不加载一个字体文件，也是一种设计决定。"
pubDate: 2026-11-18
heroImage: "/images/covers/coffee.jpg"
tags: ["设计"]
---

这个站没有引入任何 webfont。

## 原因很实际

中文字体文件动辄几 MB，加载期间要么白屏，要么先显示默认字体再跳一下。为了一个"更好看的宋体"付这个代价，不值。

而且苹果设备上的 `-apple-system` 就是苹方，本来就是最合适的那个字体。

```css
font-family: -apple-system, BlinkMacSystemFont, "PingFang SC",
  "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
```

## 没有字体，就靠别的撑

- **字号层级**：27 / 21 / 17，三档，不再多
- **字距**：越大的字，字距越紧（-0.02em 到 -0.03em）
- **行高**：正文 1.85，标题 1.3
- **字重**：只用 400 / 500 / 600，不用 700 的大黑

## 结果

页面首屏没有一次字体跳动，打开就是最终的样子。中文排版的舒服，靠的是行高和字距，不是字体本身有多贵。
