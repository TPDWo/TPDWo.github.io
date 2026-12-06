// @ts-check
import { defineConfig } from 'astro/config';

// 部署到 GitHub Pages 前，把下面的 YOURNAME 换成你的 GitHub 用户名。
// 如果仓库名就叫 <用户名>.github.io，这样填就够了；
// 如果仓库叫 blog 之类的普通名字，还需要打开 base 并把 index.astro 里的链接改成 `${base}/blog/...`
export default defineConfig({
  site: 'https://YOURNAME.github.io',
  // base: '/blog',
  markdown: {
    shikiConfig: {
      theme: 'github-dark',
      wrap: true,
    },
  },
});