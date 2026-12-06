import type { APIRoute } from "astro"
import { cnDate, getPostsByLocale, readingTime } from "~/utils"

export const GET: APIRoute = async () => {
  const posts = await getPostsByLocale("zh")

  const items = posts.map((post) => ({
    title: post.data.title,
    description: post.data.description ?? "",
    tags: post.data.tags ?? [],
    date: cnDate(post.data.pubDate),
    minutes: readingTime(post.body),
    url: `/zh/posts/${post.id}/`,
  }))

  return new Response(JSON.stringify(items), {
    headers: {
      "Content-Type": "application/json; charset=utf-8",
    },
  })
}
