#!/usr/bin/env python3
"""Check the links in one or more articles.

Usage:
    python3 check-links.py path/to/article.mdx [more files...]

Prints each external link that fails or redirects to another domain, and each
internal /articles/ link that points to a missing article. A 403 from a site
behind Cloudflare is usually a bot check that real visitors pass: it's
reported as "check manually", not as broken. Standard library only.
"""

import os
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"
LINK = re.compile(r"\]\(<?(https?://[^)\s>]+|/[^)\s>]*)>?(?:\s+\"[^\"]*\")?\)")


def links_in(path):
    body = re.sub(r"```[\s\S]*?```", "", open(path, encoding="utf-8").read())
    found = LINK.findall(body)
    found += re.findall(r"^(https?://\S+)$", body, re.M)
    return sorted(set(found))


def fetch(url):
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status, r.geturl()
        except urllib.error.HTTPError as e:
            if method == "GET" or e.code not in (403, 405, 404, 429):
                return e.code, url
        except Exception as e:  # network errors, timeouts
            if method == "GET":
                return f"error: {type(e).__name__}", url
    return "error", url


def main():
    files = sys.argv[1:]
    if not files:
        print(__doc__)
        sys.exit(2)
    articles_dir = os.path.dirname(os.path.abspath(files[0]))
    slugs = {f.rsplit(".", 1)[0] for f in os.listdir(articles_dir)}

    problems = 0
    for path in files:
        links = links_in(path)
        internal = [l for l in links if l.startswith("/")]
        external = [l for l in links if l.startswith("http")]
        print(f"\n=== {os.path.basename(path)}: {len(external)} external, {len(internal)} internal links")

        for link in internal:
            if link.startswith("/articles/"):
                slug = link.rstrip("/").split("/")[-1].split("#")[0]
                if slug not in slugs:
                    problems += 1
                    print(f"  BROKEN    {link} (no article with this slug)")

        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(fetch, external))
        for url, (status, final) in zip(external, results):
            host = lambda u: urlparse(u).hostname.replace("www.", "") if urlparse(u).hostname else ""
            if status == 403:
                print(f"  CHECK     {url} (403: often a bot check, open it in a browser)")
            elif not isinstance(status, int) or status >= 400:
                problems += 1
                print(f"  BROKEN    {url} ({status})")
            elif host(final) != host(url):
                print(f"  MOVED     {url}\n            -> {final}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
