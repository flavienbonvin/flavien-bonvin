import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { existsSync, mkdirSync, readdirSync, readFileSync } from "node:fs";
import type { Article, Metadata } from "./interface";
import { decompress } from "wawoff2";

const ROOT = dirname(fileURLToPath(import.meta.url));
const PROJECT = join(ROOT, "../../..");

const ARTICLES_DIR = join(PROJECT, "src/articles");
const FONT_DIR = join(PROJECT, "src/assets/fonts");
const IMAGES_DIR = join(PROJECT, "public/og");
const OG_DIR = join(PROJECT, "src/utils/og");

export const getArticlePath = (): Article[] => {
    if (!existsSync(ARTICLES_DIR)) {
        return [];
    }

    const articles = readdirSync(ARTICLES_DIR);
    return articles.map((article) => {
        return { path: join(ARTICLES_DIR, article), fileName: article };
    });
};

// The share images use the same fonts as the site. Satori can't read woff2,
// so the files are decompressed in memory: no converted copies on disk.
const readWoff2 = async (fileName: string) => {
    const ttf = await decompress(readFileSync(join(FONT_DIR, fileName)));
    return Buffer.from(ttf);
};

export const getFonts = async () => {
    return {
        suisseWorksBold: await readWoff2("SuisseWorks-Bold-WebS.woff2"),
        berkeleyMono: await readWoff2("BerkeleyMono-Regular.woff2"),
        berkeleyMonoBold: await readWoff2("BerkeleyMono-Bold.woff2"),
    };
};

export const getImagePath = (metadata: Metadata) => {
    const path = metadata.fileName.replace(/\.mdx?$/, ".png");
    return join(IMAGES_DIR, path);
};

export const createOGFolder = () => {
    if (!existsSync(IMAGES_DIR)) {
        mkdirSync(IMAGES_DIR, { recursive: true });
    }
};

export const getOGDirFolder = () => {
    return OG_DIR;
};
