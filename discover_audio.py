"""Pronunciation and recitation panels for Zad's Discover Islam guide."""

from html import escape


RECITATION_ORIGIN = "https://media.way2quran.com"
FATIHA_AUDIO = f"{RECITATION_ORIGIN}/mahmoud-khalil-al-hosary-(reciter)/hafs-an-asim/001.mp3"
FATIHA_SOURCE = "https://way2quran.com/ar/reciters/mahmoud-khalil-al-hosary"
SHAHADA_SOURCE = "https://commons.wikimedia.org/wiki/File:Shahadah.ogg"
CC_BY_SA = "https://creativecommons.org/licenses/by-sa/3.0/"
DUA_SOURCE = "https://opendua.org/licence/audio"
PRAYER_REFERENCE = "https://sunnah.com/abudawud:874"

FATIHA = (
    "بِسْمِ ٱللَّهِ ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ",
    "ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَـٰلَمِينَ",
    "ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ",
    "مَـٰلِكِ يَوْمِ ٱلدِّينِ",
    "إِيَّاكَ نَعْبُدُ وَإِيَّاكَ نَسْتَعِينُ",
    "ٱهْدِنَا ٱلصِّرَٰطَ ٱلْمُسْتَقِيمَ",
    "صِرَٰطَ ٱلَّذِينَ أَنْعَمْتَ عَلَيْهِمْ غَيْرِ ٱلْمَغْضُوبِ عَلَيْهِمْ وَلَا ٱلضَّآلِّينَ",
)
PRAYER_DHIKR = (
    ("ruku.mp3", "سُبْحَانَ رَبِّيَ الْعَظِيمِ"),
    ("sujud.mp3", "سُبْحَانَ رَبِّيَ الْأَعْلَى"),
    ("between-prostrations.mp3", "رَبِّ اغْفِرْ لِي، رَبِّ اغْفِرْ لِي"),
)

GUIDE_AUDIO = {
    "ar": {
        "shahada": "استمع إلى نطق الشهادتين",
        "converted": "تحويل إلى MP3",
        "fatihah": "استمع إلى سورة الفاتحة",
        "reciter": "محمود خليل الحصري · Way2Quran",
        "read": "الآيات ومعانيها",
        "quran": "سورة الفاتحة في المصحف",
        "prayer": "تدرّب على نطق أذكار الصلاة",
        "recording": "أداء محمد جمعة لصالح OpenDua",
        "hadith": "سنن أبي داود ٨٧٤",
        "play": "افتح التسجيل",
        "positions": (
            ("في الركوع", "أنزّه ربّي العظيم عن كل نقص."),
            ("في السجود", "أنزّه ربّي الأعلى عن كل نقص."),
            ("بين السجدتين", "يا رب، اغفر لي ذنوبي."),
        ),
        "meanings": (
            "أبدأ باسم الله صاحب الرحمة الواسعة.",
            "الثناء كله لله، ربّ الخلق أجمعين.",
            "الواسع الرحمة، الذي يرحم عباده.",
            "مالك يوم الحساب والجزاء.",
            "نخصّك بالعبادة، ونطلب العون منك.",
            "أرشدنا إلى طريق الحق، وثبّتنا عليه.",
            "طريق من أنعمت عليهم بالهداية، بعيدًا عن طريق من استحقوا غضبك أو ضلّوا.",
        ),
    },
    "en": {
        "shahada": "Listen to the Shahada in Arabic",
        "converted": "Converted to MP3",
        "fatihah": "Listen to Al-Fatihah",
        "reciter": "Mahmoud Khalil Al Hosary · Way2Quran",
        "read": "Verses and their meanings",
        "quran": "Al-Fatihah in the Qur’an",
        "prayer": "Practise the words of prayer",
        "recording": "Recitation by Muhammad Jumah for OpenDua",
        "hadith": "Sunan Abi Dawud 874",
        "play": "Open the recording",
        "positions": (
            ("While bowing", "Glory be to my Lord, the Magnificent."),
            ("While prostrating", "Glory be to my Lord, the Most High."),
            ("Between the two prostrations", "My Lord, forgive me. My Lord, forgive me."),
        ),
        "meanings": (
            "In the name of Allah, the Most Compassionate, the Most Merciful.",
            "All praise belongs to Allah, Lord of all creation.",
            "The Most Compassionate, the Most Merciful.",
            "Master of the Day of Judgement.",
            "You alone we worship, and You alone we ask for help.",
            "Guide us to the straight path.",
            "The path of those You have favoured, away from the path of those who incurred anger or went astray.",
        ),
    },
    "ur": {
        "shahada": "عربی میں شہادتین کا تلفظ سنیں",
        "converted": "MP3 میں تبدیل کیا گیا",
        "fatihah": "سورۂ فاتحہ سنیں",
        "reciter": "محمود خلیل حصری · Way2Quran",
        "read": "آیات اور ان کے معانی",
        "quran": "مصحف میں سورۂ فاتحہ",
        "prayer": "نماز کے اذکار کا تلفظ سیکھیں",
        "recording": "محمد جمعہ کی آواز میں، OpenDua کے لیے",
        "hadith": "سنن ابی داؤد ۸۷۴",
        "play": "ریکارڈنگ کھولیں",
        "positions": (
            ("رکوع میں", "میرا عظمت والا رب ہر نقص سے پاک ہے۔"),
            ("سجدے میں", "میرا سب سے بلند رب ہر نقص سے پاک ہے۔"),
            ("دونوں سجدوں کے درمیان", "اے میرے رب، مجھے بخش دے۔ اے میرے رب، مجھے بخش دے۔"),
        ),
        "meanings": (
            "اللہ کے نام سے، جو بہت مہربان، نہایت رحم کرنے والا ہے۔",
            "تمام تعریفیں اللہ کے لیے ہیں، جو سارے جہانوں کا رب ہے۔",
            "بہت مہربان، نہایت رحم کرنے والا۔",
            "روزِ جزا کا مالک۔",
            "ہم تیری ہی عبادت کرتے ہیں اور تجھ ہی سے مدد مانگتے ہیں۔",
            "ہمیں سیدھا راستہ دکھا۔",
            "ان لوگوں کا راستہ جن پر تو نے انعام کیا، ان لوگوں کی راہ سے دور جن پر غضب ہوا یا جو بھٹک گئے۔",
        ),
    },
    "zh": {
        "shahada": "听阿拉伯语作证词的发音",
        "converted": "已转换为 MP3",
        "fatihah": "聆听《开端章》",
        "reciter": "马哈茂德·哈利勒·侯萨里 · Way2Quran",
        "read": "经文及其含义",
        "quran": "在《古兰经》中阅读《开端章》",
        "prayer": "练习礼拜用语",
        "recording": "穆罕默德·朱马为 OpenDua 诵读",
        "hadith": "《艾布·达伍德圣训集》第 874 段",
        "play": "打开录音",
        "positions": (
            ("鞠躬时", "赞颂我伟大的主超绝一切缺陷。"),
            ("叩头时", "赞颂我至高的主超绝一切缺陷。"),
            ("两次叩头之间", "我的主啊，求你宽恕我。我的主啊，求你宽恕我。"),
        ),
        "meanings": (
            "奉至仁至慈的真主之名。",
            "一切赞颂全归真主，众世界的养主。",
            "至仁至慈的主。",
            "报应日的主宰。",
            "我们只崇拜你，只向你求助。",
            "求你引导我们走上正道。",
            "你所施恩之人的道路，远离受谴怒之人和迷误之人的道路。",
        ),
    },
    "fr": {
        "shahada": "Écouter la chahada en arabe",
        "converted": "Converti au format MP3",
        "fatihah": "Écouter Al-Fatiha",
        "reciter": "Mahmoud Khalil Al-Hosary · Way2Quran",
        "read": "Les versets et leur sens",
        "quran": "Al-Fatiha dans le Coran",
        "prayer": "S’entraîner à prononcer les paroles de la prière",
        "recording": "Récitation de Muhammad Jumah pour OpenDua",
        "hadith": "Sunan Abi Dawud 874",
        "play": "Ouvrir l’enregistrement",
        "positions": (
            ("Pendant l’inclinaison", "Gloire à mon Seigneur, l’Immense."),
            ("Pendant la prosternation", "Gloire à mon Seigneur, le Très-Haut."),
            ("Entre les deux prosternations", "Mon Seigneur, pardonne-moi. Mon Seigneur, pardonne-moi."),
        ),
        "meanings": (
            "Au nom d’Allah, le Tout Miséricordieux, le Très Miséricordieux.",
            "Toute louange appartient à Allah, Seigneur des mondes.",
            "Le Tout Miséricordieux, le Très Miséricordieux.",
            "Maître du Jour de la rétribution.",
            "C’est Toi seul que nous adorons, et de Toi seul que nous implorons l’aide.",
            "Guide-nous sur le droit chemin.",
            "Le chemin de ceux que Tu as comblés de bienfaits, loin de la voie de ceux qui ont encouru la colère ou se sont égarés.",
        ),
    },
    "es": {
        "shahada": "Escucha la shahada en árabe",
        "converted": "Convertido a MP3",
        "fatihah": "Escucha Al-Fátiha",
        "reciter": "Mahmoud Khalil Al Hosary · Way2Quran",
        "read": "Versículos y su significado",
        "quran": "Al-Fátiha en el Corán",
        "prayer": "Practica las palabras de la oración",
        "recording": "Recitación de Muhammad Jumah para OpenDua",
        "hadith": "Sunan Abi Dawud 874",
        "play": "Abrir la grabación",
        "positions": (
            ("Durante la inclinación", "Gloria a mi Señor, el Magnífico."),
            ("Durante la postración", "Gloria a mi Señor, el Altísimo."),
            ("Entre las dos postraciones", "Señor mío, perdóname. Señor mío, perdóname."),
        ),
        "meanings": (
            "En el nombre de Alá, el Compasivo, el Misericordioso.",
            "Toda alabanza pertenece a Alá, Señor de los mundos.",
            "El Compasivo, el Misericordioso.",
            "Dueño del Día del Juicio.",
            "Solo a Ti adoramos y solo a Ti pedimos ayuda.",
            "Guíanos por el camino recto.",
            "El camino de quienes has favorecido, lejos del de quienes incurrieron en la ira o se extraviaron.",
        ),
    },
}


def audio_link(url, text):
    return f'<a href="{escape(url)}">{escape(text)}</a>'


def audio_player(url, label, fallback):
    return (f'<audio class="discover-audio-player" controls preload="none" aria-label="{escape(label)}">'
            f'<source src="{escape(url)}" type="audio/mpeg">'
            f'{audio_link(url, fallback)}</audio>')


def render_shahada_audio(code, assets):
    labels = GUIDE_AUDIO[code]
    url = f"{assets}discover-audio/shahada.mp3"
    credits = f"{assets}discover-audio/credits.txt"
    return f'''<div class="discover-audio">
<p class="discover-audio-label">{escape(labels["shahada"])}</p>
{audio_player(url, labels["shahada"], labels["play"])}
<p class="discover-sources">{audio_link(SHAHADA_SOURCE, "iSurrender · Wikimedia Commons")} · {audio_link(CC_BY_SA, "CC BY-SA 3.0")} · {audio_link(credits, labels["converted"])}</p>
</div>'''


def render_prayer_audio(code, assets, quran_url):
    labels = GUIDE_AUDIO[code]
    verses = "".join(
        f'<li><span lang="ar" dir="rtl">{escape(verse)}</span><p>{escape(meaning)}</p></li>'
        for verse, meaning in zip(FATIHA, labels["meanings"], strict=True)
    )
    invocations = "\n".join(
        f'<li><h6>{escape(title)}</h6><p lang="ar" dir="rtl">{escape(arabic)}</p>'
        f'<p>{escape(meaning)}</p>{audio_player(f"{assets}discover-audio/{name}", title, labels["play"])}</li>'
        for (name, arabic), (title, meaning) in zip(PRAYER_DHIKR, labels["positions"], strict=True)
    )
    return f'''<div class="discover-audio">
<h5>{escape(labels["fatihah"])}</h5>
{audio_player(FATIHA_AUDIO, labels["fatihah"], labels["play"])}
<p class="discover-sources">{audio_link(FATIHA_SOURCE, labels["reciter"])} · {audio_link(quran_url, labels["quran"])}</p>
<details class="discover-audio-transcript">
<summary>{escape(labels["read"])}</summary>
<ol>{verses}</ol>
</details>
<h5>{escape(labels["prayer"])}</h5>
<ul class="discover-audio-invocations">{invocations}</ul>
<p class="discover-sources">{audio_link(PRAYER_REFERENCE, labels["hadith"])} · {audio_link(DUA_SOURCE, labels["recording"] + " · CC BY 4.0")}</p>
</div>'''
