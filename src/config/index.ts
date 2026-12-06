import { Github } from "lucide-react"

export const defaultLanguage: string = "zh"

const site = "https://tpdwo.github.io"

export const common = {
  domain: site,
  meta: {
    favicon: "/avatar.jpg",
    url: site,
  },
  googleAnalyticsId: "",
  social: [
    {
      icon: Github,
      label: "GitHub",
      link: "https://github.com/TPDWo",
    },
  ],
  rss: true,
  navigation: {
    home: true,
    archive: true,
    custom: [],
    links: true,
    about: true,
  },
  latestPosts: 8,
  comments: {
    enabled: false,
    twikoo: {
      enabled: false,
      envId: import.meta.env.PUBLIC_TWIKOO_ENV_ID ?? "",
    },
  },
}

export const zh = {
  ...common,
  siteName: "Soon's Blog",
  tagline: "Tech · Images · Life",
  meta: {
    ...common.meta,
    title: "Soon's Blog",
    slogan: "记录技术、影像与生活",
    description: "Soon 的个人博客，写技术笔记、影像创作与日常观察。",
  },
  navigation: {
    ...common.navigation,
    custom: [],
  },
  pageMeta: {
    archive: {
      title: "归档",
      description: "这里是我写过的所有文章",
      ogImage: "/images/page-meta/zh/archive.png",
    },
    links: {
      title: "朋友们",
      description: "一些我常看的站点",
      ogImage: "/images/page-meta/zh/links.png",
    },
    about: {
      title: "关于",
      description: "关于我和这个博客",
      ogImage: "/images/page-meta/zh/about.png",
    },
  },
}

export const en = zh