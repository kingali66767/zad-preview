"use strict";

(() => {
  const root = document.querySelector("#dreams");
  if (!root) return;

  const form = root.querySelector(".dreams-search");
  const input = form.querySelector('input[type="search"]');
  const clear = form.querySelector('button[type="reset"]');
  const status = form.querySelector(".dreams-status");
  const navigation = root.querySelector(".dreams-jump");
  const allSources = form.querySelector('input[value="all"]');
  const sirinSources = form.querySelector('input[value="sirin"]');
  const broaden = form.querySelector("[data-search-all]");
  const count = new Intl.NumberFormat(document.documentElement.lang === "ar" ? "ar-SA" : document.documentElement.lang);

  function words(text) {
    return text.normalize("NFKD").toLowerCase().replace(/[\p{M}ـ\u200c\u200d]/gu, "")
      .replace(/ٱ/g, "ا").replace(/[ىی]/g, "ي").replace(/ک/g, "ك").replace(/ة/g, "ه")
      .replace(/[^\p{L}\p{N}]+/gu, " ").trim().split(/\s+/).filter(Boolean)
      .map((word) => word.replace(/^[وف]?[بكل]?ال(?=[\p{Script=Arabic}]{2,}$)/u, ""));
  }

  const common = new Set(words("أنا أن إني أني كنت حلمت رأيت شفت شايف شاهدت حلم رؤيا رؤية المنام النوم فيه في من إلى ما ماذا معنى تفسير تأويل تعبير قال قاله ورد أقوال عن عنه الذي الإمام هو هي هل كيف وش أو i saw dream dreamed about what how does mean meaning interpretation a an the of in je ai jai vu j rêvé reve fait et en le la les de des du d un une خواب میں نے دیکھا دیکھی کا کی کے اور تعبیر"));
  const authorNames = ["محمد بن سيرين رحمه الله", "ابن سيرين رحمه الله", "محمد بن سيرين", "محمد ابن سيرين",
    "لابن سيرين", "وابن سيرين", "ابن سيرين", "بن سيرين", "muhammad ibn sirin", "ibn e sirin",
    "ibn sirin", "ibn sirine"].map((name) => ` ${words(name).join(" ")} `);
  const groups = Array.from(root.querySelectorAll(".dreams-group"), (group) => ({
    group,
    jump: navigation.querySelector(`a[href="#${group.id}"]`),
    sirin: group.id === "dreams-sirin",
    cards: Array.from(group.querySelectorAll(".dreams-card"), (card) => ({
      card,
      title: words(`${card.querySelector("h3").textContent} ${card.dataset.keywords}`),
      body: words(Array.from(card.querySelectorAll(":scope > p:not(.dreams-provenance)"), (p) => p.textContent).join(" ")),
    })),
  }));

  function searchTerms(value) {
    const query = words(value.trim().replace(/^(?:我)?梦[见到]/, ""));
    let normalized = ` ${query.join(" ")} `;
    let wantsSirin = false;
    for (const name of authorNames) {
      if (!normalized.includes(name)) continue;
      wantsSirin = true;
      normalized = normalized.replaceAll(name, " ");
    }
    normalized = normalized.replace(/伊本 ?(?:西林|西里恩)(?:的)?/g, () => {
      wantsSirin = true;
      return " ";
    });
    const terms = [...new Set(normalized.trim().split(/\s+/).filter((term) => term && !common.has(term)))];
    return { terms, wantsSirin, searching: query.length > 0 };
  }

  function matches(index, term) {
    const variations = [term];
    if (/^ب[\p{Script=Arabic}]{3,}$/u.test(term)) variations.push(term.slice(1));
    return variations.some((part) => index.some((word) => word === part
      || (/\p{Script=Han}/u.test(part) ? word.includes(part) : part.length >= 3 && word.startsWith(part))));
  }

  function filter() {
    const { terms, wantsSirin, searching } = searchTerms(input.value);
    const sirinOnly = sirinSources.checked || (wantsSirin && terms.length === 0);
    const ranking = groups.filter(({ sirin }) => !sirinOnly || sirin).flatMap(({ sirin, cards }) => cards.map((entry) => {
      const weights = terms.map((term) => matches(entry.title, term) ? 3 : Number(matches(entry.body, term)));
      return { card: entry.card, sirin, covered: weights.filter(Boolean).length,
        strong: weights.includes(3), weight: weights.reduce((sum, value) => sum + value, 0) };
    }));
    const full = ranking.filter((entry) => entry.covered === terms.length);
    const close = ranking.filter((entry) => entry.strong && entry.covered > 0);
    const bestCoverage = Math.max(0, ...close.map((entry) => entry.covered));
    const results = full.length ? full : close.filter((entry) => entry.covered === bestCoverage);
    const relevance = new Map(results.map((entry) => [entry.card, entry.weight]));

    for (const { group, jump, cards } of groups) {
      for (const { card } of cards) card.hidden = !relevance.has(card);
      group.hidden = cards.every(({ card }) => card.hidden);
      jump.hidden = group.hidden;
      const ordered = [...cards].sort((a, b) => (relevance.get(b.card) ?? -1) - (relevance.get(a.card) ?? -1));
      group.querySelector(".dreams-grid").append(...ordered.map(({ card }) => card));
    }
    navigation.hidden = results.length === 0;
    status.hidden = !searching && !sirinSources.checked;
    clear.hidden = !input.value && !sirinSources.checked;
    broaden.hidden = !sirinSources.checked || results.length > 0;
    if (!results.length) {
      status.textContent = sirinSources.checked ? status.dataset.emptySirin : status.dataset.empty;
    } else {
      const total = status.dataset.count.replace("{count}", count.format(results.length));
      const related = !full.length || (wantsSirin && !results.some((entry) => entry.sirin));
      status.textContent = related ? `${status.dataset.related} · ${total}` : total;
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    filter();
  });
  input.addEventListener("input", filter);
  allSources.addEventListener("change", filter);
  sirinSources.addEventListener("change", filter);
  broaden.addEventListener("click", () => {
    allSources.checked = true;
    filter();
    input.focus();
  });
  for (const button of form.querySelectorAll(".dreams-example-query")) {
    button.addEventListener("click", () => {
      input.value = button.textContent;
      (button.dataset.scope === "sirin" ? sirinSources : allSources).checked = true;
      filter();
    });
  }
  form.addEventListener("reset", (event) => {
    event.preventDefault();
    input.value = "";
    allSources.checked = true;
    filter();
    input.focus();
  });
  window.addEventListener("hashchange", () => {
    const item = document.getElementById(location.hash.slice(1));
    if (item?.hidden && root.contains(item)) {
      input.value = "";
      allSources.checked = true;
      filter();
    }
  });

  form.hidden = false;
  filter();
})();
