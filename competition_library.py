"""Validate and render Zad's Ramadan competition."""

import json
import re
from collections import Counter
from html import escape


TOPICS = ("fasting", "quran", "worship")
QUESTIONS_PER_TOPIC_IN_MIXED = 3
QUESTION_ID = re.compile(r"[a-z]+(?:-[a-z]+)+")
SOURCE = re.compile(r"https://(?:quran\.com/[1-9]\d{0,2}/[1-9]\d{0,2}|sunnah\.com/(?:bukhari|muslim):[1-9]\d*[a-z]?)")
STATIC_LABELS = (
    "title", "intro", "choose_mode", "mixed", *TOPICS, "start", "resume", "resume_note", "start_note",
    "confirm", "next", "finish", "back", "correct", "incorrect", "result", "retry", "review", "share",
    "share_copied", "share_field", "share_manual", "fallback",
)
FORMAT_LABELS = {
    "question_count": {"count"}, "best": {"score", "total"}, "position": {"current", "total"},
    "score": {"score"}, "score_total": {"score", "total"}, "your_answer": {"answer"},
    "right_answer": {"answer"}, "share_text": {"title", "mode", "score", "total"},
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_competition(directory, locales):
    interface = read_json(directory / "interface.json")
    questions = read_json(directory / "questions.json")
    identifiers = set()
    counts = Counter()
    for question in questions:
        ident, topic = question["id"], question["topic"]
        if not QUESTION_ID.fullmatch(ident) or ident in identifiers or topic not in TOPICS:
            raise ValueError(f"Invalid or duplicate competition question: {ident}")
        if not SOURCE.fullmatch(question["source"]):
            raise ValueError(f"{ident}: use a direct Qur’an or Sahih hadith reference")
        if type(question["correct"]) is not int or not 0 <= question["correct"] < 3:
            raise ValueError(f"{ident}: the correct option must be numbered from 0 to 2")
        identifiers.add(ident)
        counts[topic] += 1
    if any(counts[topic] < QUESTIONS_PER_TOPIC_IN_MIXED for topic in TOPICS):
        raise ValueError("Each competition topic needs at least three questions")

    result = {}
    for locale in locales:
        labels = interface[locale]
        for key in (*STATIC_LABELS, *FORMAT_LABELS):
            if not isinstance(labels.get(key), str) or not labels[key].strip():
                raise ValueError(f"{locale}: missing competition label {key}")
        for key, names in FORMAT_LABELS.items():
            if set(re.findall(r"\{([a-z]+)\}", labels[key])) != names:
                raise ValueError(f"{locale}: invalid competition placeholders in {key}")
        translated = ({question["id"]: question["ar"] for question in questions} if locale == "ar"
                      else read_json(directory / "translations" / f"{locale}.json"))
        if translated.keys() != identifiers:
            raise ValueError(f"{locale}: translations must cover the complete question bank")
        localized = []
        for question in questions:
            text = translated[question["id"]]
            options = text["options"]
            if (not isinstance(options, list) or len(options) != 3
                    or not all(isinstance(option, str) and option.strip() for option in options)
                    or len(set(options)) != len(options)
                    or not all(isinstance(text.get(key), str) and text[key].strip()
                               for key in ("prompt", "sourceLabel", "explanation"))):
                raise ValueError(f"{locale}: incomplete prompt, options or evidence for {question['id']}")
            localized.append({key: question[key] for key in ("id", "topic", "correct", "source")} |
                             {key: text[key] for key in ("prompt", "options", "explanation", "sourceLabel")})
        result[locale] = (labels, localized, counts)
    return result


def render_bank_entry(question, labels):
    options = "".join(f"<li>{escape(option)}</li>" for option in question["options"])
    answer = labels["right_answer"].format(answer=question["options"][question["correct"]])
    return f'''<details class="competition-bank-item" data-question-id="{question['id']}" data-topic="{question['topic']}" data-correct="{question['correct']}">
<summary>{escape(question['prompt'])}</summary>
<ol class="competition-bank-options">{options}</ol>
<p><strong>{escape(answer)}</strong></p>
<p class="competition-bank-explanation">{escape(question['explanation'])}</p>
<a href="{escape(question['source'])}">{escape(question['sourceLabel'])}</a>
</details>'''


def render_competition(data, icon):
    labels, questions, counts = data
    mode_counts = {"mixed": len(TOPICS) * QUESTIONS_PER_TOPIC_IN_MIXED} | counts
    modes = "\n".join(
        f'''<label class="competition-mode">
<input type="radio" name="competition-mode" value="{mode}" data-count="{mode_counts[mode]}"{' checked' if mode == 'mixed' else ''}>
<span class="competition-mode-copy"><strong>{escape(labels[mode])}</strong><small data-mode-count></small><small class="competition-best" data-best hidden></small></span>
</label>'''
        for mode in ("mixed", *TOPICS)
    )
    bank = "\n".join(render_bank_entry(question, labels) for question in questions)
    ui_data = escape(json.dumps(labels, ensure_ascii=False, separators=(",", ":")))
    t = {key: escape(value) for key, value in labels.items()}
    return f'''<section class="wrap competition" id="ramadan-competition" aria-labelledby="competition-heading" data-competition-labels="{ui_data}">
<header class="competition-hero">
<div class="competition-hero-content"><h1 id="competition-heading">{t['title']}</h1><p>{t['intro']}</p></div>
<span class="section-icon competition-hero-icon" aria-hidden="true">{icon}</span>
</header>
<section class="competition-panel competition-setup" data-screen="setup" aria-labelledby="competition-setup-title" hidden>
<h2 id="competition-setup-title" tabindex="-1">{t['choose_mode']}</h2>
<fieldset class="competition-modes"><legend class="visually-hidden">{t['choose_mode']}</legend>{modes}</fieldset>
<div class="competition-actions"><button class="button green" type="button" data-start>{t['start']}</button></div>
<p class="competition-note" data-setup-note>{t['start_note']}</p>
</section>
<section class="competition-panel competition-play" data-screen="play" aria-labelledby="competition-question-title" hidden>
<div class="competition-progress">
<div class="competition-progress-info"><span id="competition-position" data-position></span><span data-score></span></div>
<progress aria-labelledby="competition-position" max="1" value="0"></progress>
</div>
<form class="competition-form">
<fieldset class="competition-question"><legend class="competition-question-title" id="competition-question-title" tabindex="-1"></legend>
<div class="competition-options"></div>
</fieldset>
<div class="competition-feedback" tabindex="-1" hidden><strong data-feedback-heading></strong><p data-explanation></p><a data-source></a></div>
<div class="competition-actions">
<button class="button green" type="submit" data-confirm disabled>{t['confirm']}</button>
<button class="button green" type="button" data-next hidden>{t['next']}</button>
<button class="button outline" type="button" data-back>{t['back']}</button>
</div>
</form>
</section>
<section class="competition-panel competition-result" data-screen="result" aria-labelledby="competition-result-title" hidden>
<h2 id="competition-result-title" tabindex="-1">{t['result']}</h2>
<p class="competition-result-score" data-final-score></p>
<p class="competition-note" data-final-best></p>
<div class="competition-actions">
<button class="button green" type="button" data-retry>{t['retry']}</button>
<button class="button outline" type="button" data-share-result>{t['share']}</button>
<button class="button outline" type="button" data-back>{t['back']}</button>
</div>
<div class="competition-share-field" hidden><label for="competition-share-text">{t['share_field']}</label><textarea id="competition-share-text" rows="3" dir="auto" readonly></textarea></div>
<p class="competition-note" data-share-status role="status"></p>
<details class="competition-review"><summary>{t['review']}</summary><div class="competition-review-items"></div></details>
</section>
<section class="competition-panel competition-library" aria-labelledby="competition-library-title">
<h2 id="competition-library-title">{t['fallback']}</h2>
{bank}
</section>
</section>'''
