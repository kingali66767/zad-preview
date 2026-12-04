"use strict";

(() => {
  const root = document.querySelector("#dreams");
  if (!root) return;

  const form = root.querySelector(".dreams-search");
  const input = form.querySelector("#dreams-query");
  const clear = form.querySelector('button[type="reset"]');
  const status = form.querySelector(".dreams-status");
  const navigation = root.querySelector(".dreams-jump");
  const allSources = form.querySelector('input[value="all"]');
  const sirinSources = form.querySelector('input[value="sirin"]');
  const broaden = form.querySelector("[data-search-all]");
  const answer = form.querySelector(".dreams-answer");
  const answerHeading = answer.querySelector("h2");
  const answerSubject = answer.querySelector("[data-answer-subject]");
  const answerProvenance = answer.querySelector("[data-answer-provenance]");
  const answerBody = answer.querySelector("[data-answer-body]");
  const answerContext = answer.querySelector("[data-answer-context]");
  const answerOtherSource = answer.querySelector("[data-answer-other-source]");
  const answerReferences = answer.querySelector("[data-answer-references]");
  const answerRead = answer.querySelector("[data-answer-read]");
  const answerNext = answer.querySelector("[data-answer-next]");
  const count = new Intl.NumberFormat(document.documentElement.lang === "ar" ? "ar-SA" : document.documentElement.lang);

  function words(text) {
    return text.normalize("NFKD").toLowerCase().replace(/[\p{M}ـ\u200c\u200d]/gu, "")
      .replace(/ٱ/g, "ا").replace(/[ىی]/g, "ي").replace(/ک/g, "ك").replace(/ة/g, "ه")
      .replace(/[^\p{L}\p{N}]+/gu, " ").trim().split(/\s+/).filter(Boolean)
      .map((word) => word.replace(/^[وف]?[بكل]?ال(?=[\p{Script=Arabic}]{2,}$)/u, ""));
  }

  const common = new Set(words("أنا أن إني أني إنني كنت حلمت رأيت شفت شايف شاهدت حلم رؤيا رؤية المنام النوم فيه في من إلى مع عند ثم ما ماذا معنى تفسير فسر تأويل تعبير قال قاله ورد أقوال عن عنه الذي الإمام هو هي هل كيف وش أو i saw dream dreamed about what how does mean meaning interpretation a an the of in with then je ai jai vu j rêvé reve fait et en le la les de des du d un une خواب میں نے دیکھا دیکھی کا کی کے اور تعبیر"));
  const negation = new Set(words("ما وما لم مو غير بدون not no never pas"));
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
      cues: JSON.parse(card.dataset.answerCues).map(words).filter((cue) => cue.length),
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
    return { terms, query, wantsSirin, searching: query.length > 0 };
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
    const hasDetails = terms.length || wantsSirin || !searching;
    const results = !hasDetails ? [] : full.length ? full : close.filter((entry) => entry.covered === bestCoverage);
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
      status.textContent = !hasDetails ? answer.dataset.promptBody
        : sirinSources.checked ? status.dataset.emptySirin : status.dataset.empty;
    } else {
      const total = status.dataset.count.replace("{count}", count.format(results.length));
      const related = !full.length || (wantsSirin && !results.some((entry) => entry.sirin));
      status.textContent = related ? `${status.dataset.related} · ${total}` : total;
    }
  }

  function followsCue(query, cue) {
    return query.some((_, start) => !negation.has(query[start - 1]) && cue.every((word, offset) => {
      const inputWord = query[start + offset];
      if (!inputWord) return false;
      if (/\p{Script=Han}/u.test(word)) return inputWord === word || (word.length > 1 && inputWord.includes(word));
      return matches([word], inputWord);
    }));
  }

  function pickAnswer({ query, terms, wantsSirin }) {
    const candidates = groups.flatMap(({ group, sirin, cards }) => cards.flatMap((entry) => {
      const cueScore = Math.max(0, ...entry.cues.filter((cue) => followsCue(query, cue)).map((cue) => cue.join("").length));
      const fullTitleMatch = terms.length >= 2 && terms.every((term) => matches(entry.title, term));
      if (!cueScore && (entry.cues.length || !fullTitleMatch)) return [];
      return [{
        card: entry.card, group: group.id, sirin,
        score: cueScore * 3 + Number(fullTitleMatch) + Number(group.id === "dreams-examples"),
      }];
    })).sort((a, b) => b.score - a.score);
    const sirinOnly = sirinSources.checked || wantsSirin;
    const best = candidates[0];
    if (!best) return null;
    return (sirinOnly && candidates.find((entry) => entry.sirin && entry.score === best.score)) || best;
  }

  function focusResult(heading) {
    heading.tabIndex = -1;
    heading.focus({ preventScroll: true });
    heading.scrollIntoView({ block: "start" });
  }

  function showAnswer(shouldFocus) {
    filter();
    const criteria = searchTerms(input.value);
    if (!criteria.terms.length && criteria.wantsSirin) {
      answer.hidden = true;
      if (shouldFocus) focusResult(root.querySelector("#dreams-sirin-title"));
      return;
    }
    const result = criteria.terms.length ? pickAnswer(criteria) : null;
    answer.hidden = false;
    answerSubject.hidden = !result;
    answerProvenance.hidden = !result;
    answerRead.hidden = !result;
    answerReferences.hidden = !result;
    answerContext.hidden = result?.group !== "dreams-examples";
    answerOtherSource.hidden = !result || result.sirin || !(criteria.wantsSirin || sirinSources.checked);
    answerNext.hidden = Boolean(result);
    answerReferences.replaceChildren();

    if (result) {
      const { card } = result;
      const kind = result.group === "dreams-examples" ? "example" : result.sirin ? "report" : "guidance";
      const provenance = card.querySelector(".dreams-provenance");
      answerHeading.textContent = answer.dataset[kind];
      answerSubject.textContent = card.querySelector("h3").textContent;
      answerProvenance.textContent = provenance.textContent;
      answerProvenance.dataset.sourceKind = provenance.dataset.sourceKind;
      answerBody.replaceChildren(...Array.from(card.querySelectorAll(":scope > p:not(.dreams-provenance)"), (p) => p.cloneNode(true)));
      answerReferences.append(...Array.from(card.querySelectorAll(".dreams-sources a"), (link) => link.cloneNode(true)));
      answerRead.href = `#${card.id}`;
    } else {
      const prompt = criteria.terms.length ? "missing" : "prompt";
      answerHeading.textContent = answer.dataset[`${prompt}Title`];
      const explanation = document.createElement("p");
      explanation.textContent = answer.dataset[`${prompt}Body`];
      answerBody.replaceChildren(explanation);
    }
    if (shouldFocus) focusResult(answerHeading);
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    showAnswer(true);
  });
  input.addEventListener("input", () => {
    answer.hidden = true;
    filter();
  });
  for (const scope of [allSources, sirinSources]) {
    scope.addEventListener("change", () => {
      if (answer.hidden) filter();
      else showAnswer(false);
    });
  }
  broaden.addEventListener("click", () => {
    allSources.checked = true;
    showAnswer(true);
  });
  for (const button of form.querySelectorAll(".dreams-example-query")) {
    button.addEventListener("click", () => {
      input.value = button.textContent;
      (button.dataset.scope === "sirin" ? sirinSources : allSources).checked = true;
      showAnswer(true);
    });
  }
  form.addEventListener("reset", (event) => {
    event.preventDefault();
    input.value = "";
    allSources.checked = true;
    answer.hidden = true;
    filter();
    input.focus();
  });
  window.addEventListener("hashchange", () => {
    const item = document.getElementById(location.hash.slice(1));
    if (item?.hidden && root.contains(item)) {
      input.value = "";
      allSources.checked = true;
      answer.hidden = true;
      filter();
    }
  });

  form.hidden = false;
  filter();
})();
