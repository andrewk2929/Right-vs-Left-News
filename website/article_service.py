"""Article download, parsing, and sentiment tone for a single URL."""

from newspaper import Article, Config
from textblob import TextBlob

# Many news sites block newspaper3k's default user agent / bot-like
# requests outright (e.g. Fox News returns a 403). A realistic browser
# user agent avoids that without doing anything deceptive beyond what any
# browser-based reader would send.
ARTICLE_CONFIG = Config()
ARTICLE_CONFIG.browser_user_agent = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
ARTICLE_CONFIG.request_timeout = 10

SENTIMENT_LABELS = (
    (-1.0, -0.3, "negative"),
    (-0.3, 0.15, "neutral"),
    (0.15, 1.01, "positive"),
)


def _sentiment_label(polarity):
    for low, high, label in SENTIMENT_LABELS:
        if low <= polarity < high:
            return label
    return "neutral"


def fetch_article(url, domain):
    """Download, parse, and summarize the article at `url`.

    Returns None if the article can't be downloaded or has no usable text
    (paywalled, blocked, removed, etc.) so the caller can fall back to the
    next candidate URL instead of crashing.
    """
    article = Article(url, config=ARTICLE_CONFIG)
    try:
        article.download()
        article.parse()
    except Exception:
        # newspaper3k/lxml can raise all sorts of things on real-world,
        # occasionally malformed HTML (not just ArticleException) - any
        # failure here just means "skip this URL, try the next candidate."
        return None

    if not article.text or len(article.text) < 200:
        return None

    try:
        article.nlp()
    except Exception:
        pass

    summary = article.summary or article.text[:500]
    polarity = TextBlob(summary).sentiment.polarity

    publish_date = article.publish_date.strftime("%B %d, %Y") if article.publish_date else None

    return {
        "url": url,
        "domain": domain,
        "title": article.title or domain,
        "summary": summary,
        "authors": article.authors,
        "publish_date": publish_date,
        "image": article.top_image or None,
        "sentiment": _sentiment_label(polarity),
        "sentiment_score": round(polarity, 2),
    }


def get_article_for_topic(candidates):
    """Try each (url, domain) candidate in order until one yields a usable
    article. Returns None if none of them work out."""
    for url, domain in candidates:
        article = fetch_article(url, domain)
        if article:
            return article
    return None
