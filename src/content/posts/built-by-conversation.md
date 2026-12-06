---
title: "这个网站，是一句一句聊出来的"
description: "从一张 1180px 的纸，到会跟着标题走的章节胶囊——这台 Mac 上的完整对话、代码和命令，照着能复刻。"
pubDate: 2026-12-06
heroImage: "/images/covers/mac.jpg"
tags: ["建站", "Astro", "AI"]
---

现在这个站有三层：一张 1180px 宽的纸，一条 760px 的阅读栏，一个悬在顶部的章节胶囊。

它不是一次生成出来的。是几十轮对话里，一句一句改出来的：我说哪里不对，它去改；我再说哪里还不对，它再改。这篇文章按施工顺序拆开——我怎么说、它怎么做、用了什么命令、最后怎么验。看完这一篇，可以照着复刻一个一样的站。

## 0. 先把脚手架搭起来

需要 Node 20+、Git，以及一个空的 GitHub 仓库。技术栈是 Astro 5 + TypeScript，样式主体用 SCSS，Tailwind 只保留 preflight，代码块用 expressive-code，OG 图用 astro-og-canvas 自动生成。完整源码在 `https://github.com/TPDWo/TPDWo.github.io`，可以 clone 下来对照；但建议先自己从空项目搭一遍，不然只是复制，不知道每块为什么存在。

```bash
npm create astro@latest astro-blog -- --template minimal
cd astro-blog
npx astro add mdx sitemap tailwind
npm i astro-expressive-code @expressive-code/plugin-collapsible-sections \
  @expressive-code/plugin-line-numbers astro-og-canvas astro-robots-txt sass
```

目录最后长这样：

```text
src/
  config/index.ts              # 站名、导航、语言
  content.config.ts            # 文章 frontmatter 的 schema
  content/posts/*.md           # 文章
  layouts/page.astro           # 页头、进度条、主题、视图、搜索
  pages/[lang]/index.astro     # 首页
  pages/[lang]/posts/[...slug].astro  # 文章页 + 章节条
  pages/og/[...route].ts       # 自动 OG 图
  styles/site.scss             # 全站样式
public/images/covers/          # 封面
```

`astro.config.mjs` 里 `site` 填 `https://tpdwo.github.io`，`output: "static"`。仓库是 `TPDWo/TPDWo.github.io`，推上去由 GitHub Actions 构建到 Pages。

## 1. 第一句话：我要一张纸，不是一个卡片

第一版页面是铺满屏幕的。第二版开始，我给它加了一张纸：灰色背景，中间一块白的，四角圆一点。

关键不是“圆角矩形”，是“纸”。所以数值最后定成这样：

```css
:root {
  --bg: #e8e8e5;
  --paper: #ffffff;
  --radius-shell: 44px;
  --pad-shell: 48px;
  --accent: #b4471f;
}

body {
  margin: 0;
  padding: 24px;
  background: var(--bg);
}

.shell {
  max-width: 1180px;
  margin: 0 auto;
  padding: 0 var(--pad-shell);
  background: var(--paper);
  border-radius: var(--radius-shell);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04),
    0 40px 80px -60px rgba(0, 0, 0, 0.35);
}

@supports (corner-shape: squircle) {
  .shell { corner-shape: squircle; }
}
```

44px 是试了四遍才定的：34 像卡片，38 边缘有折，44 加连续曲率才像纸。`corner-shape: squircle` 不支持时会静默退回普通圆角，也不难看。

## 2. 页头：三个开关

页头是纯文字站名 `Soon's Blog`，下面一行小字 `Tech · Images · Life`；导航四项：首页、目录、标签、关于；右边三个图标：搜索、视图、主题。

搜索是构建时生成 `/search-index.json`，字段只有标题、摘要、标签、日期、链接；前端读进来做过滤，支持 `⌘K` 打开、上下键选择、回车进入。

视图有三态：自动、桌面版、手机版。选桌面版时把 `meta viewport` 改成 `width=1200`，选手机版改成 `width=430` 并给 `html` 加 `view-mobile`，然后刷新。刷新前把 `scrollY` 写进 `sessionStorage`，`load` 之后再恢复，不然切完会跳回顶部。

主题也是三态：浅色、深色、跟随系统。选完写 `localStorage.theme`，在 `<head>` 里尽早执行，避免闪白：

```js
var mode = localStorage.getItem("theme") || "auto"
var dark = mode === "dark" ||
  (mode === "auto" && matchMedia("(prefers-color-scheme: dark)").matches)
if (dark) document.documentElement.classList.add("dark")
```

主题切换不是硬切：支持 View Transitions 的浏览器会从点击位置做一个圆形扩散，不支持的退回 400ms 淡入，代码里还留了一个 420ms 的兜底，防止过渡被挂起时颜色不切换。

## 3. 文章页：把字收进 760

最早文章页是通栏的。通栏看起来大气，读起来很累——一行太长，眼睛找不到下一行。

改成单栏居中：

```css
.article-solo {
  max-width: 760px;
  margin: 0 auto;
}

.prose-body {
  font-size: 17px;
  line-height: 1.9;
  color: var(--text-soft);
}

.article-title {
  font-size: 34px;
  line-height: 1.3;
  letter-spacing: -0.028em;
}
```

760px 大约一行 38–42 个汉字，17px 字号、1.9 行高，是长时间阅读比较舒服的比例。手机端降到 16.5px / 1.88，标题 27px。

每篇文章的 frontmatter 只有这几个字段，`slug` 直接用文件名：

```yaml
---
title: "文章标题"
description: "一句话摘要，会进搜索结果和 OG 图"
pubDate: 2026-12-06
updatedDate: 2026-12-07   # 可选
heroImage: "/images/covers/mac.jpg"
ogImage: "/og/custom.png"  # 可选，不写就自动生成
tags: ["建站", "Astro"]
---
```

`src/content.config.ts` 用 `glob` 读 `src/content/posts/**/*.{md,mdx}`，`pubDate` 用 `z.coerce.date()`，所以写 `2026-12-06` 这种字符串也能解析。

## 4. 阅读进度：从右侧竖条到顶部胶囊

这是改得最多的一块，也是对话最密集的一段。

### 4.1 右侧竖条被否掉

第一版做的是右侧竖进度条加百分比。我的原话是“还原都去掉，我想要的是那种标题和副标题阅读进度”。

于是右侧整套删掉，改成顶部章节条：跟着滚动显示当前所在的 `h2`，如果有 `h3` 就一起显示。

### 4.2 两条进度条，只留一条

第一版章节条上有两条线：一条文章总进度，一条章节进度。看起来太吵。

“把章节条第二行的那条进度条删掉，只留第一条红色的。”

删掉第二条，只留顶部一条 2.5px 的红线。

### 4.3 能拖，还要磨砂

“让这两条进度条能被鼠标拖动，同时为这个章节条添加磨砂玻璃效果。”

章节条加上：

```css
background: color-mix(in srgb, var(--paper) 62%, transparent);
-webkit-backdrop-filter: blur(10px) saturate(1.4);
backdrop-filter: blur(10px) saturate(1.4);
```

进度条加上 `pointerdown / pointermove / pointerup`，拖到哪读到哪。

### 4.4 删掉左边标题，章节居中

“把章节条左侧标题删掉只留右侧章节，然后把右侧章节居中，这个章节条也有跟页面统一的圆角。”

结构只剩两个 `span`，`justify-content: center`，圆角用 55px 的胶囊。

### 4.5 拖快了跟不上，鼠标没有光标

“圆点我一拖快了进度条跟不上”“桌面版进度条鼠标挪到那里没有滑块光标”。

根因是两套坐标：拖动时圆点写 `%`，滚动时写 `px`。统一成一个 `paintBar(p)`，每次都按进度条真实的 `getBoundingClientRect()` 算 px：

```js
function paintBar(p) {
  var r = bar.getBoundingClientRect()
  var x = Math.max(5, Math.min(r.width - 5, p * r.width))
  barFill.style.transform = "scaleX(" + p + ")"
  barKnob.style.left = x + "px"
}
```

光标加 `cursor: grab`，拖动时 `grabbing`；`::after` 做 18px 高的命中区；`touch-action: none` 防止手机滚动抢事件。

### 4.6 不等距，改成灵动岛

“文字与底部磨砂边缘并不等距离……改成和灵动岛一样的胶囊。”

之前是全宽磨砂条，文字左右贴边。改成 `width: max-content`：

```css
.chapter-bar {
  position: fixed;
  top: 12px;
  left: 50%;
  width: max-content;
  max-width: min(560px, calc(100vw - 48px));
  border-radius: 55px;
  corner-shape: squircle;
  transform: translate(-50%, -170%);
  opacity: 0;
  pointer-events: none;
}

.chapter-bar.is-on {
  transform: translate(-50%, 0);
  opacity: 1;
}

.cb-inner {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 38px;
  padding: 0 20px;
  font-size: 13px;
  font-weight: 600;
}
```

实测文字到左右边缘各 21px，上下各 11px，四边等距。

### 4.7 圆点骑在红线上

“让那个进度条圆点骑着进度条，让圆点中心对齐进度条中心。”

圆点不要再用 `translateX(-50%)` 叠偏移，直接：

```css
.progress b {
  position: absolute;
  top: 50%;
  left: 0;
  width: 10px;
  height: 10px;
  margin: -5px 0 0 -5px;
  border-radius: 50%;
}
```

`left` 由 JS 用 px 写，中心自然压在红线中心。红线 `top: 0`，圆点在页面最顶端会被裁掉一点，没关系。

### 4.8 最后，文字加粗

“给章节条文字进行加粗。”

`font-weight` 从 500 提到 600，13px 在磨砂底上才够清楚。

## 5. 关键代码：进度条与章节条

HTML 只有一行：

```html
<div class="progress" id="progress" aria-hidden="true"><i></i><b></b></div>
```

`i` 是红色填充，`b` 是圆点。

滚动和拖动共用一套逻辑：

```js
function barRect() {
  var r = bar.getBoundingClientRect()
  return r.width ? r : { left: 0, width: innerWidth }
}

function paintBar(p) {
  var r = barRect()
  var x = Math.max(5, Math.min(r.width - 5, p * r.width))
  barFill.style.transform = "scaleX(" + p + ")"
  barKnob.style.left = x + "px"
}

function onScroll() {
  var h = document.documentElement.scrollHeight - window.innerHeight
  paintBar(h > 0 ? Math.min(1, Math.max(0, window.scrollY / h)) : 0)
}

function barSeek(e) {
  var r = barRect()
  var ratio = Math.min(1, Math.max(0, (e.clientX - r.left) / r.width))
  var h = document.documentElement.scrollHeight - window.innerHeight
  window.scrollTo({ top: ratio * h, behavior: "instant" })
  paintBar(ratio)
}
```

章节条的显示逻辑：找出最后一个已经滚过屏幕上方 96px 的 `h2`，把它和它下面的 `h3` 写进胶囊；滚过文章头之后出现，接近文末时收起。

```js
for (var i = 0; i < hs.length; i++) {
  if (y(hs[i]) - 96 > scrollY) break
  if (hs[i].tagName === "H2") {
    cur2 = hs[i].textContent.trim()
    cur3 = ""
  } else {
    cur3 = hs[i].textContent.trim()
  }
}
bar.classList.toggle("is-on", cur2 !== "" && scrollY > headBottom - 72)
```

## 6. 手机端：不是缩小，是换一套

手机端在 SCSS 里收成一个 `@mixin mobile-layout`，两处调用：

```scss
@mixin mobile-layout {
  --radius: 34px;
  --pad-shell: 24px;
  --pad-card: 24px;

  .shell { border-radius: 40px; padding: 0 var(--pad-shell); }
  .article-title { font-size: 27px; }
  .prose-body { font-size: 16.5px; line-height: 1.88; }
  .post-grid, .more-grid { grid-template-columns: 1fr; }
}

html.view-mobile {
  @include mobile-layout;
  body { max-width: 480px; margin: 0 auto; padding: 12px; }
}

@media (max-width: 760px) {
  :root { @include mobile-layout; }
  body { padding: 12px; }
}
```

注意媒体查询里必须写 `:root`，写 `html` 会被基础 `:root` 的变量特异性压住，`--pad-shell` 还是 48，整个手机布局会错位。

章节条在 1080px 以下隐藏；强制手机版再把它 `display: none`，手机上只保留顶部红线。

## 7. 上线前，先修七个 bug

部署前做了一次全站体检，七个问题都是“本地看不出来、上线才露头”的：

- 首页、归档、标签、关于页的进度条永远不动，因为 `onScroll` 里只该在文章页跑的守卫提前 return；
- 拖动写 `%`、滚动写 `px`，两套坐标；
- 主题和视图按钮的 `data-tip` 被 `overflow: hidden` 裁掉；
- 文章页没有 `og:image`，分享出去是空白；
- 根路径是裸 meta refresh，302 会延迟两秒；
- `@media ≤900` 里 `.more-grid` 想变两列，被 `.cols-3` 的特异性压住；
- 关于页 `<dt>/<dd>` 少了 `<dl>`，结构不合法。

修完跑：

```bash
npx astro check
npm run build
```

当时 24 页构建通过，控制台零报错，提交 `4fe6d2d`。

## 8. 清理：删掉 53 个包，留下 Tailwind

后面又做了一次清理：手机端 CSS 两套规则合并成 mixin，删掉整块 `.toc-inline`，卸载十个用不到的包：

```bash
npm uninstall @astrojs/react react react-dom @types/react @types/react-dom \
  @astrojs/rss twikoo astro-google-analytics lucide-react lefthook
```

一共移除 53 个包。Tailwind 没删——不是舍不得，是它输出的 preflight（`box-sizing: border-box` 那一套）撑着全站布局，删了整张纸会散架。

清理后验收四个宽度：1440 下纸面 1180、阅读栏 760；860 下两列 347+347；390 下导航右缘 362、更多文章单列 318；强制手机模式 body 480。全部一致才提交 `44c9108`。

## 9. 发布：四步，缺一不可

```bash
npm run build
npx astro preview --port 4325
git add -A
git commit -m "描述这次改了什么"
git push origin main
```

推完不要只看“代码推上去了”，要等 GitHub Actions：

```bash
curl -s "https://api.github.com/repos/TPDWo/TPDWo.github.io/actions/runs?per_page=1" \
  | python3 -c "import sys,json;r=json.load(sys.stdin)['workflow_runs'][0];print(r['head_sha'][:7],r['status'],r['conclusion'])"
```

看到 `completed success`，再验线上：

- 新 CSS 文件名变了吗；
- `.toc-inline` 之类被删的选择器出现次数是不是 0；
- 根路径 `/` 是不是 0 秒跳到 `/zh/`；
- 文章页 `og:image` 是不是 `/og/{id}.png`。

OG 图不是截图，是 `src/pages/og/[...route].ts` 里用 `OGImageRoute` 按标题现生成的：深青到近黑的渐变、头像当 logo、中文用 `public/fonts/hwmc.otf`。文章如果自己写了 `ogImage` 就用它的，不写才回退到自动生成。

根路径这里说明一下：GitHub Pages 是静态托管，给不了真正的 301，所以输出的是一个 0 秒 meta refresh 加 canonical，这是它能做到的最干净的形式。

## 10. 如果你也想聊出一个站

把方法总结成五句话：

1. **一轮只改一个东西。** 同时改多个地方，是返工的来源。
2. **给数字，不给形容词。** 不说“圆一点”，说“44px，连续曲率”；不说“窄一点”，说“760px”。
3. **给参照物。** “像 iPhone 14 Pro 的圆角”“像灵动岛”，比十句描述有用。
4. **敢于否掉。** 右侧竖条、通栏磨砂条都被否过；不否掉，最后就是一堆妥协叠在一起。
5. **每次都验。** 390、860、1440 三个宽度，加上手机强制模式；构建绿不等于线上对。

复刻的最短路径：

- 脚手架和依赖（第 0 节）；
- 纸面 tokens（第 1 节）；
- 页头三开关（第 2 节）；
- 760 阅读栏（第 3 节）；
- 章节胶囊 + 顶部进度条（第 4、5 节）；
- 手机 mixin（第 6 节）；
- 内容 schema、OG、sitemap、robots；
- 构建、预览、推送、等 Actions（第 9 节）。

## 附录：这次用到的命令

```bash
# 安装依赖
npm install

# 本地开发（改样式时一直开着）
npm run dev

# 删掉旧文章：先确认自己在 src/content/posts 里
rm src/content/posts/*.md

# 构建前检查 + 构建（npm run build 本身就是这两条）
npx astro check
npm run build

# 本地预览构建结果
npx astro preview --port 4325

# 提交
git status
git add src/content/posts
git commit -m "描述这次改了什么"
git push origin main

# 看 GitHub Actions 是不是真的成功
curl -s "https://api.github.com/repos/TPDWo/TPDWo.github.io/actions/runs?per_page=1" \
  | python3 -c "import sys,json;r=json.load(sys.stdin)['workflow_runs'][0];print(r['head_sha'][:7],r['status'],r['conclusion'])"
```

## 最后

现在这个站只剩这一篇。

之前的文章都删了。不是否定它们，是想让这个站从今天开始只记录正在发生的事：一句需求、一次改动、一个命令、一次验证。这个网站本身就是这么长出来的。

网站还在 `https://tpdwo.github.io/zh/`。如果你照着这篇复刻，遇到的最大问题大概率不是代码，是网络和耐心。
