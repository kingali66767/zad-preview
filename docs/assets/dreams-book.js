"use strict";

(() => {
  const section = document.querySelector("#dreams-book-search");
  if (!section) return;

  const form = section.querySelector("form");
  const input = section.querySelector('input[name="q"]');
  const status = section.querySelector("#dreams-book-status");
  const results = section.querySelector("#dreams-book-results");
  const external = section.querySelector("[data-book-external]");
  const pageLink = new URL(section.dataset.bookPage);
  const numbers = new Intl.NumberFormat(document.documentElement.lang);
  let bookRequest;
  let latestSearch = 0;

  function fold(word) {
    return word.normalize("NFKD").replace(/[\p{M}ـ]/gu, "")
      .replace(/[ىی]/gu, "ي").replace(/ة/gu, "ه").replace(/ک/gu, "ك");
  }

  function withoutArticle(word) {
    return word.replace(/^[وف]?(?:[بكل]?ال|لل)(?=[\p{Script=Arabic}]{3,}$)/u, "");
  }

  const equivalents = [
    "أسنان أسناني أسنانه أسنانها أسنانك السن سني سنك سنوني سنونه سنونك ضرس ضرسي أضراس ضروسي ضروسه أضراسي أضراسه ضرسه",
    "سقوط سقط سقطت سقطتْ تسقط يسقط تساقط تساقطت طاح طاحت طحت يطيح تطيح طيحت",
    "ثعبان ثعبانا ثعابين حية حيات أفعى أفاعي ثعبونه ثعبانة",
    "يطاردني تطاردني يطارد تطارد طارد يلاحقني تلاحقني يلاحق تلاحق تلحقني يلحقني لحق لاحق وراء خلف خلفه خلفها خلفي خلفك تتبعه يتبعه",
    "الطيران طيران أطير يطير تطير طرت طار طارت يطيرون أحلق تحلق يحلق",
    "الغرق غرق غرقا غرقت غرقوا أغرق غريق أغرقني أغرقه يغرق تغرق",
    "موت مات ماتت ميت ميتا ميتة أموات يموت تموت مت توفى توفي الوفاة متوفى متوفي",
    "تزوج زواج نكاح عرس زواجها تزوجت أتزوج يتزوج متزوج العرس",
    "ولد ولاده ولادة أنجبت أنجب ولدت تلد إنجاب",
    "الطفل طفل طفلا طفلة أطفال رضيع صبي صبيا غلام غلاما",
    "كلب كلبا كلاب كلبه",
    "قط قطا قطة قطط قطو قطوه قطوتي سنور هر هرة",
    "لبن اللبن حليب الحليب",
    "ماء الماء مويه موية مياه الميه",
    "أب أبو أبويا أبوي أبي أباه أبوه والدي",
    "أم الأم أمي أمه أمها أمهات والدة والدتي",
    "بيت بيته بيتي بيتها منزل منزلي منزله دار داره داري دارها",
    "البحر بحر بحرا البحرين",
    "ذهب الذهب ذهبا ذهبية",
    "فلوس نقود النقود درهم دراهم دينار دنانير",
    "يد يدي يده يدها يديك يدا اليد",
  ];
  const aliasKeys = new Map();
  for (const group of equivalents) {
    const words = group.split(" ").map((word) => withoutArticle(fold(word)));
    for (const word of words) aliasKeys.set(word, words[0]);
  }

  const common = new Set(("حلم حلمت حلمنا حلما حلمي الأحلام رؤية رؤيه رأيت رأى رأينا ارى شفت شاف شافت شفته شفتها شايف "
    + "تفسير تفسيره تفسيرها فسر فسري تعبير تأويل المنام منام في وفي من عن مع على وعلى إلى الى أو و ثم "
    + "وإن إن ان إني اني أن أني انا أنا انني إني كنت كأني كأنها كان كأنه اللي الي هذي هذا وش شنو ايش "
    + "حلمت بالمنام وشو ماهو معنى معناته يعني ماذا ما كيف هل عند عندي هناك ايش أبغى ابي اريد ممكن "
    + "لابن ابن بن سيرين محمد فضلك لو كان فيه فيها وبعد بعدها أكثر مرة جدا كذا كنت")
    .split(" ").map((word) => withoutArticle(fold(word))));

  function tokenize(text) {
    return Array.from(text.matchAll(/[\p{Script=Arabic}][\p{Script=Arabic}\p{M}]*/gu), (match) => {
      const literal = withoutArticle(fold(match[0]));
      const unclitic = literal.replace(/^[بوف](?=[\p{Script=Arabic}]{3,}$)/u, "");
      return { literal, key: aliasKeys.get(literal) ?? aliasKeys.get(unclitic) ?? literal,
        start: match.index, end: match.index + match[0].length };
    });
  }

  function plainText(html) {
    return html.replace(/<\s*(script|style)\b[^>]*>[\s\S]*?<\/\s*\1\s*>/giu, " ")
      .replace(/<[^>]*>/gu, " ").replace(/[\u202a-\u202e\u2066-\u2069]/gu, "")
      .replace(/\s+/gu, " ").trim();
  }

  function indexBook(data) {
    if (!Array.isArray(data?.pages) || !data.pages.length || data.pages.length > 1200) {
      throw new Error("Unexpected Turath book format");
    }
    let inSnakeChapter = false;
    return data.pages.map((page, offset) => {
      const original = page?.text;
      if (typeof original !== "string") throw new Error("Unexpected Turath page format");
      const heading = plainText(original.match(/<span\b[^>]*\bdata-type="title"[^>]*>(.*?)<\/span>/u)?.[1] ?? "");
      if (heading) inSnakeChapter = /الهوام والحشرات|الحيات/u.test(heading);
      const text = plainText(original);
      const tokens = tokenize(text);
      // «حية» can mean alive. Match it as a snake when its chapter or page identifies that sense.
      const hasSnakeContext = inSnakeChapter || /ثعبان|ثعابين|الحيات|أفعى|أفاعي|لدغ|جحر/u.test(text);
      if (!hasSnakeContext) {
        for (const token of tokens) {
          if (token.key === "ثعبان" && token.literal.endsWith("حيه")) token.key = token.literal;
        }
      }
      return { page: offset + 1, text, heading, tokens };
    });
  }

  async function downloadBook() {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 12000);
    try {
      const response = await fetch(section.dataset.bookSource, {
        credentials: "omit", referrerPolicy: "no-referrer", redirect: "error", signal: controller.signal,
      });
      if (!response.ok) throw new Error(`Turath HTTP ${response.status}`);
      return indexBook(await response.json());
    } finally {
      clearTimeout(timeout);
    }
  }

  function loadBook() {
    bookRequest ??= downloadBook().catch((error) => {
      bookRequest = undefined;
      throw error;
    });
    return bookRequest;
  }

  function findPassage(page, requested) {
    const hits = [];
    page.tokens.forEach((token, index) => {
      if (requested.has(token.key)) hits.push({ index, ...token });
    });
    let best;
    // Prefer distinct terms occurring together before repeated or distant occurrences.
    for (let start = 0; start < hits.length; start += 1) {
      const first = hits[start];
      const covered = new Set();
      const exact = new Set();
      for (let end = start; end < hits.length && hits[end].index - first.index <= 24; end += 1) {
        const last = hits[end];
        covered.add(last.key);
        if (requested.get(last.key).has(last.literal)) exact.add(last.key);
        const score = covered.size * 1000 + Math.min(hits.length, 14) * 3 + exact.size * 7
          - (last.index - first.index) * 2;
        if (!best || score > best.score) {
          best = { first: first.index, last: last.index, coverage: covered.size, score };
        }
      }
    }
    return best && { ...best, page };
  }

  function appendExcerpt(quote, { page, first, last }, requested) {
    const { tokens, text } = page;
    const low = Math.max(0, first - 10);
    const high = Math.min(tokens.length - 1, last + 17);
    let position = low ? tokens[low].start : 0;
    if (low) quote.append("… ");
    for (const token of tokens.slice(low, high + 1)) {
      if (!requested.has(token.key)) continue;
      const match = document.createElement("mark");
      match.textContent = text.slice(token.start, token.end);
      quote.append(text.slice(position, token.start), match);
      position = token.end;
    }
    if (high + 1 < tokens.length) quote.append(text.slice(position, tokens[high].end), " …");
    else quote.append(text.slice(position));
  }

  function renderPassage(match, requested) {
    const card = document.createElement("article");
    card.className = "dreams-book-match";
    if (match.page.heading) {
      const title = document.createElement("h3");
      title.lang = "ar";
      title.dir = "rtl";
      title.textContent = match.page.heading;
      card.append(title);
    }
    const quote = document.createElement("blockquote");
    quote.lang = "ar";
    quote.dir = "rtl";
    appendExcerpt(quote, match, requested);
    const source = document.createElement("a");
    pageLink.searchParams.set("page", match.page.page);
    source.href = pageLink.href;
    source.textContent = section.dataset.bookPageLabel.replace("{page}", numbers.format(match.page.page));
    quote.cite = source.href;
    card.append(quote, source);
    return card;
  }

  function announce(text) {
    status.hidden = false;
    status.textContent = text;
  }

  async function search() {
    const sequence = ++latestSearch;
    const query = input.value.trim();
    const requested = new Map();
    // Expand the colloquial «وراي» in the query only; folding «ورأى» in the book produces the same spelling.
    const searchPhrase = query.replace(/(^|[^\p{L}\p{M}])ورا(?:يا|ي)(?=$|[^\p{L}\p{M}])/gu, "$1خلفي");
    for (const token of tokenize(searchPhrase)) {
      if (token.literal.length < 2 || common.has(token.literal)) continue;
      if (!requested.has(token.key)) requested.set(token.key, new Set());
      requested.get(token.key).add(token.literal);
    }
    const destination = new URL(form.action);
    destination.searchParams.set("q", query);
    destination.searchParams.set("book", form.elements.book.value);
    external.href = destination.href;
    results.replaceChildren();
    results.hidden = true;
    if (!requested.size) {
      announce(section.dataset.bookTextOnly);
      return;
    }
    announce(section.dataset.bookLoading);

    let pages;
    try {
      pages = await loadBook();
    } catch {
      if (sequence === latestSearch) announce(section.dataset.bookError);
      return;
    }
    if (sequence !== latestSearch) return;
    const minimumCoverage = Math.min(2, requested.size);
    const sorted = pages.map((page) => findPassage(page, requested))
      .filter((passage) => passage && passage.coverage >= minimumCoverage)
      .sort((a, b) => b.score - a.score || a.page.page - b.page.page);
    if (!sorted.length) {
      announce(section.dataset.bookNoResults);
      return;
    }
    const coverage = sorted[0].coverage;
    const shown = sorted.filter((passage) => passage.coverage === coverage).slice(0, 4);
    results.append(...shown.map((passage) => renderPassage(passage, requested)));
    results.hidden = false;
    const announcement = coverage < requested.size ? section.dataset.bookPartial : section.dataset.bookFound;
    announce(announcement.replace("{count}", numbers.format(shown.length)));
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    search();
  });
  input.addEventListener("input", () => {
    if (input.value.trim()) return;
    latestSearch += 1;
    results.replaceChildren();
    results.hidden = true;
    status.hidden = true;
    const destination = new URL(external.href);
    destination.searchParams.delete("q");
    external.href = destination.href;
  });
  for (const example of section.querySelectorAll("[data-book-query]")) {
    example.addEventListener("click", (event) => {
      if (event.button || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      event.preventDefault();
      input.value = example.dataset.bookQuery;
      search();
    });
  }
})();
