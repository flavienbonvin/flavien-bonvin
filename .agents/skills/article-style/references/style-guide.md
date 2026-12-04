# House style for flavienbonvin.com articles

These rules come from the 2026 review of all 18 articles. Each rule says what to do and why, so edge cases can be judged on the same grounds.

## 1. Titles

- **Sentence case.** Capitalize the first word and proper nouns only: "How Obsidian improved my organization at work and home", not "How Obsidian Improved My Organization…". The site is built on Swiss typography, and sentence case reads calmer and matches the headings.
- **Proper nouns keep their capitals:** products (Next.js, Astro, Vercel, Cloudflare, Obsidian, Raycast, Zen, Arc…), book titles (Atomic Habits, The Devil in the White City), and the coined term **Slow Software**.
- **Separator: spaced en dash** ( – ), never a hyphen: "Book review – Atomic Habits". European typography convention, and a hyphen joins words rather than separating them.
- **Plain, not SEO.** No "amazing", "ultimate", "best ever", "you won't believe". If a title makes a claim ("…the best layout for developers"), the article must back it, not hedge it.
- **Under about 70 characters**, so it fits on two lines in the article header and in share images.
- Changing a title or reading time changes the share image: run `pnpm og`, and commit only the changed PNG.

## 2. Description (frontmatter)

- One or two plain sentences that say what the reader gets.
- Ends with a period.
- No "Join the journey!", "Discover…", "Let's dive in!".
- It appears in search results, link previews and RSS: write it for someone deciding whether to click.

## 3. Frontmatter

```yaml
title: Sentence case title
description: One plain sentence ending with a period.
type: DEV | BEYOND
publicationDate: YYYY-MM-DD   # zero-padded: 2024-07-08, not 2024-07-8
tags: [lowercase, tags]
readingTime: 7                # minutes of prose at ~230 words/minute, code excluded
```

- No other keys. The schema ignores them, so they only mislead (an old `editDate` sat unused for years).
- **Issue numbers (Nº) follow publication order.** Backdating an article renumbers every later one, so use the real publication date.

## 4. Pace and structure

- **State the point in the first two sentences.** Most older articles spent two or three paragraphs warming up. Context can come after the claim.
- **Intro: under about 120 words** before the first heading.
- **Length: 1,200 to 2,000 words** for most articles. Past about 2,500 they start repeating themselves; split or cut.
- **Sections: a heading roughly every 250 to 450 words.** Longer sections lose the reader; shorter ones fragment the argument.
- **Paragraphs: 2 to 5 sentences, under about 120 words.** One-sentence paragraphs are fine for emphasis, not as a habit.
- **Sentences: average 12 to 22 words, with variety.** Flag any sentence over about 35 words; it usually hides two ideas.
- **End with what's next, an open question, or a recommendation,** not a summary of the article.
- **Series articles must not reuse the same intro paragraph.** Link to the series instead.

## 5. Voice

- First person, personal, honest. This is the blog's strength; keep it.
- **Back claims with something first-hand:** a measurement, a before/after, a screenshot, a mistake you made. That is what a reader can't get from a model.
- **Commit to opinions.** Put the counterargument in its own paragraph or section instead of hedging every sentence.
- **Cut filler:** "Let's dive in", "Buckle up", "Without further ado", "Join the journey", "blazing-fast", "game changer", "amazing", "awesome", "super", "very", "really", "basically", "simply", "just", "In today's world".
- No apology for being away or for the length of the article.

## 6. Language

- **American English:** color, organize, realize, favorite, behavior, analyze.
- **Watch French false friends** (they recur in older articles):

  | Wrote | Meant |
  |---|---|
  | I had many chances | I was lucky |
  | propose an app / proposition | offer / proposal |
  | actual (= current) | current |
  | eventually (= possibly) | possibly |
  | assist to a talk | attend |
  | formation | training |
  | an information / informations / advices | some information / advice |
  | realize a project | carry out / build |
  | control (= check) | check |
  | precise (verb) | specify |
  | since 3 years | for 3 years |
  | sympathetic (= nice) | nice, friendly |

- **Read the text aloud once, after a day.** It catches what LanguageTool and Antidote miss: missing words, wrong tense, sentences that changed direction halfway.

## 7. Punctuation and typography

- **Dashes:** spaced en dash ( – ) between clauses and in titles. Never a hyphen used as a dash ("blog-a static collection").
- **Apostrophes and quotes:** curly (’ “ ”). Markdown converts straight quotes in prose; in `.astro` pages, type them.
- **Non-breaking spaces** between numbers and units (`200 million`, `64 kB`) so they don't split across lines. On a Mac, type it with Option+Space.
- **Units and currency:** `$15`, `CHF 700`, `25 MB`, `2,000 words`.
- **Lists:** parallel structure; either all full sentences with periods, or all fragments without.

## 8. Headings

- **Sentence case**, like titles.
- **No `#` (h1) in the body.** The title is the only h1 on the page.
- **No level jumps:** `##` then `###`, never `##` straight to `####`.
- Questions are fine as headings; keep them short.

## 9. Links

- **Descriptive link text.** Never a bare URL, never "click here". Screen readers often read links out of context.
- **Internal links are relative:** `/articles/slug`, not `https://flavienbonvin.com/articles/slug` or the old Ghost URLs.
- **Videos:** the site no longer embeds them. Write `Video: [Title](https://www.youtube.com/watch?v=ID), by Channel.` on its own line. Get the exact title from `https://www.youtube.com/oembed?url=VIDEO_URL&format=json`.
- **Check external links before publishing.** Products rename and move (Raycast extensions, YouTube channels, docs sites).

## 10. Images

- **Alt text describes what the image shows;** the caption carries the comment. If alt and caption are identical, screen readers read the same sentence twice.
- **No decorative classes:** no `rounded-*`, `mx-auto`, `text-center` or `text-sans` on images and captions. The site is square and flush left; the article typography styles `<figcaption>`.
- **Portrait photos:** `class="sm:w-2/3"` to keep them from dominating the column.
- Prefer screenshots and photos you made. No generic stock images (a principle from "New blog for 2024").

## 11. Code blocks

- **Always set a language:** `typescript`, `javascript`, `bash`, `json`, or `text` for file trees and output. The GitHub themes rely on it.
- Keep blocks short; show the lines that matter and say what was cut.

## 12. MDX components

- **Dated content:** articles about fast-moving tools get `<OldContent publicationYear={YYYY} />`, optionally with one line saying what changed:

  ```mdx
  import OldContent from "../components/mdx/OldContent.astro";

  <OldContent publicationYear={2022}>
      It covers the Pages Router. Since Next.js 13, the App Router…
  </OldContent>
  ```

- A `.md` article that needs a component must become `.mdx`. The URL doesn't change.

## 13. Newsletter mentions

- Keep the promise the site makes: "One article at a time. No campaigns, no filler."
- Never promise early access, bonus content or exclusive resources.

## 14. Accuracy

- Expand acronyms correctly the first time (SSG is Static Site Generation).
- Numbers need a source: your measurement, a link, or "about".
- Anything about your employer's internal work: check what you may share before publishing.
