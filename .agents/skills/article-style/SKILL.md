---
name: article-style
description: Validate a flavienbonvin.com blog article against the house style before publishing - title and heading capitalization, pace and structure, voice, language (American English, French false friends), links, images, code blocks and frontmatter. Use when reviewing, proofreading or checking a new or edited article in src/articles, or when asked whether an article is ready to publish.
---

# Article style check

Review a blog article (`src/articles/*.md` or `*.mdx`) against the house style and report what to fix. The rules, and the reason for each, are in `references/style-guide.md`. Read it before reviewing.

## Workflow

1. **Run the automated checks** from the repository root, on the article or articles under review:

   ```bash
   python3 .agents/skills/article-style/scripts/check-article.py src/articles/<slug>.mdx
   python3 .agents/skills/article-style/scripts/check-links.py src/articles/<slug>.mdx
   ```

   - `check-article.py` covers frontmatter, title and heading case, pace metrics, filler words, British spellings, common French false friends, bare URLs, images, code block languages and components. `ERROR` breaks a rule; `WARN` needs judgment.
   - `check-links.py` finds broken, moved and missing internal links. Its `CHECK` lines (403) are usually bot checks: confirm in a browser, don't report them as broken.
   - Title and heading case use an allowlist of proper nouns (`PROPER_NOUNS` and `PROPER_PHRASES` in the script). If a real name is flagged, say so and suggest adding it to the list.

2. **Read the whole article** and check what the scripts can't:
   - **The point lands in the first two sentences.** Quote the opening and say whether it does.
   - **The ending** gives a next step, an open question or a recommendation, not a summary.
   - **Claims are backed** by something first-hand: a measurement, a screenshot, a mistake made. Flag generic claims a model could have written.
   - **Opinions are committed to,** with the counterargument kept in its own place, not hedged into every sentence.
   - **The title's promise matches the body** (a "best" title needs an argument, not a hedge).
   - **Language that reads wrong aloud:** missing words, tense changes, sentences that change direction, false friends the script can't detect in context.
   - **Accuracy:** acronyms expanded correctly, numbers with a source, tool and product facts still current.
   - **Series articles:** the intro isn't copied from another article in the series.
   - **Newsletter mentions** keep "One article at a time. No campaigns, no filler."
   - **Work content:** flag anything about the employer's internal work for the author to clear before publishing.

3. **Report**, in this order:
   - **Verdict:** ready, ready after small fixes, or needs another pass.
   - **Must fix:** rule breaks and errors (wrong facts, broken links, `ERROR` lines). Give the line number, the current text and a suggested rewrite.
   - **Should fix:** pace and clarity issues worth the time.
   - **Consider:** judgment calls; say why, and leave the decision to the author.
   - **Pace summary:** the script's numbers (words, reading time, words per section, average sentence length, intro length) in one line, with a note on anything far from the targets in the style guide.

   Keep suggestions in the author's voice: fix the problem, don't rewrite the paragraph in a different style.

## Applying fixes

Only edit the article when asked. Then:

- Make the smallest change that fixes each issue, and keep the author's phrasing elsewhere.
- **Check whitespace around links after editing `.astro` files:** Prettier can move `</LinkInline>` onto its own line and add a space before the punctuation that follows. MDX and Markdown articles are not affected.
- If the title or `readingTime` changed, regenerate the share image with `pnpm og` and keep only that article's PNG (`git checkout -- public/og/<other files>`).
- Run `pnpm astro build` to confirm the article still builds, and rerun `check-article.py`.
- Don't commit or push unless asked.
