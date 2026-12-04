import { getCollection, type CollectionEntry } from "astro:content";
import { ArticleType } from "../interface";

export const getAllArticles = async () => {
    return await getCollection("articles");
};

const sortArticlesByPublicationDate = (
    a: CollectionEntry<"articles">,
    b: CollectionEntry<"articles">,
) => {
    return b.data.publicationDate.getTime() - a.data.publicationDate.getTime();
};

export const getDevArticles = async (limit?: number) => {
    const articles = await getAllArticles();

    return articles
        .filter((article) => article.data.type === ArticleType.DEV)
        .sort(sortArticlesByPublicationDate)
        .slice(0, limit);
};

export const getBeyondArticles = async (limit?: number) => {
    const articles = await getAllArticles();

    return articles
        .filter((article) => article.data.type === ArticleType.BEYOND)
        .sort(sortArticlesByPublicationDate)
        .slice(0, limit);
};

// Issue number of an article: its position in the whole archive, oldest
// first, like a periodical. Stable as long as dates don't change.
export const getArticleNumbers = async () => {
    const articles = await getAllArticles();
    const sorted = [...articles].sort(
        (a, b) =>
            a.data.publicationDate.getTime() - b.data.publicationDate.getTime(),
    );
    return new Map(sorted.map((article, index) => [article.id, index + 1]));
};

export const formatArticleNumber = (number = 0) =>
    `Nº ${String(number).padStart(3, "0")}`;
