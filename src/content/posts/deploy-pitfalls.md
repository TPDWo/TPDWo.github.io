---
title: "部署那天踩的三个坑"
description: "代码没问题，环境有问题。"
pubDate: 2026-11-26
heroImage: "/images/covers/code.jpg"
tags: ["工具"]
---

本地 `npm run build` 通过，`git push` 之后页面还是旧的。折腾了两个小时，记一下。

## 一、HTTPS 推不上去

报错是 `HTTP/2 framing layer` 之类的，重试也不行。换成 SSH 立刻好了。

```bash
git remote set-url origin git@github.com:用户名/用户名.github.io.git
ssh -T git@github.com
```

看到 `Hi 用户名!` 就成了。

## 二、Node 版本

Actions 默认的 Node 版本比本地低，构建直接失败。在流水线里写死：

```yaml
- uses: withastro/action@v3
  with:
    node-version: 22
```

## 三、构建成功但页面没变

Pages 有缓存，构建完成到真正生效之间会有一两分钟。别急着怀疑代码，先看 Actions 是不是绿的，再硬刷新一次。

## 小结

本地能跑不等于线上能跑。部署这件事，出问题的地方几乎永远在环境，不在代码。
