"""Validate and render counters for documented dhikr repetitions."""

from html import escape
import re


INTERFACE = {
    "ar": ("التكرار", "سجّل تكرارًا", "صفّر العدّاد", "{count} من {target}", "اكتمل العدد",
           "تعذّر حفظ العدّاد. يبقى التقدّم في هذه الصفحة ما دامت مفتوحة."),
    "en": ("Repetitions", "Count one", "Reset count", "{count} of {target}", "Target reached",
           "The count could not be saved. Progress stays on this page while it is open."),
    "ur": ("تکرار", "ایک بار شمار کریں", "گنتی صفر کریں", "{target} میں سے {count}", "مقررہ تعداد پوری ہوگئی",
           "گنتی محفوظ نہیں ہو سکی۔ صفحہ کھلا رہنے تک گنتی برقرار رہے گی۔"),
    "zh": ("诵念次数", "记一次", "清零", "已念 {count} 次，共 {target} 次", "已达到次数",
           "无法保存计数。此页面保持打开时会保留进度。"),
    "fr": ("Répétitions", "Compter une fois", "Remettre à zéro", "{count} sur {target}", "Nombre atteint",
           "Le compteur n’a pas pu être enregistré. La progression est conservée tant que cette page reste ouverte."),
}

PHRASES = {
    "ikhlas": ("سورة الإخلاص", "Surah Al-Ikhlas", "سورۂ اخلاص", "《忠诚章》", "Sourate Al-Ikhlas"),
    "falaq": ("سورة الفلق", "Surah Al-Falaq", "سورۂ فلق", "《黎明章》", "Sourate Al-Falaq"),
    "nas": ("سورة الناس", "Surah An-Nas", "سورۂ ناس", "《世人章》", "Sourate An-Nas"),
    "physical-wellbeing": (
        "العافية في البدن والسمع والبصر", "Well-being of body, hearing, and sight",
        "بدن، سماعت اور بینائی کی عافیت", "求身体、听觉和视觉安康",
        "La santé du corps, de l’ouïe et de la vue",
    ),
    "seek-refuge": (
        "الاستعاذة من الكفر والفقر وعذاب القبر", "Seeking refuge from disbelief, poverty, and punishment in the grave",
        "کفر، غربت اور عذابِ قبر سے پناہ", "求庇护免于不信、贫穷和坟墓的惩罚",
        "Demander protection contre la mécréance, la pauvreté et le châtiment de la tombe",
    ),
    "astaghfirullah": "أَسْتَغْفِرُ اللَّهَ",
    "subhanallah": "سُبْحَانَ اللَّهِ",
    "alhamdulillah": "الْحَمْدُ لِلَّهِ",
    "allahuakbar": "اللَّهُ أَكْبَرُ",
    "sleep-sequence": (
        "قراءة السور الثلاث ثم المسح", "Reciting the three surahs, then wiping over the body",
        "تین سورتیں پڑھنا، پھر جسم پر ہاتھ پھیرنا", "诵念三章经文，然后擦拭身体",
        "Réciter les trois sourates, puis passer les mains sur le corps",
    ),
}

LANGUAGES = tuple(INTERFACE)
IDENTIFIER = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")


def validate_counters(items, slug):
    ids = set()
    for item in items:
        if "counters" not in item:
            continue
        counters = item["counters"]
        if not isinstance(counters, list) or not counters or not item.get("repeat"):
            raise ValueError(f"Counter in {slug} requires documented repetitions: {item['title']}")
        for counter in counters:
            if not isinstance(counter, dict) or not {"id", "target"} <= counter.keys() <= {"id", "target", "label"}:
                raise ValueError(f"Invalid counter in {slug}: {counter}")
            name, target = counter["id"], counter["target"]
            if not isinstance(name, str) or not IDENTIFIER.fullmatch(name) or name in ids:
                raise ValueError(f"Invalid or duplicate counter ID in {slug}: {name}")
            if type(target) is not int or not 0 < target <= 2**53 - 1:
                raise ValueError(f"Invalid counter target in {slug}: {name}")
            if "label" in counter and (not isinstance(counter["label"], str) or counter["label"] not in PHRASES):
                raise ValueError(f"Invalid counter label in {slug}: {name}")
            if len(counters) > 1 and "label" not in counter:
                raise ValueError(f"Multiple counters need named phrases in {slug}: {name}")
            ids.add(name)


def render_counters(item, locale, category_slug):
    counters = item.get("counters", ())
    if not counters:
        return ""
    heading, count_one, reset, progress, completed, storage_warning = INTERFACE[locale]
    tracks = []
    for counter in counters:
        name = counter["id"]
        target = counter["target"]
        prefix = f"dhikr-{category_slug}-{name}"
        phrase = PHRASES.get(counter.get("label"))
        if isinstance(phrase, str):
            title = f'<bdi lang="ar" dir="rtl">{escape(phrase)}</bdi>'
        elif phrase is not None:
            title = escape(phrase[LANGUAGES.index(locale)])
        else:
            title = f'{escape(heading)}<span class="visually-hidden"> · {escape(item["title"])}</span>'
        tracks.append(f'''<div class="adhkar-counter" data-dhikr-counter="{name}" data-category="{category_slug}" data-target="{target}"
  data-progress-format="{escape(progress)}" role="group" aria-labelledby="{prefix}-name">
  <div class="adhkar-counter-overview">
    <span id="{prefix}-name" class="adhkar-counter-name">{title}</span>
    <output class="adhkar-counter-status" role="status" aria-atomic="true">
      <span class="visually-hidden">{escape(heading)} </span><span data-count-progress></span>
      <span data-count-complete hidden>{escape(completed)}</span>
    </output>
  </div>
  <progress class="adhkar-counter-meter" value="0" max="{target}" aria-hidden="true"></progress>
  <div class="adhkar-counter-actions">
    <button id="{prefix}-increment" class="adhkar-counter-increment" type="button" data-count-increment
      aria-labelledby="{prefix}-increment {prefix}-name">{escape(count_one)}</button>
    <button id="{prefix}-reset" class="adhkar-counter-reset" type="button" data-count-reset
      aria-labelledby="{prefix}-reset {prefix}-name" aria-disabled="true">{escape(reset)}</button>
  </div>
</div>''')
    return ('<div class="adhkar-counters" data-dhikr-counters hidden>\n'
            + "\n".join(tracks)
            + f'\n<p class="adhkar-counter-warning" data-count-warning role="status" hidden>{escape(storage_warning)}</p>\n</div>')
