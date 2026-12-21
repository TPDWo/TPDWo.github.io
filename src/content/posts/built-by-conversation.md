---
title: "这个网站，是一句一句聊出来的"
description: "从一张 1180px 的纸、760px 阅读栏，到会跟着标题走的灵动岛章节胶囊——把几十轮真实对话、关键代码、七处排障与上线验收按施工顺序完整拆开，照着就能复刻。"
pubDate: 2026-12-06
heroImage: "/images/covers/mac.jpg"
tags: ["建站", "Astro", "AI"]
---

打开现在这个网站，映入眼帘的其实只有三层极简的结构：铺在浅灰底色上的一张 1180px 宽的纸、居中收束的 760px 阅读栏，以及随着滚动浮现的顶部磨砂章节胶囊。

它不是某一次「帮我生成一个博客」的提示词变出来的魔术，而是在这台 Mac 上经历了几十轮来回拉扯，一句一句改出来的成品：我指着屏幕说哪里不对，AI 动手改；我切到手机和桌面再量一遍，指着下一处偏差让它继续改。这篇文章不讲虚的理念，直接按真实施工顺序拆开——每一轮我怎么提需求、背后踩了什么坑、落了哪几行代码和命令、上线前怎么验收。看完这一篇，你可以按图索骥复刻出一个一模一样的站。

## 0. 先把脚手架搭起来

动手前需要准备三样东西：Node 20+、Git，以及一个空的 GitHub 仓库。技术栈选得很克制：Astro 5 搭配 TypeScript，样式主体交给 SCSS，Tailwind 只保留基础的 preflight 重置规则，代码块用 expressive-code，社交分享 OG 图交给 `astro-og-canvas` 在构建时自动绘制。完整源码放在 `https://github.com/TPDWo/TPDWo.github.io`，随时可以 clone 下来对照；但我更建议从空项目亲手搭一遍——直接复制只能拿到结果，亲手装一遍才知道每个依赖、每层目录为什么存在。

```bash
npm create astro@latest astro-blog -- --template minimal
cd astro-blog
npx astro add mdx sitemap tailwind
npm i astro-expressive-code @expressive-code/plugin-collapsible-sections \
  @expressive-code/plugin-line-numbers astro-og-canvas astro-robots-txt sass
```

所有功能收敛后，整个项目的骨架非常干净，一眼就能看清每个文件的职责：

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

在 `astro.config.mjs` 里把 `site` 填成 `https://tpdwo.github.io`，`output` 设为 `"static"`。仓库对应 `TPDWo/TPDWo.github.io`，代码推上去后由 GitHub Actions 自动构建并部署到 GitHub Pages，全程不需要手动传产物。

## 1. 第一句话：我要一张纸，不是一个卡片

第一版页面是传统网站那种铺满整个浏览器窗口的布局，看着空荡荡的。从第二版开始，我提出了第一条定调的需求：在浅灰色的背景底板上，放一张有呼吸感的白纸，四角要圆润自然。

这里最容易做偏的地方，是把「纸」做成廉价的「圆角卡片」。为了让视觉重心稳下来，颜色、留白、圆角与阴影前后调了四轮，最终定稿成这一组 CSS 变量：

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

别小看 `44px` 这个数字，它是肉眼试了四遍才敲定的：34px 太生硬，一眼就像普通 UI 卡片；38px 在直边和圆弧交界处还有轻微的视觉折角；直到拉到 44px 再叠加 `corner-shape: squircle` 连续曲率，整块白色区域才终于有了「一张厚纸浮在桌面上」的温润感。对于暂不支持 `squircle` 的浏览器，这段 `@supports` 会静默回退到普通圆角，观感依然协调。

## 2. 页头：克制的三枚开关

页头设计放弃了花哨的 Banner，左侧只放纯文字站名 `Soon's Blog`，底下跟一行极轻的副标 `Tech · Images · Life`；中间放四项核心导航：首页、目录、标签、关于；最右侧排开三枚实用图标——搜索、视图切换与深浅主题。

**搜索**走的是静态站最轻量的路线：构建阶段生成一份 `/search-index.json`，只收标题、摘要、标签、日期和链接五个字段；前端按需读取并在本地过滤，支持 `⌘K` 快捷键唤起、键盘上下键选条目、回车直接跳转，完全不依赖外部搜索服务。

**视图**设计了三态：自动、桌面版、手机版。选桌面版时把 `meta viewport` 改写为 `width=1200`，选手机版时改写为 `width=430` 并给 `html` 挂上 `view-mobile` 类，随后触发页面刷新。为了不让用户切完视图又得重新找读到哪一行，刷新前先把当前 `scrollY` 存进 `sessionStorage`，等页面 `load` 完成立刻把滚动条恢复到原位。

**主题**同样提供三态：浅色、深色、跟随系统。选中后写入 `localStorage.theme`，为了杜绝深色模式下打开网页先白屏闪一下的尴尬，把判断脚本提前塞进 `<head>` 里同步执行：

```js
var mode = localStorage.getItem("theme") || "auto"
var dark = mode === "dark" ||
  (mode === "auto" && matchMedia("(prefers-color-scheme: dark)").matches)
if (dark) document.documentElement.classList.add("dark")
```

点击切换时也不是生硬地一闪而过：支持 View Transitions 的浏览器会以鼠标点击点为圆心做一次平滑的圆形扩散过渡；不支持的浏览器优雅退回 400ms 淡入；代码里还专门兜了一道 420ms 的超时保险，防止某些环境下过渡动画被挂起导致主题颜色卡死不切。

## 3. 文章页：把字稳稳收进 760px

最早的文章页也是通栏铺开的。通栏刚点开时显得很大气，真坐下来读超过五百字就会发现眼睛极累——单行跨度太宽，视线扫到行尾再折回下一行开头时，很容易串行跳读。

把正文收束成 760px 单栏居中后，阅读体验立刻变安静了：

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

760px 宽度配 17px 字号，一行大约落在 38 到 42 个汉字，再给到 1.9 的行高，恰好是中文长文扫读最省眼的节奏。切到手机端时按比例微调为 16.5px 字号、1.88 行高，主标题降到 27px，保证小屏下不会把一个短标题折成三四行。

每篇文章顶部的 frontmatter 也保持极简，URL 里的 `slug` 直接复用文件名，不另造映射表：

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

内容集合在 `src/content.config.ts` 里用 `glob` 扫描 `src/content/posts/**/*.{md,mdx}`，日期字段用 `z.coerce.date()`，写 `2026-12-06` 这样的裸日期字符串就能直接解析成日期对象。

## 4. 阅读进度：从右侧竖条打磨成顶部灵动岛

整个建站过程里，改动最密集、对话轮次最多的一块就是阅读进度与章节指示。前后推翻重做了八小步，每一步都对应一句极其具体的反馈。

### 4.1 否掉右侧竖条，换成顶部章节条

第一版放的是右侧竖向进度条配百分比数字，看着像监控仪表盘。我直接否掉了它，原话是：「还原都去掉，我想要的是那种标题和副标题阅读进度。」右侧整套代码删干净，改在页面顶部挂一条随滚动更新的章节条：实时显示当前正在读的 `h2`，若进入子节就把 `h3` 一并亮出来。

### 4.2 两条进度线太吵，只留一条红线

初版章节条上叠了两条线——一条标全篇总进度，一条标当前章节进度，视觉上显得局促又喧宾夺主。我说：「把章节条第二行的那条进度条删掉，只留第一条红色的。」删完之后，整个顶部只剩一条 2.5px 细的红线，画面立刻清爽下来。

### 4.3 让进度条能拖动，给章节条加上磨砂玻璃

紧接着提出交互与质感要求：「让这两条进度条能被鼠标拖动，同时为这个章节条添加磨砂玻璃效果。」章节条补上高饱和度模糊滤镜：

```css
background: color-mix(in srgb, var(--paper) 62%, transparent);
-webkit-backdrop-filter: blur(10px) saturate(1.4);
backdrop-filter: blur(10px) saturate(1.4);
```

顶部进度条同步绑定 `pointerdown / pointermove / pointerup` 事件，鼠标按住就能指哪拖哪、实时跳转页面位置。

### 4.4 砍掉左侧文章名，居中收进大圆角胶囊

长文标题本来就在页面开头看过一遍，一直挂在顶部左侧纯属重复占位。下一句指令是：「把章节条左侧标题删掉只留右侧章节，然后把右侧章节居中，这个章节条也有跟页面统一的圆角。」DOM 结构精简到只剩两个 `span`，用 `justify-content: center` 居中，外框拉出 55px 的胶囊大圆角。

### 4.5 拖动跟不上、缺少抓手光标：统一坐标模型

上手一拖，两个毛病立刻暴露：「圆点我一拖快了进度条跟不上」「桌面版进度条鼠标挪到那里没有滑块光标」。顺藤摸瓜查出根因是两套坐标系打架：拖动回调里给圆点写的是百分比 `%`，滚动回调里写的却是像素 `px`，一快拖两边数值互相覆盖。把两处收口成同一个 `paintBar(p)` 函数，每次都按进度条此刻真实的 `getBoundingClientRect()` 换算像素：

```js
function paintBar(p) {
  var r = bar.getBoundingClientRect()
  var x = Math.max(5, Math.min(r.width - 5, p * r.width))
  barFill.style.transform = "scaleX(" + p + ")"
  barKnob.style.left = x + "px"
}
```

鼠标悬停加上 `cursor: grab`，按下拖动切为 `grabbing`；用 `::after` 伪元素铺出 18px 高的隐形命中区，免得用户拿鼠标瞄 2.5px 的细线瞄到怀疑人生；再加一条 `touch-action: none`，防止手机手指拖动进度条时被浏览器误判成下拉页面。

### 4.6 嫌左右不等距，干脆改成灵动岛形态

全宽磨砂条总给人一种文字飘在半空、贴边不对称的别扭感。我的原话是：「文字与底部磨砂边缘并不等距离……改成和灵动岛一样的胶囊。」把宽度改成 `width: max-content`，让胶囊紧贴文字内容自适应伸缩：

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

改完拿开发者工具实测，文字到左右边缘各 21px，到上下边缘各 11px，四边终于严丝合缝。

### 4.7 让圆点稳稳骑在红线正中

接着修最后一点微小的视觉错位：「让那个进度条圆点骑着进度条，让圆点中心对齐进度条中心。」彻底弃用容易叠错的 `translateX(-50%)`，改用最干脆的负外边距把 10px 圆点的几何中心钉死在红线中轴上：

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

`left` 全部交给 JS 用像素写入，圆点中心自然死死压在红线正中。红线本身贴在 `top: 0`，圆点最上方在页面顶沿会被轻微裁掉几像素，反而显得更利落。

### 4.8 最后一笔：文字加粗

收尾时发现 13px 的细体字浮在半透明磨砂底上有点发虚，补了一句「给章节条文字进行加粗」，把 `font-weight` 从 500 提到 600，滚动经过任何深浅色块时都能一眼读清。

## 5. 关键代码：进度条与章节条

整条进度条的 HTML 只有极简的一行，`i` 充当红色进度填充条，`b` 是那个 10px 的圆点：

```html
<div class="progress" id="progress" aria-hidden="true"><i></i><b></b></div>
```

滚动监听与鼠标拖动共用同一套坐标换算，确保不管滚多快、拖多急都不会分家：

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

章节胶囊的判定逻辑同样直白：遍历正文里的标题节点，找出最后一个已经滚过屏幕上方 96px 基准线的 `h2`，把它和归属其下的最新 `h3` 填进胶囊；只有当页面滚过文章头部之后胶囊才滑落现身，避免在刚打开文章时和主标题打架。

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

## 6. 手机端：不是等比缩小，而是换一套规则

移动端的适配在 SCSS 里被收拢成同一个 `@mixin mobile-layout`，由「手动强制手机视图」和「真实小屏媒体查询」两处共同引用，杜绝两份样式各自演进最后对不上的老毛病：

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

这里藏着一个极容易踩的 CSS 特异性坑：媒体查询里必须写 `:root` 而不是 `html`。如果写成 `html`，基础 `:root` 里声明的变量优先级会把它压住，`--pad-shell` 依然卡在桌面端的 48px，整个手机端边距瞬间错位。另外，章节胶囊在视口宽度低于 1080px 时自动隐藏，强制手机模式再显式 `display: none`，小屏上只留顶部那条红线，不抢本来就紧俏的垂直空间。

## 7. 上线前，先清掉七个隐蔽 bug

真正推送上线前，对全站做了一次彻底体检，一口气揪出七个「开发时扫一眼看不出来、上线一用全露馅」的毛病：

- 首页、归档、标签、关于页的进度条永远纹丝不动，因为 `onScroll` 里原本只针对文章页的守卫条件把其他页面提前 return 掉了；
- 拖动进度条写 `%`、滚动页面写 `px`，两套单位在快速拖拽时互相打架；
- 主题和视图按钮的 `data-tip` 悬停提示被父容器 `overflow: hidden` 齐刷刷裁掉，鼠标放上去什么也看不见；
- 文章页漏配了 `og:image`，链接发到聊天软件里卡片一片空白；
- 根路径用了裸的 meta refresh，导致跳转延迟两秒；
- `@media ≤900` 里想把 `.more-grid` 收成两列，结果被 `.cols-3` 更高的选择器特异性死死压住；
- 关于页里的 `<dt>/<dd>` 漏掉了外层包裹的 `<dl>`，HTML 语义结构不合法。

七处全部修完，跑一遍类型检查与正式构建：

```bash
npx astro check
npm run build
```

当时一共生成 24 个静态页面，控制台零报错零警告，打下提交 `4fe6d2d`。

## 8. 瘦身清理：卸掉 53 个无用包，却死守 Tailwind

网站跑稳之后，又专门腾出时间做了一次减法：把手机端两套手抄样式合并进同一个 mixin，把早就废弃的 `.toc-inline` 整段清掉，顺手卸载十个彻底用不到的依赖包：

```bash
npm uninstall @astrojs/react react react-dom @types/react @types/react-dom \
  @astrojs/rss twikoo astro-google-analytics lucide-react lefthook
```

连带子依赖一共清掉了 53 个包。唯独 Tailwind 留了下来——不是舍不得，而是它注入的 preflight（以 `box-sizing: border-box` 为核心的默认样式重置）正托着整站布局，贸然删掉它，整张 1180px 的纸会立刻散架。

瘦身之后按四个关键宽度逐项量尺寸验收：1440px 宽屏下纸面 1180px、阅读栏 760px；860px 中屏下两列卡片精准落在 347+347；390px 手机屏下导航右缘 362、更多文章单列 318；强制手机模式下 body 宽度 480。四档像素严丝合缝，才打下提交 `44c9108`。

## 9. 发布验收：四步缺一不可

每次改动上线都固定走完这四步：

```bash
npm run build
npx astro preview --port 4325
git add -A
git commit -m "描述这次改了什么"
git push origin main
```

代码推上去并不等于大功告成，必须盯住 GitHub Actions 跑完：

```bash
curl -s "https://api.github.com/repos/TPDWo/TPDWo.github.io/actions/runs?per_page=1" \
  | python3 -c "import sys,json;r=json.load(sys.stdin)['workflow_runs'][0];print(r['head_sha'][:7],r['status'],r['conclusion'])"
```

亲眼看到 `completed success` 后，还要对照线上页面查四件事：新构建出来的 CSS 文件哈希有没有更新；被删掉的 `.toc-inline` 等废弃选择器在产物里的出现次数是不是 0；访问根路径 `/` 能不能 0 秒跳到 `/zh/`；文章页的 `og:image` 是否正确指向 `/og/{id}.png`。

这里的 OG 分享图不是提前截的死图，而是由 `src/pages/og/[...route].ts` 调用 `OGImageRoute` 按每篇文章标题实时画出来的：深青过渡到近黑的背景、站点头像作徽标、中文字体加载 `public/fonts/hwmc.otf`。如果文章在 frontmatter 里指定了专属 `ogImage` 就优先用它，没写就自动回退到这套生成图。至于根路径跳转，因为 GitHub Pages 是纯静态托管、给不了服务端 301，输出一个 0 秒 meta refresh 搭配 canonical 已经是静态站能做到的最干净方案。

## 10. 如果你也想靠对话聊出一个站

把几十轮磨合压成五条能直接复用的心法：

1. **一轮只改一个点。** 一次把三个地方塞进同一句话里改，几乎必然引发连锁返工。
2. **给精确数字，少给模糊形容词。** 别说「再圆润一点」，直接说「44px，连续曲率」；别说「栏宽收窄些」，直接给「760px」。
3. **善用现成参照物。** 一句「像 iPhone 14 Pro 的圆角」「像灵动岛一样的胶囊」，胜过十句抽象形容。
4. **不合适就干脆否掉。** 右侧竖进度条和通栏磨砂条都是毫不犹豫整套删掉重来的；舍不得删，最后只会堆成一堆妥协的补丁。
5. **每次改完都跨宽度实测。** 390、860、1440 三个常规宽度再加一个强制手机模式，本地构建绿灯永远不等于线上观感正确。

如果你准备照着复刻，最短的施工路径就是按顺序搭好这八块：脚手架和依赖（第 0 节）→ 纸面 tokens（第 1 节）→ 页头三开关（第 2 节）→ 760px 阅读栏（第 3 节）→ 章节胶囊与顶部进度条（第 4、5 节）→ 手机端 mixin（第 6 节）→ 内容 schema、OG 图、sitemap 与 robots → 构建、本地预览、推送并核验 Actions（第 9 节）。

## 附录：全程用到的核心命令

```bash
# 安装依赖
npm install

# 本地开发（调样式时一直开着实时看）
npm run dev

# 删掉旧文章：先确认自己在 src/content/posts 里
rm src/content/posts/*.md

# 构建前类型检查 + 正式构建（npm run build 本身包含这两步）
npx astro check
npm run build

# 本地预览最终构建产物
npx astro preview --port 4325

# 提交并推送
git status
git add src/content/posts
git commit -m "描述这次改了什么"
git push origin main

# 确认 GitHub Actions 是否真正成功
curl -s "https://api.github.com/repos/TPDWo/TPDWo.github.io/actions/runs?per_page=1" \
  | python3 -c "import sys,json;r=json.load(sys.stdin)['workflow_runs'][0];print(r['head_sha'][:7],r['status'],r['conclusion'])"
```

## 最后

清理完旧文的那一刻，这个站上只剩下眼前这一篇。

删掉过去那些零散文章并不是否定它们，而是想让这个角落从今天起只留下真实发生过的记录：一句具体的需求、一次克制的改动、一条能跑通的命令、一遍扎实的验收。这个网站本身，就是这样一砖一瓦长出来的。

站点现在就停在 `https://tpdwo.github.io/zh/`。如果你也打算顺着这份笔记复刻一遍，途中最容易卡住你的大概率不是那几百行代码，而是网络环境与反复微调像素时的那点耐心。
