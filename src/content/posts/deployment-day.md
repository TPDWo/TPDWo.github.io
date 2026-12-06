---
title: "今天，把网站完整部署了一遍"
description: "清理、构建、上线，再到另一台 Windows 上装 Node、配 Git、绕过被重置的连接——今天所有部署步骤都在这里。"
pubDate: 2026-12-06
heroImage: "/images/covers/wires.jpg"
tags: ["建站", "部署", "工具"]
---

今天做了两件事：把站点清理了一遍重新发上去，再在另一台 Windows 上把它完整跑起来。

原以为难的是代码，结果一天里最花时间的是网络。

## 上午：先修 bug，再清理

在部署之前，先做了一次全站体检。七个问题，都是那种“本地看不出来、上线才露头”的：

- 首页、归档、标签、关于页的顶部进度条永远不动，因为 `onScroll` 里有个只该在文章页跑的守卫提前 return 了；
- 拖动进度条时圆点写 `%`、滚动时写 `px`，两套坐标，越拖越偏；
- 主题和视图切换按钮上的悬停提示被 `overflow: hidden` 整块裁掉；
- 文章页没有 `og:image`，分享出去是一片空白；
- 根路径 `/` 是一个裸的 meta refresh，302 还要延迟两秒；
- `@media ≤900` 里 `.more-grid` 想变两列，被特异性更高的 `.cols-3` 压住；
- 关于页的 `<dt>/<dd>` 少了 `<dl>`，结构不合法。

修完打了 `4fe6d2d`，24 页构建通过，七个页面控制台零报错。

然后是清理。三处冗余：手机端 CSS 写了两套、`.toc-inline` 是死样式、依赖里躺着十个用不到的包。

`site.css` 改成了 `site.scss`，把 `html.view-mobile` 和 `@media (max-width: 760px)` 两块重复的规则收成一个 mixin；删掉整块 `.toc-inline`；`npm uninstall` 移除了 React 集成、RSS、Twikoo、统计脚本、图标库和 lefthook，一共 53 个包。

Tailwind 留着。不是舍不得，是它输出的 preflight（`box-sizing: border-box` 那一套）撑着全站布局，删了整张纸会散架。

清理完再验一遍四个宽度：1440 下纸面 1180、阅读栏 760；860 下两列 347+347；390 下导航右缘 362、更多文章单列 318；强制手机模式 body 480。数值和清理前一致，才算没改坏。

## 中午：把清理后的版本发上去

流程还是那四步：`npm run build`、本地预览、`git push`、等 Actions。

```
npm run build
npx astro preview --port 4325
git push origin main
```

这次推到 `44c9108`。Actions 绿了之后，没有只看首页就完事，而是抓了线上的 CSS 和 HTML 对标记：

- 新 CSS 是 `index.D7kIVGRK.css`，里面 `@media (max-width: 760px)` 的变量是 `--pad-shell: 24px`、`--radius: 34px`；
- `.toc-inline` 出现次数为 0；
- 根路径 `/` 返回 200，内容是一个 0 秒 meta refresh 到 `/zh/`，带 canonical。GitHub Pages 是静态托管，给不了真正的 301，这是它能做到的最干净的形式。

## 下午：在 Windows 上从零搭一套

另一台是 Windows。第一件事不是装环境，是把源码弄过去。

直接 `git clone` 在这条网络上会断，所以先下了仓库的 ZIP：13.56MB，花了 520 秒。解压到 `D:\My\astro-blog`，66 个文件，27.9MB，十篇文章和 `site.scss` 都在。

然后是 Node。nodejs.org 的包下到一半断了，换 npmmirror 的镜像，34MB 只用了 5.1 秒。解压到 `D:\My\tools\node`，把路径加进用户 PATH，`node -v` 是 v22.23.2。

依赖走 npmmirror：

```
npm install --no-audit --no-fund
```

747 个包，42 秒。装完第一件事是比对 `package-lock.json` 的哈希——和 GitHub 上的完全一致，说明 npm 没有偷偷改锁文件。

再构建：

```
npm run build
```

24 页，3.38 秒。`npm run dev` 起在 4321，首页和文章页都返回 200。到这一步，这台电脑已经能看、能改、能构建了。

## 晚上：Git 和那条被重置的连接

只剩 Git。

MinGit 2.56.1 便携版，50.2MB，镜像 5.5 秒下完，解压到 `D:\My\tools\git`，PATH 加上 `cmd`、`mingw64\bin`、`usr\bin`、`ucrt64\bin`。它自带 Git Credential Manager——本来打算用它登录 GitHub。

然后撞上了今天最硬的一堵墙：

```
fatal: unable to access 'https://github.com/TPDWo/TPDWo.github.io.git/':
Recv failure: Connection was reset
```

直连 `git fetch` 每次都在服务器压缩完、刚开始传对象的时候被重置。换 ghproxy 镜像，普通 fetch 两次都差最后十几 KB：

```
error: RPC failed; curl 18 transfer closed with outstanding read data remaining
error: 12218 bytes of body are still expected
fatal: early EOF
```

第三次换了参数：

```
git fetch --depth 1 --filter=blob:none \
  https://ghproxy.net/https://github.com/TPDWo/TPDWo.github.io.git \
  main:refs/remotes/origin/main
```

只拉提交和目录树，不拉历史文件内容。95 个对象，41.5 秒，成功。

然后是让工作区对齐：

```
git update-ref refs/heads/main FETCH_HEAD
git symbolic-ref HEAD refs/heads/main
git read-tree FETCH_HEAD
```

`git status` 显示 `## main...origin/main`，干净。HEAD 是 `44c9108`，和线上一致。

推倒是能推了，但 GCM 的登录卡在 SSL：

```
info: please complete authentication in your browser...
fatal: The SSL connection could not be established
```

后来才反应过来：这台机器的浏览器走的是本地代理 `127.0.0.1:7897`，而 Git 和 GCM 默认直连。把 `http.proxy` 指过去之后，`git ls-remote` 立刻通了；但 push 的 TLS 握手仍然时好时坏，GCM 的 OAuth 也依旧连不上。

最后换了一条完全不依赖 HTTPS 的路：SSH。

```
ssh-keygen -t ed25519 -C "windows-doubao"
# 把 ~/.ssh/id_ed25519.pub 加进 GitHub
```

GitHub 的 22 端口在这条网络上不通，但 `ssh.github.com:443` 是通的，所以 `~/.ssh/config` 里加几行：

```
Host github.com
  HostName ssh.github.com
  Port 443
  User git
  IdentityFile ~/.ssh/id_ed25519
```

`ssh -T git@github.com` 返回 `Hi TPDWo!` 的那一刻，今天的部署才算真正打通。remote 改成 `git@github.com:TPDWo/TPDWo.github.io.git`，push 一次过：

```
44c9108..654dda1  main -> main
```

回头看，今天在“怎么把 commit 送出去”这件事上试了三种方案：直连 HTTPS、ghproxy 镜像、SSH 443。前两个都卡在传输层，最后起作用的是最老的那个。

## 今天的发布流程

固定下来是四步，每一步都有检查：

1. `npm run build`：先看 24 页有没有报错；
2. `npm run preview` 或 `npm run dev`：本地把首页、文章页、手机宽度都点一遍；
3. `git push`：等 Actions；
4. 查状态、验线上：

```
curl -s "https://api.github.com/repos/TPDWo/TPDWo.github.io/actions/runs?per_page=1" \
  | python3 -c "import sys,json;r=json.load(sys.stdin)['workflow_runs'][0];print(r['head_sha'][:7],r['status'],r['conclusion'])"
```

看到 `completed success`，再抓一次线上 CSS 的哈希和关键标记。不看到这些，就不知道线上到底是新是旧。

## 几条经验

**镜像不是万能的。** ZIP 能下，不代表 git 的 smart HTTP 能通；同一个域名，换协议、换端点，结果可能完全不同。把 fetch 拉下来的是 `--filter=blob:none`，把 push 送出去的是 SSH。

**先看浏览器怎么上网。** 浏览器能打开 GitHub，不代表命令行能——Edge 走本地代理 7897，Git 默认直连。`http.proxy` 一配，很多“网络玄学”就消失了。

**锁文件是底线。** `npm install` 前后比一次 `package-lock.json` 的哈希，能省掉以后“为什么线上构建和我本地不一样”的半夜排查。

**不要顺手删 Tailwind。** 它看起来只是一个没在用的 CSS 框架，实际上 preflight 是全站布局的地基。

**部署完必须验线上。** 构建绿了、Actions 绿了，都不等于用户看到的是新版本。CSS 文件名、关键选择器、根路径跳转，至少验三样。

## 最后

写完这篇，我把之前的文章都删了。

不是否定它们。只是这个站从今天起想换一种记录方式：不追着过去补，先把正在发生的事写清楚。部署、踩坑、修好、再部署，这些过程本身比“总结”更有用。

网站还在 `https://tpdwo.github.io/zh/`。下一篇，等下一次部署。
