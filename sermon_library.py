"""Read and render the short Friday sermons in Zad's library."""

import json
import re
from html import escape

TOPICS = ("faith", "worship", "ethics", "community", "life")
VERSE_REFERENCE = re.compile(r"[1-9][0-9]{0,2}:[1-9][0-9]{0,2}")
HADITH_REFERENCE = re.compile(r"[1-9][0-9]{0,3}[a-z]?")
COLLECTIONS = {"bukhari", "muslim"}
SECOND_VERSE = "33:56"
ALTERNATE_SECOND_VERSE = "3:102"

FIRST_OPENING = (
    "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ، نَحْمَدُهُ وَنَسْتَعِينُهُ وَنَسْتَغْفِرُهُ. "
    "وَأَشْهَدُ أَنْ لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، وَأَشْهَدُ أَنَّ مُحَمَّدًا عَبْدُهُ وَرَسُولُهُ. "
    "اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَى نَبِيِّنَا مُحَمَّدٍ وَعَلَى آلِهِ وَصَحْبِهِ أَجْمَعِينَ. "
    "أَمَّا بَعْدُ، فَأُوصِيكُمْ وَنَفْسِي بِتَقْوَى اللَّهِ، فَاتَّقُوا اللَّهَ وَأَطِيعُوهُ."
)
SECOND_OPENING = (
    "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ. وَأَشْهَدُ أَنْ لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، "
    "وَأَشْهَدُ أَنَّ مُحَمَّدًا عَبْدُهُ وَرَسُولُهُ. اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَى نَبِيِّنَا مُحَمَّدٍ "
    "وَعَلَى آلِهِ وَصَحْبِهِ أَجْمَعِينَ. أَمَّا بَعْدُ، فَاتَّقُوا اللَّهَ يَا عِبَادَ اللَّهِ، وَالْزَمُوا طَاعَتَهُ."
)
SECOND_DUA = (
    "اللَّهُمَّ اغْفِرْ لِلْمُؤْمِنِينَ وَالْمُؤْمِنَاتِ، وَالْمُسْلِمِينَ وَالْمُسْلِمَاتِ، "
    "الْأَحْيَاءِ مِنْهُمْ وَالْأَمْوَاتِ. اللَّهُمَّ أَصْلِحْ قُلُوبَنَا وَأَعْمَالَنَا، وَاهْدِنَا لِأَحْسَنِ الْأَخْلَاقِ، "
    "وَتَقَبَّلْ مِنَّا صَالِحَ الْأَعْمَالِ. وَصَلَّى اللَّهُ وَسَلَّمَ عَلَى نَبِيِّنَا مُحَمَّدٍ."
)
FRIDAY_SOURCES = (
    ("https://binbaz.org.sa/fatwas/20822/وجوب-الثناء-على-الله-تعالى%C2%A0والصلاة-على-رسوله-في-خطبتي-الجمعة", "khutbahs_ibnbaz"),
    ("https://sunnah.com/bukhari:928", "khutbahs_sitting_source"),
)


def read_sermon_library(directory):
    verses = json.loads((directory / "quran-verses.json").read_text(encoding="utf-8"))
    for reference in (SECOND_VERSE, ALTERNATE_SECOND_VERSE):
        if not verses.get(reference):
            raise ValueError(f"Missing sermon verse {reference}")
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
            verse = item["verse"]
            first = item["first"]
            if not VERSE_REFERENCE.fullmatch(verse) or not verses.get(verse):
                raise ValueError(f"{slug}: verse {verse} is missing or invalid")
            if (not item["title"].strip() or not isinstance(first, list) or len(first) != 2
                    or not all(isinstance(p, str) and p.strip() for p in first)
                    or not item["second"].strip()):
                raise ValueError(f"{slug}: expected a title and two written khutbahs")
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
    sources = " ".join(reference_link(href, labels[key]) for href, key in FRIDAY_SOURCES)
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

    paragraphs = "".join(f"<p>{escape(p)}</p>" for p in item["first"])
    second_verse = ALTERNATE_SECOND_VERSE if item["verse"] == SECOND_VERSE else SECOND_VERSE
    original_language = (f'<p class="sermon-note">{escape(labels["khutbahs_arabic"])}</p>' if locale != "ar" else "")
    return f'''<section class="wrap sermon-detail" aria-labelledby="sermon-heading">
<a class="sermon-back" href="../#sermons-{topic}">{escape(labels["khutbahs_back"])}</a>
<p class="sermon-topic">{escape(labels[f"khutbahs_{topic}"])}</p>
<h1 id="sermon-heading" lang="ar" dir="rtl">{escape(item["title"])}</h1>
{original_language}
<article class="card sermon-segment" lang="ar" dir="rtl" aria-labelledby="sermon-first">
<h2 id="sermon-first">الخطبة الأولى</h2>
<p class="sermon-opening">{FIRST_OPENING}</p>
{verse_markup(item["verse"])}
{paragraphs}
{hadith_markup()}
<p>أقولُ قولي هذا وأستغفرُ اللهَ لي ولكم، فاستغفروهُ إنَّه هو الغفورُ الرحيمُ.</p>
</article>
<p class="sermon-pause" lang="ar" dir="rtl" role="note">يجلسُ الخطيبُ جلسةً خفيفةً بينَ الخطبتين.</p>
<article class="card sermon-segment" lang="ar" dir="rtl" aria-labelledby="sermon-second">
<h2 id="sermon-second">الخطبة الثانية</h2>
<p class="sermon-opening">{SECOND_OPENING}</p>
{verse_markup(second_verse)}
<p>{escape(item["second"])}</p>
<p class="sermon-dua">{SECOND_DUA}</p>
</article>
<a class="sermon-back" href="../#sermons-{topic}">{escape(labels["khutbahs_back"])}</a>
</section>'''
