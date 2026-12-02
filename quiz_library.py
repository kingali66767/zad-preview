"""Render short, sourced practice quizzes for the worship lessons."""

import json
import re
from html import escape
from urllib.parse import urlsplit

INTERFACE_KEYS = ("intro", "answer", "check", "reset", "score", "correct", "incorrect")
KEY_PATTERN = re.compile(r"[a-z][a-z0-9-]*")


def load_quizzes(directory, locales):
    config = json.loads((directory / "lessons.json").read_text(encoding="utf-8"))
    sources = config["sources"]
    lessons = config["lessons"]
    for source, href in sources.items():
        url = urlsplit(href)
        if url.scheme != "https" or not url.netloc:
            raise ValueError(f"Quiz reference {source} needs a direct HTTPS link")
    questions = set()
    for lesson, entries in lessons.items():
        if not KEY_PATTERN.fullmatch(lesson) or not entries:
            raise ValueError(f"Invalid quiz lesson {lesson}")
        for entry in entries:
            question = entry["id"]
            if not KEY_PATTERN.fullmatch(question) or question in questions:
                raise ValueError(f"Invalid or duplicate quiz question {question}")
            if entry["source"] not in sources or type(entry["correct"]) is not int:
                raise ValueError(f"Quiz question {question} needs a source and a correct option")
            questions.add(question)

    result = {}
    for locale in locales:
        path = directory / f"{locale}.json"
        texts = json.loads(path.read_text(encoding="utf-8"))
        for section, keys in (("interface", INTERFACE_KEYS), ("titles", lessons), ("sources", sources)):
            if any(not isinstance(texts[section].get(key), str) or not texts[section][key].strip() for key in keys):
                raise ValueError(f"{path.name} needs a complete {section} translation")
        if set(re.findall(r"\{([a-z]+)\}", texts["interface"]["score"])) != {"correct", "total"}:
            raise ValueError(f"{path.name}: the quiz score needs correct and total placeholders")
        localized_lessons = []
        for lesson, entries in lessons.items():
            localized_questions = []
            for entry in entries:
                question = entry["id"]
                text = texts["questions"][question]
                options = text["options"]
                if (not isinstance(options, list) or len(options) < 2
                        or any(not isinstance(option, str) or not option.strip() for option in options)
                        or len(set(options)) != len(options)
                        or not 0 <= entry["correct"] < len(options)):
                    raise ValueError(f"{path.name}: invalid answer choices for {question}")
                if any(not isinstance(text.get(key), str) or not text[key].strip() for key in ("prompt", "explanation")):
                    raise ValueError(f"{path.name}: missing question or explanation for {question}")
                source = entry["source"]
                localized_questions.append({
                    **entry, "prompt": text["prompt"], "options": options, "explanation": text["explanation"],
                    "href": sources[source], "citation": texts["sources"][source],
                })
            localized_lessons.append((lesson, texts["titles"][lesson], localized_questions))
        result[locale] = (texts["interface"], localized_lessons)
    return result


def render_question(lesson, question, labels):
    name = f'quiz-{lesson}-{question["id"]}'
    options = "\n".join(
        f'<label class="quiz-option"><input type="radio" name="{name}" value="{index}" required> '
        f'<span>{escape(option)}</span></label>'
        for index, option in enumerate(question["options"])
    )
    answer = escape(question["options"][question["correct"]])
    return f'''<fieldset class="quiz-question" data-quiz-correct="{question["correct"]}">
<legend>{escape(question["prompt"])}</legend>
{options}
<p class="quiz-feedback" data-quiz-feedback></p>
<details class="quiz-answer" data-quiz-answer>
<summary>{escape(labels["answer"])}</summary>
<p><strong>{answer}</strong></p>
<p>{escape(question["explanation"])}</p>
<div class="references"><a href="{escape(question["href"])}">{escape(question["citation"])}</a></div>
</details>
</fieldset>'''


def render_quizzes(data, locale):
    labels, lessons = data
    quizzes = []
    for lesson, title, questions in lessons:
        question_markup = "\n".join(render_question(lesson, question, labels) for question in questions)
        quizzes.append(f'''<details id="quiz-{lesson}" class="worship-quiz" data-worship-quiz="{lesson}" lang="{escape(locale)}">
<summary>{escape(title)}</summary>
<p>{escape(labels["intro"])}</p>
<form data-quiz-form data-score="{escape(labels["score"])}" data-correct="{escape(labels["correct"])}" data-incorrect="{escape(labels["incorrect"])}">
<p class="quiz-score" data-quiz-score role="status" tabindex="-1"></p>
{question_markup}
<div class="quiz-actions actions">
<button type="submit" class="button green" data-quiz-submit hidden disabled>{escape(labels["check"])}</button>
<button type="reset" class="button outline" data-quiz-reset hidden>{escape(labels["reset"])}</button>
</div>
</form>
</details>''')
    return '<div class="wrap quiz-fallback">' + ''.join(quizzes) + '</div>'
