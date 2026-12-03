"""Read and render Zad's sourced guide to dreams."""

import json
import re
from html import escape
from urllib.parse import urlsplit


GROUPS = ("sirin", "guide", "examples", "faq")
ENTRY_ID = re.compile(r"[a-z]+(?:-[a-z]+)+")
SIRIN_KINDS = {"sirin", "transmission", "book"}
EXAMPLE_QUERIES = {"daytime": "sirin", "book": "sirin", "milk": "all", "disturbing": "all"}


def load_dreams(directory, locales):
    original = json.loads((directory / "ar.json").read_text(encoding="utf-8"))
    ids = set()
    groups = set()
    kinds = {}
    for item in original:
        ident = item["id"]
        if not ENTRY_ID.fullmatch(ident) or ident in ids or item["group"] not in GROUPS:
            raise ValueError(f"Invalid or duplicate dreams entry {ident}")
        ids.add(ident)
        groups.add(item["group"])
        if item["group"] == "sirin" and item.get("kind") not in SIRIN_KINDS:
            raise ValueError(f"Dreams entry {ident} needs its attribution type")
        if not item["links"]:
            raise ValueError(f"Dreams entry {ident} needs a direct source")
        for _, href in item["links"]:
            parsed = urlsplit(href)
            if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
                raise ValueError(f"Invalid source link for dreams entry {ident}")
        hosts = {urlsplit(href).hostname for _, href in item["links"]}
        if item["group"] == "sirin":
            kinds[ident] = item["kind"]
        elif hosts == {"quran.com"}:
            kinds[ident] = "quran"
        elif hosts == {"sunnah.com"}:
            kinds[ident] = "hadith"
        else:
            kinds[ident] = "guidance"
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
                "kind": kinds[ident],
            })
        result[locale] = localized
    return result


def render_dream_card(item, labels):
    title = escape(item["title"])
    keywords = escape(" ".join(item["keywords"]))
    paragraphs = "\n".join(f"<p>{escape(text)}</p>" for text in item["body"])
    sources = " ".join(f'<a href="{escape(href)}">{escape(label)}</a>' for label, href in item["links"])
    kind = item["kind"]
    return f'''<article class="card dreams-card" id="material-dream-{item['id']}" data-share-title="{title}" data-keywords="{keywords}">
<p class="dreams-provenance" data-source-kind="{kind}">{labels[f'dreams_provenance_{kind}']}</p>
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
        cards = "\n".join(render_dream_card(item, t) for item in items if item["group"] == group)
        sections.append(f'''<section class="dreams-group" id="{target}" aria-labelledby="{target}-title">
<h2 id="{target}-title">{label}</h2>
<div class="dreams-grid">{cards}</div>
</section>''')
    suggestions = "\n".join(
        f'<button class="dreams-example-query" type="button" data-scope="{scope}">{t[f"dreams_try_{name}"]}</button>'
        for name, scope in EXAMPLE_QUERIES.items()
    )
    return f'''<section class="wrap dreams" id="dreams" aria-labelledby="dreams-heading">
<header class="dreams-hero">
<div><h1 id="dreams-heading">{t['dreams']}</h1><p>{t['dreams_intro']}</p></div>
<span class="section-icon dreams-hero-icon" aria-hidden="true">{icon}</span>
</header>
<form class="dreams-search" role="search" aria-label="{t['dreams_search']}" hidden>
<label for="dreams-query">{t['dreams_search']}</label>
<div class="dreams-search-controls">
<input id="dreams-query" type="search" maxlength="220" autocomplete="off" placeholder="{t['dreams_placeholder']}" aria-describedby="dreams-search-help">
<button class="button green" type="submit">{t['dreams_submit']}</button>
<button class="button outline" type="reset" hidden>{t['dreams_clear']}</button>
</div>
<p class="dreams-search-help" id="dreams-search-help">{t['dreams_search_help']}</p>
<fieldset class="dreams-scope">
<legend>{t['dreams_scope']}</legend>
<label><input type="radio" name="dreams-scope" value="all" checked> <span>{t['dreams_scope_all']}</span></label>
<label><input type="radio" name="dreams-scope" value="sirin"> <span>{t['dreams_scope_sirin']}</span></label>
</fieldset>
<div class="dreams-suggestions"><span>{t['dreams_suggestions']}</span><div>{suggestions}</div></div>
<p class="dreams-status" role="status" data-count="{t['dreams_result']}" data-empty="{t['dreams_empty']}" data-empty-sirin="{t['dreams_empty_sirin']}" data-related="{t['dreams_related']}" hidden></p>
<button class="button outline dreams-alternative" type="button" data-search-all hidden>{t['dreams_search_all']}</button>
</form>
<nav class="dreams-jump" aria-label="{t['dreams_nav']}">{"".join(jumps)}</nav>
{"".join(sections)}
</section>'''
