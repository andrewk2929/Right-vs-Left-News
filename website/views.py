from flask import Blueprint, flash, redirect, render_template, request, url_for

from .article_service import get_article_for_topic
from .prefs import (
    clean_domain,
    get_all_selected,
    get_selected_domains,
    reset_to_defaults,
    save_selection,
)
from .search_service import find_candidate_urls
from .sources import ALL_SOURCES, domain_set

views = Blueprint("views", __name__)


@views.route("/")
def home():
    return render_template("home.html", selected=get_all_selected())


@views.route("/search", methods=["POST"])
def search():
    topic = (request.form.get("topic") or "").strip()

    if not topic:
        flash("Please enter a topic to search for.", category="error")
        return redirect(url_for("views.home"))

    results = {}
    for bias in ("right", "left", "neutral"):
        domains = get_selected_domains(bias)
        if not domains:
            # Only neutral can land here (right/left always fall back to
            # defaults) - leave it out of results entirely so the neutral
            # card doesn't render at all.
            continue

        candidates = find_candidate_urls(topic, domains)
        results[bias] = get_article_for_topic(candidates)

    if not any(results.values()):
        flash(f'No articles found for "{topic}". Try a different topic.', category="error")
        return redirect(url_for("views.home"))

    return render_template("search.html", topic=topic, results=results)


@views.route("/settings", methods=["GET", "POST"])
def settings():
    if request.method == "POST":
        selections = {}
        for bias in ("right", "left", "neutral"):
            picked = request.form.getlist(f"{bias}_domain")
            custom_raw = request.form.get(f"{bias}_custom", "")
            for entry in custom_raw.split(","):
                domain = clean_domain(entry)
                if domain:
                    picked.append(domain)
            selections[bias] = picked

        save_selection(selections["right"], selections["left"], selections["neutral"])
        flash("Your source preferences have been saved.", category="success")
        return redirect(url_for("views.settings"))

    selected = get_all_selected()
    custom_extra = {
        bias: ", ".join(d for d in selected[bias] if d not in domain_set(ALL_SOURCES[bias]))
        for bias in ALL_SOURCES
    }

    return render_template(
        "settings.html",
        all_sources=ALL_SOURCES,
        selected=selected,
        custom_extra=custom_extra,
    )


@views.route("/settings/reset", methods=["POST"])
def reset_settings():
    reset_to_defaults()
    flash("Source preferences reset to defaults.", category="success")
    return redirect(url_for("views.settings"))
