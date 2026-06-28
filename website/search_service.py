"""Topic search against a chosen set of news domains, via DuckDuckGo."""

import random
import re

from ddgs import DDGS
from ddgs.exceptions import DDGSException

NON_ARTICLE_SEGMENTS = {
    "category", "categories", "tag", "tags", "topic", "topics",
    "section", "sections", "video", "videos", "gallery", "photos",
    "live-news", "live", "search", "author", "authors",
}


def _looks_like_article(url):
    """Best-effort filter for search hits that are category/tag/listing
    pages rather than an actual article (those tend to summarize as
    site boilerplate instead of real content)."""
    path = re.sub(r"^https?://[^/]+", "", url).strip("/")
    segments = path.split("/")

    if any(segment.lower() in NON_ARTICLE_SEGMENTS for segment in segments):
        return False

    last_segment = segments[-1] if segments else ""
    has_dated_path = bool(re.search(r"/20\d{2}/", url))
    has_slug = last_segment.count("-") >= 2

    return has_dated_path or has_slug


def find_candidate_urls(topic, domains, results_per_domain=3):
    """Search `topic` restricted to each domain, returning a flat list of
    (url, domain) candidates to try, domain by domain in random order.

    If `domains` has a single entry, this is equivalent to "search the topic
    plus that one source." If it has several, domains are shuffled so a
    single dead/quiet source doesn't always get tried first.
    """
    domain_order = list(domains)
    random.shuffle(domain_order)

    candidates = []
    fallbacks = []
    for domain in domain_order:
        try:
            results = DDGS().text(
                f"{topic} site:{domain}", max_results=results_per_domain
            )
        except DDGSException:
            continue

        for result in results:
            url = result.get("href")
            if not url or domain not in url:
                continue
            (candidates if _looks_like_article(url) else fallbacks).append((url, domain))

    # Article-shaped URLs are tried first; category/tag/listing pages are
    # kept as a last resort rather than dropped, so a category-heavy domain
    # still returns something instead of nothing.
    return candidates + fallbacks
