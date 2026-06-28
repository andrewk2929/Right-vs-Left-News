"""Per-session storage of the user's chosen right/left/neutral domains."""

import re

from flask import session

from .sources import ALL_SOURCES, domain_set

SESSION_KEY = "source_prefs"
DOMAIN_RE = re.compile(r"^[a-z0-9.-]+\.[a-z]{2,}$")


def get_selected_domains(bias):
    """Domains the user picked for `bias` ('right'/'left'/'neutral').

    Before the user has ever saved preferences, every category uses the
    built-in default list. Once they've saved preferences, an empty
    right/left selection still falls back to the defaults (a search needs
    something to search), but an empty neutral selection is left empty,
    since leaving neutral blank is an intentional, supported choice.
    """
    prefs = session.get(SESSION_KEY)
    if prefs is None:
        return domain_set(ALL_SOURCES[bias])

    stored = prefs.get(bias, [])
    if bias == "neutral":
        return stored
    return stored or domain_set(ALL_SOURCES[bias])


def get_all_selected():
    return {bias: get_selected_domains(bias) for bias in ALL_SOURCES}


def save_selection(right, left, neutral):
    session[SESSION_KEY] = {
        "right": right,
        "left": left,
        "neutral": neutral,
    }
    session.modified = True


def reset_to_defaults():
    session.pop(SESSION_KEY, None)


def clean_domain(raw):
    """Normalize a user-entered domain, e.g. 'https://www.Fox.com/news' -> 'fox.com'."""
    domain = raw.strip().lower()
    domain = re.sub(r"^https?://", "", domain)
    domain = re.sub(r"^www\.", "", domain)
    domain = domain.split("/")[0]
    return domain if DOMAIN_RE.match(domain) else None
