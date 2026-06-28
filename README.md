# Right vs Left

See how the same news story is being covered across the political spectrum. Search a topic and Right vs Left pulls one article each from your chosen right-leaning, left-leaning, and (optionally) neutral sources, then summarizes each and scores its tone.

## Features

- **Side-by-side coverage** — one article from a right-leaning, left-leaning, and neutral source for the same search topic.
- **Automated summaries** — each article is condensed with extractive summarization ([newspaper3k](https://github.com/codelucas/newspaper)) rather than just truncating the text.
- **Tone scoring** — a [TextBlob](https://textblob.readthedocs.io/) sentiment score (-1 to 1) on each summary, bucketed into Positive / Neutral / Negative.
- **Article images** — pulled from the source article when one is available.
- **Customizable sources** — pick which outlets count as right, left, and neutral, or add your own domains, from the Settings page. Preferences are stored per-session.

## Tech stack

- Flask
- [ddgs](https://pypi.org/project/ddgs/) for DuckDuckGo-based article search, scoped per domain via `site:`
- newspaper3k + lxml for article download/parsing/summarization
- TextBlob (NLTK-backed) for sentiment analysis

## Setup

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

NLTK needs its `punkt` tokenizer data the first time you run sentiment analysis:

```bash
python -m textblob.download_corpora
```

Optionally set a `SECRET_KEY` for session signing (used to store source preferences):

```bash
echo "SECRET_KEY=change-me" > .env
```

## Running

```bash
python app.py
```

Then open `http://127.0.0.1:5000`.

## How it works

1. You enter a topic on the home page.
2. For each bias category (right/left/neutral), the app searches your selected domains via DuckDuckGo (`website/search_service.py`), preferring URLs that look like actual articles over category/tag/listing pages.
3. It tries each candidate URL in turn (`website/article_service.py`) until one downloads and parses successfully, then summarizes it and scores the summary's sentiment.
4. The three results are rendered side-by-side, each with its title, image (if found), summary, tone badge, author, and publish date.

## Project layout

```
app.py                          entry point
website/
  __init__.py                   Flask app factory
  views.py                      routes: home, search, settings
  search_service.py             topic -> candidate article URLs
  article_service.py            download/parse/summarize/score a single article
  sources.py                    default right/left/neutral source lists
  prefs.py                      per-session source preference storage
  templates/                    Jinja templates (home, search, settings)
  static/                       CSS
```

## Disclaimer

Source-lean categorization is adapted from the [AllSides Media Bias Chart](https://www.allsides.com/media-bias/media-bias-chart). Tone is an automated sentiment estimate of the article summary, not a measure of factual accuracy.
