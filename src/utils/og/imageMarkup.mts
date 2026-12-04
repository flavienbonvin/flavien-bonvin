import type { Metadata } from "./interface";

// sRGB equivalents of the site's tokens (src/global.css, light theme). The
// category blocks are the fills at 90% over the background, like the article
// hero, so a shared link looks like the page it opens.
const COLORS = {
    background: "#F8F8F8",
    ink: "#222222",
    muted: "#717171",
    dev: "#19CEFE",
    beyond: "#FE7656",
    onBlock: "rgba(0, 0, 0, 0.75)",
    categoryWord: "rgba(0, 0, 0, 0.85)",
};

const PADDING_X = 72;

export const getImageMarkup = (metadata: Metadata) => {
    const isDev = metadata.type === "dev";
    const typeColor = isDev ? COLORS.dev : COLORS.beyond;
    const typeLabel = isDev ? "Dev" : "Beyond";

    return {
        type: "div",
        props: {
            style: {
                display: "flex",
                flexDirection: "column",
                width: "100%",
                height: "100%",
                backgroundColor: COLORS.background,
            },
            children: [
                // Color block, as in the article hero: tags start at the
                // middle, the category name sits large at the bottom left
                {
                    type: "div",
                    props: {
                        style: {
                            display: "flex",
                            position: "relative",
                            backgroundColor: typeColor,
                            height: "44%",
                            overflow: "hidden",
                        },
                        children: [
                            {
                                type: "div",
                                props: {
                                    style: {
                                        display: "flex",
                                        flexDirection: "column",
                                        position: "absolute",
                                        top: 40,
                                        left: "50%",
                                        rowGap: 6,
                                    },
                                    children: metadata.tags.map((tag) => ({
                                        type: "span",
                                        props: {
                                            style: {
                                                fontFamily: "BerkeleyMono",
                                                fontSize: 16,
                                                fontWeight: 400,
                                                color: COLORS.onBlock,
                                                letterSpacing: "0.1em",
                                                textTransform: "uppercase",
                                            },
                                            children: tag,
                                        },
                                    })),
                                },
                            },
                            {
                                type: "span",
                                props: {
                                    style: {
                                        position: "absolute",
                                        left: PADDING_X - 8,
                                        bottom: -4,
                                        fontFamily: "SuisseWorks",
                                        fontSize: 170,
                                        fontWeight: 700,
                                        lineHeight: 0.75,
                                        letterSpacing: "-0.05em",
                                        color: COLORS.categoryWord,
                                    },
                                    children: typeLabel,
                                },
                            },
                        ],
                    },
                },

                // Title and small print
                {
                    type: "div",
                    props: {
                        style: {
                            display: "flex",
                            flexDirection: "column",
                            flexGrow: 1,
                            padding: `40px ${PADDING_X}px 44px`,
                        },
                        children: [
                            {
                                type: "div",
                                props: {
                                    style: {
                                        display: "flex",
                                        flexGrow: 1,
                                        alignItems: "flex-start",
                                        overflow: "hidden",
                                    },
                                    children: [
                                        {
                                            type: "div",
                                            props: {
                                                style: {
                                                    fontFamily: "SuisseWorks",
                                                    fontSize: 56,
                                                    fontWeight: 700,
                                                    color: COLORS.ink,
                                                    lineHeight: 1.05,
                                                    letterSpacing: "-0.03em",
                                                    maxHeight: "180px",
                                                    overflow: "hidden",
                                                },
                                                children: metadata.title,
                                            },
                                        },
                                    ],
                                },
                            },

                            {
                                type: "div",
                                props: {
                                    style: {
                                        display: "flex",
                                        justifyContent: "space-between",
                                        alignItems: "center",
                                        flexShrink: 0,
                                    },
                                    children: [
                                        "flavien bonvin",
                                        `${metadata.readingTime} min read`,
                                    ].map((text) => ({
                                        type: "span",
                                        props: {
                                            style: {
                                                fontFamily: "BerkeleyMono",
                                                fontSize: 16,
                                                fontWeight: 400,
                                                color: COLORS.muted,
                                                letterSpacing: "0.1em",
                                                textTransform: "uppercase",
                                            },
                                            children: text,
                                        },
                                    })),
                                },
                            },
                        ],
                    },
                },
            ],
        },
    };
};
