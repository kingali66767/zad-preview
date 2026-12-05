"""Read and render Zad's sourced guide to dreams."""

import json
import re
from html import escape
from urllib.parse import urlencode, urlsplit


GROUPS = ("sirin", "guide", "examples", "faq")
ENTRY_ID = re.compile(r"[a-z]+(?:-[a-z]+)+")
SIRIN_KINDS = {"sirin", "transmission", "book"}
EXAMPLE_QUERIES = {"daytime": "sirin", "book": "sirin", "milk": "all", "disturbing": "all"}
DREAM_SEARCH_ORIGIN = "https://app.turath.io"
DREAM_SEARCH_URL = f"{DREAM_SEARCH_ORIGIN}/search"
DREAM_BOOK_FILES_ORIGIN = "https://files.turath.io"
DREAM_BOOK_ID = "21615"
DREAM_BOOK_URL = f"https://turath.io/book/{DREAM_BOOK_ID}"
DREAM_BOOK_SOURCE = f"{DREAM_BOOK_FILES_ORIGIN}/books-v3/{DREAM_BOOK_ID}.json"
DREAM_BOOK_QUERIES = (
    ("الحيات", "الثعبان (الحيات)"),
    ("سقوط الأسنان", "سقوط الأسنان"),
    ("الطيران", "الطيران"),
)


def load_dreams(directory, locales):
    original = json.loads((directory / "ar.json").read_text(encoding="utf-8"))
    answer_cues = json.loads((directory / "answer-cues.json").read_text(encoding="utf-8"))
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
        cues = answer_cues[locale]
        if not cues.keys() <= ids:
            raise ValueError(f"{locale}: a dreams answer points to a missing entry")
        translations = ({item["id"]: item for item in original} if locale == "ar"
                        else json.loads((directory / f"{locale}.json").read_text(encoding="utf-8")))
        if translations.keys() != ids:
            raise ValueError(f"{locale}: translate every dreams guide entry")
        localized = []
        for item in original:
            ident = item["id"]
            translated = translations[ident]
            title, body, keywords = (translated[key] for key in ("title", "body", "keywords"))
            phrases = cues.get(ident, [])
            if not isinstance(phrases, list) or not all(isinstance(phrase, str) and phrase.strip() for phrase in phrases):
                raise ValueError(f"{locale}: invalid answer phrases for {ident}")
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
                "answer_cues": phrases,
            })
        result[locale] = localized
    return result


def render_dream_card(item, labels):
    title = escape(item["title"])
    keywords = escape(" ".join(item["keywords"]))
    paragraphs = "\n".join(f"<p>{escape(text)}</p>" for text in item["body"])
    sources = " ".join(f'<a href="{escape(href)}">{escape(label)}</a>' for label, href in item["links"])
    kind = item["kind"]
    cues = escape(json.dumps(item["answer_cues"], ensure_ascii=False, separators=(",", ":")))
    return f'''<article class="card dreams-card" id="material-dream-{item['id']}" data-share-title="{title}" data-keywords="{keywords}" data-answer-cues="{cues}">
<p class="dreams-provenance" data-source-kind="{kind}">{labels[f'dreams_provenance_{kind}']}</p>
<h3>{title}</h3>
{paragraphs}
<div class="references dreams-sources">{sources}</div>
</article>'''


def render_book_search(labels):
    example_links = []
    for query, title in DREAM_BOOK_QUERIES:
        href = f"{DREAM_SEARCH_URL}?{urlencode({'q': query, 'book': DREAM_BOOK_ID})}"
        example_links.append(f'<a href="{escape(href)}" data-book-query="{escape(query)}" lang="ar" dir="rtl">{escape(title)}</a>')
    return f'''<section id="dreams-book-search" class="dreams-book-search" aria-labelledby="dreams-book-heading"
 data-book-source="{DREAM_BOOK_SOURCE}" data-book-page="{DREAM_BOOK_URL}"
 data-book-loading="{labels['dreams_book_loading']}" data-book-no-results="{labels['dreams_book_no_results']}"
 data-book-error="{labels['dreams_book_error']}" data-book-found="{labels['dreams_book_found']}"
 data-book-partial="{labels['dreams_book_partial']}" data-book-page-label="{labels['dreams_book_page_label']}"
 data-book-text-only="{labels['dreams_book_text_only']}">
<h2 id="dreams-book-heading">{labels['dreams_book_heading']}</h2>
<p class="dreams-book-intro">{labels['dreams_book_intro']}</p>
<form action="{DREAM_SEARCH_URL}" method="get" role="search" aria-labelledby="dreams-book-heading">
<label for="dreams-book-query">{labels['dreams_book_keywords']}</label>
<div class="dreams-search-controls">
<input type="search" name="q" id="dreams-book-query" required pattern=".*\\S.*" maxlength="240" autocomplete="off" dir="auto" placeholder="{labels['dreams_book_placeholder']}" aria-describedby="dreams-book-help">
<input type="hidden" name="book" value="{DREAM_BOOK_ID}">
<button class="button green" type="submit">{labels['dreams_book_submit']}</button>
</div>
<p class="dreams-search-help" id="dreams-book-help">{labels['dreams_book_help']}</p>
</form>
<div class="dreams-book-examples"><span>{labels['dreams_suggestions']}</span> {''.join(example_links)}</div>
<p id="dreams-book-status" role="status" hidden></p>
<div id="dreams-book-results" hidden></div>
<p class="dreams-book-external"><a href="{DREAM_SEARCH_URL}?book={DREAM_BOOK_ID}" data-book-external>{labels['dreams_book_external']}</a></p>
<p class="dreams-book-attribution">{labels['dreams_book_attribution']} <a href="{DREAM_BOOK_URL}">{labels['dreams_book_read']}</a></p>
</section>'''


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
    safe_links = {item["id"]: item["title"] for item in items}
    next_steps = " ".join(
        f'<a href="#material-dream-{ident}">{escape(safe_links[ident])}</a>'
        for ident in ("pleasant-dream", "disturbing-dream", "who-to-tell")
    )
    return f'''<section class="wrap dreams" id="dreams" aria-labelledby="dreams-heading">
<header class="dreams-hero">
<div><h1 id="dreams-heading">{t['dreams']}</h1><p>{t['dreams_intro']}</p></div>
<span class="section-icon dreams-hero-icon" aria-hidden="true">{icon}</span>
</header>
{render_book_search(t)}
<details class="dreams-guide-search">
<summary>{t['dreams_zad_heading']}</summary>
<form class="dreams-search" role="search" aria-label="{t['dreams_search']}" hidden>
<label for="dreams-query">{t['dreams_response_input']}</label>
<div class="dreams-search-controls">
<textarea id="dreams-query" rows="3" maxlength="600" autocomplete="off" dir="auto" placeholder="{t['dreams_response_placeholder']}" aria-describedby="dreams-search-help"></textarea>
<button class="button green" type="submit">{t['dreams_response_submit']}</button>
<button class="button outline" type="reset" hidden>{t['dreams_clear']}</button>
</div>
<section class="dreams-answer" aria-labelledby="dreams-answer-title" hidden
 data-prompt-title="{t['dreams_response_prompt_title']}" data-prompt-body="{t['dreams_response_prompt_body']}"
 data-example="{t['dreams_response_example']}" data-report="{t['dreams_response_report']}" data-guidance="{t['dreams_response_guidance']}"
 data-missing-title="{t['dreams_response_missing_title']}" data-missing-body="{t['dreams_response_missing_body']}">
<h2 id="dreams-answer-title" tabindex="-1"></h2>
<p class="dreams-provenance" data-answer-provenance hidden></p>
<h3 data-answer-subject hidden></h3>
<div data-answer-body></div>
<p class="dreams-answer-note" data-answer-context hidden>{t['dreams_response_context']}</p>
<p class="dreams-answer-note" data-answer-other-source hidden>{t['dreams_response_other_source']}</p>
<div class="references dreams-answer-sources" data-answer-references hidden></div>
<a class="button outline" data-answer-read hidden>{t['dreams_response_read']}</a>
<div class="references dreams-answer-sources" data-answer-next hidden>{next_steps}</div>
</section>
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
</details>
<nav class="dreams-jump" aria-label="{t['dreams_nav']}">{"".join(jumps)}</nav>
{"".join(sections)}
</section>'''
