export const getFormattedDate = (date: Date) => {
    return date.toLocaleDateString("en", {
        // Two-digit day keeps every date the same width in the mono face,
        // so the date column in lists lines up
        day: "2-digit",
        month: "short",
        year: "numeric",
    });
};
