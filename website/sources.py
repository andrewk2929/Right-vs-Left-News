"""Default news source lists, grouped by political lean.

Each entry is (domain, display name). Domains are matched against search
result URLs, and used directly in `site:` search queries.
"""

DEFAULT_RIGHT = [
    ("foxnews.com", "Fox News"),
    ("breitbart.com", "Breitbart"),
    ("theamericanconservative.com", "The American Conservative"),
    ("oann.com", "One America News"),
    ("newsmax.com", "Newsmax"),
    ("washingtontimes.com", "The Washington Times"),
    ("nypost.com", "New York Post"),
    ("wsj.com", "The Wall Street Journal"),
]

DEFAULT_LEFT = [
    ("cnn.com", "CNN"),
    ("msnbc.com", "MSNBC"),
    ("nytimes.com", "The New York Times"),
    ("huffpost.com", "HuffPost"),
    ("buzzfeednews.com", "BuzzFeed News"),
    ("democracynow.org", "Democracy Now"),
]

# Empty by default: neutral is opt-in, per the user's request.
DEFAULT_NEUTRAL = [
    ("apnews.com", "Associated Press"),
    ("reuters.com", "Reuters"),
    ("bbc.com", "BBC"),
    ("abcnews.go.com", "ABC News"),
]

ALL_SOURCES = {
    "right": DEFAULT_RIGHT,
    "left": DEFAULT_LEFT,
    "neutral": DEFAULT_NEUTRAL,
}


def domain_set(entries):
    return [domain for domain, _ in entries]
