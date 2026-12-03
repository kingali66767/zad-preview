"""Read and render Zad's sourced guide to dreams."""

import json
import re
from html import escape
from urllib.parse import urlsplit


GROUPS = ("guide", "examples", "faq")
ENTRY_ID = re.compile(r"[a-z]+(?:-[a-z]+)+")


def load_dreams(directory, locales):
    original = json.loads((directory / "ar.json").read_text(encoding="utf-8"))
    ids = set()
    groups = set()
    for item in original:
        ident = item["id"]
        if not ENTRY_ID.fullmatch(ident) or ident in ids or item["group"] not in GROUPS:
            raise ValueError(f"Invalid or duplicate dreams entry {ident}")
        ids.add(ident)
        groups.add(item["group"])
        if not item["links"]:
            raise ValueError(f"Dreams entry {ident} needs a direct source")
        for _, href in item["links"]:
            parsed = urlsplit(href)
            if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
                raise ValueError(f"Invalid source link for dreams entry {ident}")
    if groups != set(GROUPS):
        raise ValueError("Every group of the dreams guide needs an entry")

    result = {}
    for locale in locales:
        translations = ({item["id"]: item for item in original} if locale == "ar"
                        else json.loads((directory / f"{locale}.json").read_text(encoding="utf-8")))
        if translations.keys() != ids:
            raise ValueError(f"{locale}: translate every dreams guide entry")
        localized = []
        for item in original:
            ident = item["id"]
            translated = translations[ident]
            title, body, keywords = (translated[key] for key in ("title", "body", "keywords"))
            labels = [name for name, _ in item["links"]] if locale == "ar" else translated["labels"]
            for parts in (body, keywords, labels):
                if (not isinstance(parts, list) or not parts
                        or not all(isinstance(text, str) and text.strip() for text in parts)):
                    raise ValueError(f"{locale}: invalid dreams guide entry {ident}")
            if not isinstance(title, str) or not title.strip() or len(labels) != len(item["links"]):
                raise ValueError(f"{locale}: missing title or citation labels for {ident}")
            localized.append({
                "id": ident, "group": item["group"], "title": title, "body": body, "keywords": keywords,
                "links": [(label, source[1]) for label, source in zip(labels, item["links"], strict=True)],
            })
        result[locale] = localized
    return result


def render_dream_card(item):
    title = escape(item["title"])
    keywords = escape(" ".join(item["keywords"]))
    paragraphs = "\n".join(f"<p>{escape(text)}</p>" for text in item["body"])
    sources = " ".join(f'<a href="{escape(href)}">{escape(label)}</a>' for label, href in item["links"])
    return f'''<article class="card dreams-card" id="material-dream-{item['id']}" data-share-title="{title}" data-keywords="{keywords}">
<h3>{title}</h3>
{paragraphs}
<div class="references dreams-sources">{sources}</div>
</article>'''


def render_dreams(items, labels, icon):
    t = {key: escape(value) for key, value in labels.items() if key.startswith("dreams")}
    sections = []
    jumps = []
    for group in GROUPS:
        label = t[f"dreams_{group}"]
        target = f"dreams-{group}"
        jumps.append(f'<a href="#{target}">{label}</a>')
        cards = "\n".join(render_dream_card(item) for item in items if item["group"] == group)
        sections.append(f'''<section class="dreams-group" id="{target}" aria-labelledby="{target}-title">
<h2 id="{target}-title">{label}</h2>
<div class="dreams-grid">{cards}</div>
</section>''')
    return f'''<section class="wrap dreams" id="dreams" aria-labelledby="dreams-heading">
<header class="dreams-hero">
<div><h1 id="dreams-heading">{t['dreams']}</h1><p>{t['dreams_intro']}</p></div>
<span class="section-icon dreams-hero-icon" aria-hidden="true">{icon}</span>
</header>
<form class="dreams-search" role="search" aria-label="{t['dreams_search']}" hidden>
<label for="dreams-query">{t['dreams_search']}</label>
<div class="dreams-search-controls">
<input id="dreams-query" type="search" maxlength="120" autocomplete="off" placeholder="{t['dreams_placeholder']}">
<button class="button green" type="submit">{t['dreams_submit']}</button>
<button class="button outline" type="reset" hidden>{t['dreams_clear']}</button>
</div>
<p class="dreams-status" role="status" data-count="{t['dreams_result']}" data-empty="{t['dreams_empty']}" hidden></p>
</form>
<nav class="dreams-jump" aria-label="{t['dreams_nav']}">{"".join(jumps)}</nav>
{"".join(sections)}
</section>'''
