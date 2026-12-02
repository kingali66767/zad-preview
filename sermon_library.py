"""Read and render the Friday sermons in Zad's library."""

import json
import re
from html import escape

TOPICS = ("faith", "worship", "ethics", "community", "life")
VERSE_REFERENCE = re.compile(r"[1-9][0-9]{0,2}:[1-9][0-9]{0,2}")
HADITH_REFERENCE = re.compile(r"[1-9][0-9]{0,3}[a-z]?")
COLLECTIONS = {"bukhari", "muslim"}
FIRST_OPENING_AFTER_PRAISE = (
    "نَحْمَدُهُ وَنَسْتَعِينُهُ وَنَسْتَغْفِرُهُ، وَنَعُوذُ بِاللَّهِ مِنْ شُرُورِ أَنْفُسِنَا وَمِنْ سَيِّئَاتِ أَعْمَالِنَا. "
    "مَنْ يَهْدِهِ اللَّهُ فَلَا مُضِلَّ لَهُ، وَمَنْ يُضْلِلْ فَلَا هَادِيَ لَهُ. وَأَشْهَدُ أَنْ لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، "
    "وَأَشْهَدُ أَنَّ مُحَمَّدًا عَبْدُهُ وَرَسُولُهُ. "
    "اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَى نَبِيِّنَا مُحَمَّدٍ وَعَلَى آلِهِ وَصَحْبِهِ أَجْمَعِينَ. "
    "أَمَّا بَعْدُ، فَأُوصِيكُمْ وَنَفْسِي بِتَقْوَى اللَّهِ، فَاتَّقُوا اللَّهَ وَأَطِيعُوهُ."
)
FIRST_CLOSING = (
    "أَقُولُ قَوْلِي هَذَا، وَأَسْتَغْفِرُ اللَّهَ لِي وَلَكُمْ وَلِسَائِرِ الْمُسْلِمِينَ مِنْ كُلِّ ذَنْبٍ، "
    "فَاسْتَغْفِرُوهُ، إِنَّهُ هُوَ الْغَفُورُ الرَّحِيمُ."
)
SECOND_OPENING = (
    "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ، نَحْمَدُهُ عَلَى نِعَمِهِ، وَنَسْأَلُهُ الْهُدَى وَالسَّدَادَ. "
    "وَأَشْهَدُ أَنْ لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، "
    "وَأَشْهَدُ أَنَّ مُحَمَّدًا عَبْدُهُ وَرَسُولُهُ. اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَى نَبِيِّنَا مُحَمَّدٍ "
    "وَعَلَى آلِهِ وَصَحْبِهِ أَجْمَعِينَ. أَمَّا بَعْدُ، فَاتَّقُوا اللَّهَ يَا عِبَادَ اللَّهِ، وَالْزَمُوا طَاعَتَهُ."
)
SECOND_DUA = (
    "اللَّهُمَّ اغْفِرْ لِلْمُؤْمِنِينَ وَالْمُؤْمِنَاتِ، وَالْمُسْلِمِينَ وَالْمُسْلِمَاتِ، "
    "الْأَحْيَاءِ مِنْهُمْ وَالْأَمْوَاتِ. اللَّهُمَّ أَصْلِحْ قُلُوبَنَا وَأَعْمَالَنَا، وَتَقَبَّلْ مِنَّا صَالِحَ الْأَعْمَالِ. "
    "اللَّهُمَّ اشْفِ مَرْضَانَا، وَارْحَمْ مَوْتَانَا، وَفَرِّجْ هُمُومَ الْمَكْرُوبِينَ."
)
RULER_DUA = (
    "اللَّهُمَّ وَفِّقْ وَلِيَّ أَمْرِنَا لِمَا تُحِبُّ وَتَرْضَى، وَأَعِنْهُ عَلَى إِقَامَةِ الْعَدْلِ وَرِعَايَةِ مَصَالِحِ الْعِبَادِ، "
    "وَارْزُقْهُ الْبِطَانَةَ الصَّالِحَةَ النَّاصِحَةَ. اللَّهُمَّ احْفَظْ بِلَادَنَا وَبِلَادَ الْمُسْلِمِينَ، "
    "وَأَدِمْ عَلَيْنَا نِعْمَةَ الْأَمْنِ، وَأَصْلِحْ أَحْوَالَ الْمُسْلِمِينَ."
)
SECOND_CLOSING = (
    "وَالْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ، وَصَلَّى اللَّهُ وَسَلَّمَ عَلَى نَبِيِّنَا مُحَمَّدٍ، "
    "وَعَلَى آلِهِ وَصَحْبِهِ أَجْمَعِينَ."
)
FRIDAY_SOURCES = (
    ("https://binbaz.org.sa/fatwas/20822/وجوب-الثناء-على-الله-تعالى%C2%A0والصلاة-على-رسوله-في-خطبتي-الجمعة", "khutbahs_ibnbaz"),
    ("https://sunnah.com/bukhari:928", "khutbahs_sitting_source"),
    ("https://binbaz.org.sa/fatwas/13981/حكم-الدعاء-في-خطبة-الجمعة", "khutbahs_dua_source"),
)
ORATORY_SOURCES = (
    ("https://www.alukah.net/triqi/1134/109785/أجزاء-خطبة-الجمعة/", "khutbahs_alukah_structure"),
    ("https://www.alukah.net/eleid/1/8008/مقدمة-الخطبة-وخاتمتها/", "khutbahs_alukah_opening"),
)


def read_sermon_library(directory):
    verses = json.loads((directory / "quran-verses.json").read_text(encoding="utf-8"))
    groups = {}
    ids = set()
    for topic in TOPICS:
        items = json.loads((directory / f"{topic}.json").read_text(encoding="utf-8"))
        if not isinstance(items, list) or not items:
            raise ValueError(f"Missing sermons for {topic}")
        for item in items:
            slug = item["slug"]
            if not re.fullmatch(r"[a-z]+(?:-[a-z0-9]+)+", slug) or slug in ids:
                raise ValueError(f"Invalid or duplicate sermon slug: {slug}")
            ids.add(slug)
            for field in ("verse", "second_verse"):
                reference = item[field]
                if not VERSE_REFERENCE.fullmatch(reference) or not verses.get(reference):
                    raise ValueError(f"{slug}: {field} {reference} is missing or invalid")
            if item["verse"] == item["second_verse"]:
                raise ValueError(f"{slug}: the two parts need different verse references")
            for field in ("title", "praise", "dua"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    raise ValueError(f"{slug}: expected nonempty {field} text")
            for field, minimum_paragraphs in (("first", 3), ("second", 2)):
                paragraphs = item[field]
                if (not isinstance(paragraphs, list) or len(paragraphs) < minimum_paragraphs
                        or not all(isinstance(p, str) and p.strip() for p in paragraphs)):
                    raise ValueError(f"{slug}: expected {minimum_paragraphs} or more paragraphs in {field}")
            hadith = item.get("hadith")
            if hadith and (hadith["collection"] not in COLLECTIONS or not HADITH_REFERENCE.fullmatch(hadith["number"])
                           or not hadith["quote"].strip()):
                raise ValueError(f"{slug}: invalid hadith citation")
        groups[topic] = items
    return groups, verses


def reference_link(address, caption):
    return f'<a href="{escape(address)}">{escape(caption)}</a>'


def render_sermon_index(groups, locale, labels, icon):
    total = str(sum(len(items) for items in groups.values()))
    if locale == "ar":
        total = total.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
    intro = escape(labels["khutbahs_intro"].format(count=total))
    topics = "".join(f'<a href="#sermons-{topic}">{escape(labels[f"khutbahs_{topic}"])}</a>' for topic in groups)
    sources = " ".join(reference_link(href, labels[key]) for href, key in (*ORATORY_SOURCES, *FRIDAY_SOURCES))
    groups_markup = []
    for topic, items in groups.items():
        entries = "\n".join(
            f'<li><a class="card sermon-link" href="{item["slug"]}/"><span class="section-icon">{icon("lessons")}</span>'
            f'<span lang="ar" dir="rtl">{escape(item["title"])}</span></a></li>'
            for item in items
        )
        groups_markup.append(f'''<section class="sermon-group" id="sermons-{topic}" aria-labelledby="sermons-{topic}-heading">
<h2 id="sermons-{topic}-heading">{escape(labels[f"khutbahs_{topic}"])}</h2>
<ul class="sermon-list">{entries}</ul>
</section>''')
    original_language = (f'<p class="sermon-note">{escape(labels["khutbahs_arabic"])}</p>' if locale != "ar" else "")
    return f'''<section class="wrap sermons" id="khutbahs" aria-labelledby="khutbahs-heading">
<h1 id="khutbahs-heading" class="section-heading"><span class="section-icon">{icon("lessons")}</span>{escape(labels["khutbahs"])}</h1>
<p class="section-intro">{intro}</p>
{original_language}
<details class="prayer-note sermon-guide">
<summary>{escape(labels["khutbahs_method"])}</summary>
<p>{escape(labels["khutbahs_oratory"])}</p>
<p>{escape(labels["khutbahs_method_intro"])}</p>
<div class="references">{sources}</div>
</details>
<nav class="sermon-topics" aria-label="{escape(labels["topic"])}">{topics}</nav>
{"".join(groups_markup)}
</section>'''


def render_sermon_detail(topic, item, verses, locale, labels):
    def verse_markup(reference):
        verse = escape(verses[reference])
        source = reference_link("https://quran.com/" + reference.replace(":", "/"), labels["quran"] + " " + reference)
        return f'''<figure class="sermon-evidence">
<p>قالَ اللهُ تَعَالَى</p>
<blockquote class="quote">﴿{verse}﴾</blockquote>
<figcaption><span lang="{locale}" dir="auto">{source}</span></figcaption>
</figure>'''

    def hadith_markup():
        hadith = item.get("hadith")
        if not hadith:
            return ""
        collection, number = hadith["collection"], hadith["number"]
        source = reference_link(f"https://sunnah.com/{collection}:{number}", labels[f"hadith_{collection}"] + " " + number)
        explanation = f'<p>{escape(hadith["explanation"])}</p>' if hadith.get("explanation") else ""
        return f'''<figure class="sermon-evidence">
<p>وممّا قاله رسولُ اللهِ ﷺ</p>
<blockquote class="quote">«{escape(hadith["quote"])}»</blockquote>
<figcaption><span lang="{locale}" dir="auto">{source}</span></figcaption>
</figure>{explanation}'''

    first_lead, first_context, *first_body = item["first"]
    second_lead, *second_body = item["second"]
    first_paragraphs = "\n".join(f"<p>{escape(p)}</p>" for p in first_body)
    second_paragraphs = "\n".join(f"<p>{escape(p)}</p>" for p in second_body)
    original_language = (f'<p class="sermon-note">{escape(labels["khutbahs_arabic"])}</p>' if locale != "ar" else "")
    print_label = escape(labels["print_item"].format(name=item["title"]))
    return f'''<section class="wrap sermon-detail" id="material-sermon-{escape(item["slug"])}" aria-labelledby="sermon-heading" data-share-title="{escape(item["title"])}" data-print-section>
<div class="sermon-actions" data-share-controls>
<a class="sermon-back" href="../#sermons-{topic}">{escape(labels["khutbahs_back"])}</a>
<button class="print-action" type="button" data-print hidden aria-label="{print_label}">{escape(labels["print_material"])}</button>
</div>
<p class="sermon-topic">{escape(labels[f"khutbahs_{topic}"])}</p>
<h1 id="sermon-heading" lang="ar" dir="rtl">{escape(item["title"])}</h1>
{original_language}
<article class="card sermon-segment" lang="ar" dir="rtl" aria-labelledby="sermon-first">
<h2 id="sermon-first">الخطبة الأولى</h2>
<p class="sermon-opening"><span class="sermon-praise">{escape(item["praise"])}</span> {FIRST_OPENING_AFTER_PRAISE}</p>
<p>{escape(first_lead)}</p>
{verse_markup(item["verse"])}
<p>{escape(first_context)}</p>
{hadith_markup()}
{first_paragraphs}
<p class="sermon-closing">{FIRST_CLOSING}</p>
</article>
<p class="sermon-pause" lang="ar" dir="rtl" role="note">يجلسُ الخطيبُ جلسةً خفيفةً بينَ الخطبتين.</p>
<article class="card sermon-segment" lang="ar" dir="rtl" aria-labelledby="sermon-second">
<h2 id="sermon-second">الخطبة الثانية</h2>
<p class="sermon-opening">{SECOND_OPENING}</p>
<p>{escape(second_lead)}</p>
{verse_markup(item["second_verse"])}
{second_paragraphs}
<div class="sermon-dua">
<p>{escape(item["dua"])}</p>
<p>{SECOND_DUA}</p>
<p class="sermon-ruler-dua">{RULER_DUA}</p>
</div>
<p class="sermon-closing">{SECOND_CLOSING}</p>
</article>
<a class="sermon-back" href="../#sermons-{topic}">{escape(labels["khutbahs_back"])}</a>
</section>'''
