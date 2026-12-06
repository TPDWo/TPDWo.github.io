import mdx from "@astrojs/mdx"
import react from "@astrojs/react"
import sitemap from "@astrojs/sitemap"
import tailwind from "@astrojs/tailwind"
import { pluginCollapsibleSections } from "@expressive-code/plugin-collapsible-sections"
import { pluginLineNumbers } from "@expressive-code/plugin-line-numbers"
import expressiveCode from "astro-expressive-code"
import { defineConfig } from "astro/config"

import robotsTxt from "astro-robots-txt"

// https://astro.build/config
export default defineConfig({
  output: "static",
  prefetch: true,
  site: "https://tpdwo.github.io",
  vite: {
    worker: {
      plugins: () => [],
    },
  },
  integrations: [
    react(),
    tailwind(),
    sitemap(),
    expressiveCode({
      plugins: [pluginCollapsibleSections(), pluginLineNumbers()],
      themes: ["github-dark-default"],
      defaultProps: {
        showLineNumbers: true,
      },
      styleOverrides: {
        borderRadius: "16px",
        borderWidth: "1px",
        codeFontSize: "0.875rem",
        uiFontSize: "0.8rem",
        frames: {
          inlineButtonForeground: "#d8d8dc",
        },
      },
    }),
    mdx(),
    robotsTxt(),
  ],
})
