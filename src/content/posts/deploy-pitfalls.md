---
title: "部署那天踩的三个坑"
description: "SSH 与 HTTPS、失踪的构建缓存、还有大小写杀死的图片。"
pubDate: 2026-11-26
heroImage: "/images/covers/wires.jpg"
tags: ["工具", "建站"]
---

本地跑得好好的站，推到 GitHub Pages 之后白屏了。

那是晚上十一点。我盯着那个纯白的页面看了十分钟，然后开始从第一个可能的原因排查。最后发现是三个问题叠在一起，单独看每一个都很蠢。

## 坑一：HTTPS 推不上去

第一次 `git push` 就失败了：

```
error: RPC failed; HTTP 2.0 framing layer
fatal: the remote end hung up unexpectedly
```

查了半天，原因不复杂：仓库走的是 HTTPS，而这台机器上的网络环境对 HTTP/2 的长连接不友好，传到一半就断。

解决办法是换成 SSH。生成密钥、加进 GitHub、把 remote 改掉：

```bash
ssh-keygen -t ed25519 -C "your@email.com"
git remote set-url origin git@github.com:TPDWo/TPDWo.github.io.git
git push -u origin main
```

第一次连会问你要不要信任主机，输 `yes`。之后就一直安静了。

这件事教会我的不是 SSH 怎么配，是：**报错信息里的关键词要原样去搜**，别自己转述。“HTTP2 framing”这五个字，是整晚唯一有用的线索。

## 坑二：缓存里住着上一版

推送成功了，Actions 也绿了，打开网站——样式还是旧的。

刷新、清缓存、换浏览器、开无痕，全都一样。我甚至怀疑是不是推送到了别的分支。

真正的原因是 Astro 的构建缓存。`node_modules/.astro` 和 `.astro` 目录里存着上一次的构建产物，如果工作流里用了 `actions/cache` 缓存 `node_modules`，而这些缓存目录没被清掉，构建就会复用旧的 CSS。

修法是两件事：

1. 工作流里加一步 `rm -rf .astro node_modules/.astro`
2. 或者更彻底：缓存的 key 里带上 `package-lock.json` 的哈希，依赖一变，缓存自动失效

```yaml
- uses: actions/cache@v4
  with:
    path: node_modules
    key: ${{ runner.os }}-modules-${{ hashFiles('package-lock.json') }}
```

后来我干脆把缓存关了。一个博客的构建只要三秒，省那两秒不值得多一个故障源。

## 坑三：Linux 认识大小写

这个最隐蔽。

本地 macOS 的文件系统默认不区分大小写，`Cover.JPG` 和 `cover.jpg` 是同一个文件；Linux 区分。所以本地能显示的图，线上 404。

我的封面里正好有一张写成了 `Dune.jpg`，代码里引用的是 `dune.jpg`。本地一切正常，线上那一格永远是空白。

修完之后我加了一条规矩：**所有资源文件名一律小写，只用连字符。** 没有例外。

## 现在怎么发布

改完之后，发布流程变成了三步，而且每一步都有检查：

1. `npm run build`，本地先看有没有报错
2. `git push`，等 Actions 跑完
3. 用一条命令查状态：

```bash
curl -s "https://api.github.com/repos/TPDWo/TPDWo.github.io/actions/runs?per_page=1" \
  | python3 -c "import sys,json;r=json.load(sys.stdin)['workflow_runs'][0];print(r['status'],r['conclusion'])"
```

看到 `completed success` 才算完。不看到这一行，就不知道线上到底是新是旧。

## 最后

三个坑，一个在传输层，一个在构建层，一个在文件系统层。

它们有一个共同点：**本地环境永远不会暴露它们。** 你只能在真正的服务器上，用真正的文件名、真正的缓存、真正的网络去撞一次。

所以现在我不再相信“本地没问题”。本地没问题，只说明本地没问题。
