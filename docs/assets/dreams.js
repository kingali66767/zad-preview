"use strict";

(() => {
  const root = document.querySelector("#dreams");
  if (!root) return;

  const form = root.querySelector(".dreams-search");
  const input = form.querySelector('input[type="search"]');
  const clear = form.querySelector('button[type="reset"]');
  const status = form.querySelector(".dreams-status");
  const navigation = root.querySelector(".dreams-jump");
  const count = new Intl.NumberFormat(document.documentElement.lang === "ar" ? "ar-SA" : document.documentElement.lang);

  function words(text) {
    return text.normalize("NFKD").toLowerCase().replace(/[\p{M}ـ\u200c\u200d]/gu, "")
      .replace(/ٱ/g, "ا").replace(/[ىی]/g, "ي").replace(/ک/g, "ك").replace(/ة/g, "ه")
      .replace(/[^\p{L}\p{N}]+/gu, " ").trim().split(/\s+/).filter(Boolean)
      .map((word) => word.replace(/^[وف]?[بكل]?ال(?=[\p{Script=Arabic}]{2,}$)/u, ""));
  }

  const common = new Set(words("أنا حلمت رأيت شفت حلم رؤيا في من ما ماذا معنى هو هي هل كيف وش أو i saw dream dreamed about what how does mean a an the of in et le la les de du un une rêve خواب میں نے کا کی کے اور"));
  const groups = Array.from(root.querySelectorAll(".dreams-group"), (group) => ({
    group,
    jump: navigation.querySelector(`a[href="#${group.id}"]`),
    cards: Array.from(group.querySelectorAll(".dreams-card"), (card) => ({
      card,
      index: words([card.querySelector("h3").textContent, card.dataset.keywords,
        ...Array.from(card.querySelectorAll(":scope > p"), (p) => p.textContent)].join(" ")),
    })),
  }));

  function filter() {
    const query = words(input.value.replace(/^梦[见到]/, ""));
    const specific = query.filter((word) => !common.has(word));
    const terms = specific.length ? specific : query;
    let shown = 0;
    for (const { group, jump, cards } of groups) {
      let groupCount = 0;
      for (const { card, index } of cards) {
        const matches = terms.every((term) => index.some((word) => word.includes(term)
          || (/^ب[\p{Script=Arabic}]{3,}$/u.test(term) && word.includes(term.slice(1)))));
        card.hidden = !matches;
        groupCount += Number(matches);
      }
      group.hidden = groupCount === 0;
      jump.hidden = group.hidden;
      shown += groupCount;
    }
    navigation.hidden = shown === 0;
    status.hidden = query.length === 0;
    clear.hidden = !input.value;
    status.textContent = !query.length ? "" : shown
      ? status.dataset.count.replace("{count}", count.format(shown)) : status.dataset.empty;
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    filter();
  });
  input.addEventListener("input", filter);
  form.addEventListener("reset", (event) => {
    event.preventDefault();
    input.value = "";
    filter();
    input.focus();
  });
  window.addEventListener("hashchange", () => {
    const item = document.getElementById(location.hash.slice(1));
    if (item?.hidden && root.contains(item)) {
      input.value = "";
      filter();
    }
  });

  form.hidden = false;
  filter();
})();
