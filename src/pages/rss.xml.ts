import rss from "@astrojs/rss";
import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { render } from "astro:content";
import mdxRenderer from "@astrojs/mdx/server.js";
import { getAllArticles } from "@data/articles";
import xss from "xss";

// Feed readers resolve nothing: every internal URL must be absolute
const absolutize = (html: string, site: string) =>
    html.replace(/(src|href)="\/(?!\/)/g, `$1="${site.replace(/\/$/, "")}/`);

export const GET = async ({ site }: { site: URL | undefined }) => {
    const articles = await getAllArticles();
    if (!articles || !site) {
        return new Response("Not found", { status: 404 });
    }

    // Render each article like the site does, so MDX components, images
    // and code highlighting become real HTML instead of raw source
    // The renderer is imported statically: the Cloudflare runtime used to
    // prerender can't load it by path the way loadRenderers() does
    const container = await AstroContainer.create();
    container.addServerRenderer({ name: "@astrojs/mdx", renderer: mdxRenderer });

    const sorted = [...articles].sort(
        (a, b) =>
            b.data.publicationDate.getTime() - a.data.publicationDate.getTime(),
    );

    const items = await Promise.all(
        sorted.map(async (article) => {
            const { Content } = await render(article);
            const html = await container.renderToString(Content);

            return {
                title: article.data.title,
                author: `hello@flavienbonvin.com (Flavien Bonvin)`,
                pubDate: article.data.publicationDate,
                description: article.data.description,
                content: xss(absolutize(html, site.toString())),
                link: `/articles/${article.id}`,
            };
        }),
    );

    return rss({
        xmlns: { atom: "http://www.w3.org/2005/Atom" },
        title: "Flavien Bonvin blog",
        description:
            "Flavien Bonvin personal blog where I speak about web development and beyond.",
        site: site,
        items,
    });
};
