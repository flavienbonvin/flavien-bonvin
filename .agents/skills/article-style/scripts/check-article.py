#!/usr/bin/env python3
"""Automated style checks for flavienbonvin.com articles.

Usage:
    python3 check-article.py path/to/article.mdx [more files...]
    python3 check-article.py --all            # every article in src/articles

Reports findings as ERROR (breaks a house rule), WARN (likely issue, judge it)
and INFO (pace metrics), with line numbers. Standard library only.

The rules and their reasons live in ../references/style-guide.md.
"""

import os
import re
import sys

# --- Configuration -----------------------------------------------------------

WORDS_PER_MINUTE = 230
ALLOWED_FRONTMATTER = {"title", "description", "type", "publicationDate", "readingTime", "tags"}

# Words allowed to keep a capital letter inside titles and headings. Extend
# this list when a new product or name shows up.
PROPER_NOUNS = {
    "I", "I'm", "I’m", "I've", "I’ve", "I'd", "I’d", "I'll", "I’ll",
    "Next.js", "NextJS", "React", "Astro", "Vercel", "Cloudflare", "Netlify", "TypeScript", "JavaScript",
    "Tailwind", "Prettier", "Biome", "Rome", "ESLint", "Vitest", "Jest", "Node", "Shiki", "Satori", "MDX",
    "Obsidian", "Tana", "Logseq", "Roam", "Notion", "Bear", "Things", "Raycast", "Alfred", "Spotlight",
    "Zen", "Arc", "Firefox", "Chrome", "Chromium", "Safari", "Minecraft", "Microsoft", "Apple", "Google",
    "Proton", "Mail", "Calendar", "Lumo", "Orchard", "Jira", "GitLab", "GitHub", "Sentry", "Figma",
    "Slow", "Software",  # the coined term "Slow Software"
    "Atomic", "Habits", "Devil", "White", "City", "Chicago", "James", "Clear", "Erik", "Larson",
    "Cafelat", "Robot", "Comandante", "Nespresso", "Jura",
    "Switzerland", "Swiss", "Lausanne", "Geneva", "Lake", "Alps", "US", "UK", "EU",
    "ANSI", "ISO", "JIS", "QWERTY", "QWERTZ", "AZERTY", "CSS", "HTML", "JS", "API", "SSR", "SSG", "ISR", "CSR",
    "AI", "LLM", "UI", "UX", "SEO", "CDN", "RSS", "OG", "PDF", "URL", "DNS", "CSP", "KV",
    "Picture-in-Picture", "MacBook", "macOS", "iOS", "Android", "Windows", "Linux",
    "YouTube", "Reddit", "Twitter", "LinkedIn", "Slack", "Discord", "Spotify",
}

# Multi-word names that are conventionally capitalized
PROPER_PHRASES = [
    "Slow Software", "Atomic Habits", "The Devil in the White City", "Server Side Rendering", "Server-Side Rendering",
    "Static Site Generation", "Incremental Static Regeneration", "Client Side Rendering", "Single Page Application",
    "Core Web Vitals", "Lake Geneva", "Proton Mail", "Proton Calendar", "Firefox Labs", "Multi-Account Containers",
]

FILLER = [
    "let's dive in", "let's dive", "dive into", "buckle up", "without further ado", "join the journey",
    "blazing-fast", "blazing fast", "game changer", "game-changer", "in today's world", "in this day and age",
    "at the end of the day", "it goes without saying", "needless to say", "amazing", "awesome",
]
WEAK_WORDS = ["very", "really", "basically", "simply", "just", "actually", "super", "quite", "pretty"]

BRITISH = {
    r"\bcolour": "color", r"\borganis(e|ed|es|ing|ation)": "organiz…", r"\brealis(e|ed|es|ing)": "realiz…",
    r"\bfavourite": "favorite", r"\bbehaviour": "behavior", r"\banalys(e|ed|es|ing)\b": "analyz…",
    r"\bprioritis(e|ed|es|ing)": "prioritiz…", r"\bcustomis(e|ed|es|ing|ation)": "customiz…",
    r"\boptimis(e|ed|es|ing|ation)": "optimiz…", r"\bspecialis(e|ed|es|ing)": "specializ…",
    r"\bsynchronis(e|ed|es|ing|ation)": "synchroniz…", r"\bcentre\b": "center", r"\blicence\b": "license (noun)",
}

FALSE_FRIENDS = {
    r"\bhad (many|a lot of|lots of) chances?\b": "luck: 'I was lucky'",
    r"\bpropos(e|es|ed|ing) (a|an|the) (app|service|feature|product|game)": "'offer'",
    r"\bpropositions?\b": "'proposal(s)'",
    r"\bassist(ed|ing)? (to|at)\b": "'attend'",
    r"\bformations?\b": "'training'",
    r"\ban information\b|\binformations\b|\badvices\b|\bcompetences\b": "uncountable in English",
    r"\brealis(e|ed|ing)|realiz(e|ed|ing) (a|the|my) (project|app|website|feature)": "'build' / 'carry out'",
    r"\bsince \d+ (years|months|weeks|days)\b": "'for N years'",
    r"\bsympathetic\b": "'nice' / 'friendly'?",
    r"\bactual(ly)? (version|state|situation|job)\b": "'current'?",
}

# --- Helpers -----------------------------------------------------------------


def find_root(start):
    d = os.path.abspath(start)
    while d != "/":
        if os.path.isdir(os.path.join(d, "src", "articles")):
            return d
        d = os.path.dirname(d)
    return None


def split_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text, 0
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, text[m.end():], m.group(0).count("\n")


def prose_lines(body, offset):
    """Yield (line_number, line) for prose, skipping code blocks, imports and JSX."""
    in_code = False
    for i, line in enumerate(body.split("\n"), start=offset + 1):
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or line.startswith(("import ", "|")) or re.match(r"^\s*</?[A-Za-z]", line) or re.match(r"^\s{4,}\S", line):
            continue
        yield i, line


def strip_markup(text):
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", "", text)
    return re.sub(r"[*_>#|]", "", text)


def words(text):
    return re.findall(r"[A-Za-z0-9’'][A-Za-z0-9’'\-.]*", text)


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z“\"(])", text.strip())
    return [s for s in parts if len(words(s)) > 0]


def capitalized_inside(title):
    """Words after the first that carry a capital but aren't allowed to."""
    out = []
    for phrase in PROPER_PHRASES:
        title = title.replace(phrase, phrase.lower().replace(" ", "_"))
    tokens = title.split()
    for idx, tok in enumerate(tokens[1:], start=1):
        word = tok.strip("“”\"'’()[]?!.,:;")
        prev = tokens[idx - 1]
        if not word or not word[0].isupper():
            continue
        if prev.endswith((":", "–", ".", "?", "!")) or prev in ("–", "-"):
            continue  # a new clause may start with a capital
        if word in PROPER_NOUNS or word.isupper() or re.match(r"^[A-Z][a-z]+[A-Z]", word):
            continue
        out.append(word)
    return out


# --- Checks ------------------------------------------------------------------


def check(path):
    findings = []

    def add(level, line, msg):
        findings.append((level, line, msg))

    text = open(path, encoding="utf-8").read()
    fm, body, fm_lines = split_frontmatter(text)
    is_mdx = path.endswith(".mdx")

    # Frontmatter
    missing = ALLOWED_FRONTMATTER - set(fm)
    if missing:
        add("ERROR", 1, f"frontmatter is missing: {', '.join(sorted(missing))}")
    for key in set(fm) - ALLOWED_FRONTMATTER:
        add("ERROR", 1, f"unknown frontmatter key '{key}' (the schema ignores it)")
    if fm.get("publicationDate") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fm["publicationDate"]):
        add("ERROR", 1, f"publicationDate '{fm['publicationDate']}' must be YYYY-MM-DD, zero-padded")
    if fm.get("type") and fm["type"] not in ("DEV", "BEYOND"):
        add("ERROR", 1, f"type '{fm['type']}' must be DEV or BEYOND")
    if fm.get("tags") and re.search(r"[A-Z]", fm["tags"]):
        add("WARN", 1, f"tags should be lowercase: {fm['tags']}")

    title = fm.get("title", "")
    if title:
        caps = capitalized_inside(title)
        if caps:
            add("WARN", 1, f"title may not be in sentence case: capitals on {', '.join(caps)} (proper nouns? extend PROPER_NOUNS)")
        if re.search(r"\s-\s", title):
            add("ERROR", 1, "title uses a hyphen as separator: use a spaced en dash ' – '")
        if len(title) > 70:
            add("WARN", 1, f"title is {len(title)} characters (aim for under 70)")
        for f in FILLER:
            if f in title.lower():
                add("WARN", 1, f"title contains '{f}': plain titles read better")

    desc = fm.get("description", "")
    if desc:
        if not desc.endswith((".", "?", "!")):
            add("ERROR", 1, "description must end with a period")
        for f in FILLER + ["discover", "join me"]:
            if re.search(rf"\b{re.escape(f)}\b", desc.lower()):
                add("WARN", 1, f"description contains '{f}'")

    # Headings
    nocode = re.sub(r"```[\s\S]*?```", lambda m: "\n" * m.group(0).count("\n"), body)
    prev_level = 1
    for i, line in enumerate(nocode.split("\n"), start=fm_lines + 1):
        m = re.match(r"^(#{1,6}) (.*)$", line)
        if not m:
            continue
        level, heading = len(m.group(1)), m.group(2)
        if level == 1:
            add("ERROR", i, f"h1 in the body ('{heading[:40]}'): the title is the only h1")
        if level > prev_level + 1:
            add("ERROR", i, f"heading jumps from h{prev_level} to h{level}")
        prev_level = level
        caps = capitalized_inside(heading)
        if caps:
            add("WARN", i, f"heading may not be in sentence case: '{heading}' (capitals on {', '.join(caps)})")

    # Prose-level checks
    prose = list(prose_lines(body, fm_lines))
    for i, line in prose:
        low = line.lower()
        if re.match(r"^\s*https?://\S+\s*$", line):
            add("ERROR", i, "bare URL: use descriptive link text (videos: 'Video: [Title](url), by Channel.')")
        if re.search(r"\]\(https?://(www\.)?flavienbonvin\.com", line):
            add("WARN", i, "internal link is absolute: use a relative /articles/slug link")
        for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", line):
            if m.group(1).strip().lower() in ("here", "click here", "this link", "link", "this"):
                add("WARN", i, f"vague link text '{m.group(1)}'")
        text = strip_markup(line)
        own = re.sub(r"\[[^\]]*\]\([^)]*\)", "LINK", re.sub(r"`[^`]*`", "CODE", line))
        own = re.sub(r"\[[^\]]*$", "LINK", own)  # link text that wraps to the next line
        if re.search(r"\w\s-\s\w", own):
            add("WARN", i, "hyphen used as a dash: use a spaced en dash ' – '")
        if re.search(r"\S  +\S", own.strip()):
            add("WARN", i, "double space")
        for f in FILLER:
            if re.search(rf"\b{re.escape(f)}\b", low):
                add("WARN", i, f"filler: '{f}'")
        for pattern, fix in BRITISH.items():
            for m in re.finditer(pattern, low):
                add("WARN", i, f"British spelling '{m.group(0)}': American English is {fix}")
        for pattern, fix in FALSE_FRIENDS.items():
            for m in re.finditer(pattern, low):
                add("WARN", i, f"possible French false friend '{m.group(0)}': {fix}")
        for s in sentences(text):
            n = len(words(s))
            if n > 35:
                add("WARN", i, f"long sentence ({n} words): '{s[:60]}…'")

    # Images
    for m in re.finditer(r"!\[([^\]]*)\]", body):
        line = fm_lines + body[: m.start()].count("\n") + 1
        if not m.group(1).strip():
            add("ERROR", line, "markdown image without alt text")
    for m in re.finditer(r'alt="([^"]*)"[\s\S]*?(?:<figcaption[^>]*>\s*([\s\S]*?)\s*</figcaption>|/>)', body):
        line = fm_lines + body[: m.start()].count("\n") + 1
        alt, caption = m.group(1).strip(), " ".join((m.group(2) or "").split())
        if not alt:
            add("ERROR", line, "Image without alt text")
        elif caption and alt.lower() == caption.lower():
            add("WARN", line, "alt text repeats the caption: describe what the image shows instead")
    for m in re.finditer(r"rounded-\w+|\bmx-auto\b|\btext-center\b|\btext-sans\b", body):
        line = fm_lines + body[: m.start()].count("\n") + 1
        add("WARN", line, f"class '{m.group(0)}' clashes with the square, flush-left design")

    # Code blocks
    fences = list(re.finditer(r"^```(\S*)", body, re.M))
    for m in fences[0::2]:
        if not m.group(1):
            line = fm_lines + body[: m.start()].count("\n") + 1
            add("WARN", line, "code block without a language (use 'text' for trees and output)")

    # Components
    if re.search(r"^\s*<[A-Z]\w+", re.sub(r"```[\s\S]*?```", "", body), re.M) and not is_mdx:
        add("ERROR", 1, "uses a component but the file is .md: rename it to .mdx")
    for m in re.finditer(r"<OldContent(?![^>]*publicationYear=)", body):
        add("ERROR", fm_lines + body[: m.start()].count("\n") + 1, "OldContent needs publicationYear={YYYY}")

    # Newsletter promise
    if re.search(r"early access|bonus content|exclusive (tips|content|resources)|special resources", body.lower()):
        add("ERROR", 1, "newsletter promise contradicts the site: 'One article at a time. No campaigns, no filler.'")

    # Pace
    prose_text = " ".join(
        strip_markup(l) for _, l in prose if l.strip() and not l.lstrip().startswith(("#", "|", "-", "*", ">"))
    )
    all_prose = "\n".join(strip_markup(l) for _, l in prose)
    total_words = len(words(all_prose))
    est = max(1, round(total_words / WORDS_PER_MINUTE))
    try:
        declared = int(fm.get("readingTime", "0"))
    except ValueError:
        declared = 0
    if declared and abs(declared - est) >= 2:
        add("WARN", 1, f"readingTime is {declared} min but the prose reads in about {est} min ({total_words} words)")

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", re.sub(r"```[\s\S]*?```", "", body)) if p.strip()]
    paragraphs = [p for p in paragraphs if not p.startswith(("#", "import", "<", "|", "-", "*", "1.", "![", ">")) and not re.match(r"^https?://", p)]
    long_paras = [p for p in paragraphs if len(words(strip_markup(p))) > 120]
    for p in long_paras:
        idx = body.find(p[:40])
        line = fm_lines + body[:idx].count("\n") + 1 if idx >= 0 else 1
        add("WARN", line, f"long paragraph ({len(words(strip_markup(p)))} words): consider splitting")

    first_heading = re.search(r"^##", nocode, re.M)
    intro = nocode[: first_heading.start()] if first_heading else nocode
    intro_words = len(words(strip_markup("\n".join(l for l in intro.split("\n") if not l.startswith(("import", "<", "  "))))))
    if intro_words > 120:
        add("WARN", fm_lines + 1, f"intro is {intro_words} words before the first heading (aim for under 120)")

    sents = sentences(prose_text)
    lengths = [len(words(s)) for s in sents] or [0]
    avg = sum(lengths) / len(lengths)
    sections = len(re.findall(r"^##", nocode, re.M)) or 1
    if total_words > 2500:
        add("WARN", 1, f"{total_words} words: past about 2,500 articles start repeating themselves")
    if total_words / sections > 600:
        add("WARN", 1, f"about {round(total_words / sections)} words per section: add headings or cut")

    weak = sum(len(re.findall(rf"\b{w}\b", all_prose.lower())) for w in WEAK_WORDS)
    pace = {
        "words": total_words,
        "reading time (est.)": f"{est} min",
        "sections (h2)": sections,
        "words per section": round(total_words / sections),
        "paragraphs": len(paragraphs),
        "avg sentence": f"{avg:.1f} words",
        "sentences > 35 words": sum(1 for n in lengths if n > 35),
        "intro before first heading": f"{intro_words} words",
        "weak words per 1,000": round(weak * 1000 / max(total_words, 1), 1),
    }
    return findings, pace


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(2)
    if args == ["--all"]:
        root = find_root(os.getcwd()) or find_root(os.path.dirname(__file__))
        if not root:
            sys.exit("Run from inside the blog repository.")
        d = os.path.join(root, "src", "articles")
        args = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith((".md", ".mdx")))

    exit_code = 0
    for path in args:
        findings, pace = check(path)
        errors = sum(1 for f in findings if f[0] == "ERROR")
        warns = sum(1 for f in findings if f[0] == "WARN")
        print(f"\n=== {os.path.basename(path)}: {errors} errors, {warns} warnings")
        for level, line, msg in sorted(findings, key=lambda f: (f[0] != "ERROR", f[1])):
            print(f"  {level:5} L{line:<4} {msg}")
        print("  INFO  pace: " + " | ".join(f"{k}: {v}" for k, v in pace.items()))
        if errors:
            exit_code = 1
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
