"use strict";

(() => {
  const root = document.querySelector("#ramadan-competition");
  if (!root) return;

  const labels = JSON.parse(root.dataset.competitionLabels);
  const number = new Intl.NumberFormat(document.documentElement.lang === "ar" ? "ar-SA" : document.documentElement.lang);
  const format = (key, values) => labels[key].replace(/\{([a-z]+)\}/g, (_, name) => {
    const value = values[name];
    return typeof value === "number" ? number.format(value) : value;
  });
  const find = (selector) => root.querySelector(selector);
  const library = find(".competition-library");
  const bank = new Map(Array.from(library.querySelectorAll("[data-question-id]"), (item) => {
    const source = item.querySelector("a");
    return [item.dataset.questionId, {
      topic: item.dataset.topic,
      correct: Number(item.dataset.correct),
      prompt: item.querySelector("summary").textContent,
      options: Array.from(item.querySelectorAll(".competition-bank-options > li"), (choice) => choice.textContent),
      explanation: item.querySelector(".competition-bank-explanation").textContent,
      source: source.href,
      sourceLabel: source.textContent,
    }];
  }));
  const modes = new Map(Array.from(root.querySelectorAll('input[name="competition-mode"]'), (input) => [input.value, input]));
  const topics = Array.from(modes.keys()).filter((mode) => mode !== "mixed");
  const questionCount = (mode) => Number(modes.get(mode).dataset.count);
  const screens = Array.from(root.querySelectorAll("[data-screen]"));
  const form = find(".competition-form");
  const legend = find(".competition-question-title");
  const options = find(".competition-options");
  const confirm = find("[data-confirm]");
  const next = find("[data-next]");
  const feedback = find(".competition-feedback");
  const feedbackSource = find("[data-source]");
  const progress = find("progress");
  const start = find("[data-start]");
  const review = find(".competition-review");
  const shareField = find(".competition-share-field");
  const shareText = find("#competition-share-text");
  const shareStatus = find("[data-share-status]");
  const storageKey = "zad-ramadan-competition-v1";
  const state = { mode: "mixed", rounds: {}, best: {} };
  let persisted = false;

  function isOption(value) {
    return Number.isInteger(value) && value >= 0 && value < 3;
  }

  function validRound(round, mode) {
    if (!round || !Array.isArray(round.queue) || !Array.isArray(round.answers) || !Number.isInteger(round.cursor)) return false;
    const count = questionCount(mode);
    if (round.queue.length !== count || round.cursor < 0 || round.cursor > count
        || round.answers.length < round.cursor || round.answers.length > Math.min(round.cursor + 1, count)
        || !round.answers.every(isOption)) return false;
    if (!round.queue.every((item) => Array.isArray(item) && item.length === 2 && bank.has(item[0])
        && Array.isArray(item[1]) && item[1].length === 3 && new Set(item[1]).size === 3 && item[1].every(isOption))) return false;
    const ids = round.queue.map(([id]) => id);
    if (new Set(ids).size !== count) return false;
    if (mode === "mixed") {
      return topics.every((topic) => ids.filter((id) => bank.get(id).topic === topic).length === count / topics.length);
    }
    return ids.every((id) => bank.get(id).topic === mode);
  }

  try {
    const saved = JSON.parse(localStorage.getItem(storageKey));
    if (saved) {
      if (modes.has(saved.mode)) state.mode = saved.mode;
      for (const mode of modes.keys()) {
        const round = saved.rounds?.[mode];
        if (validRound(round, mode)) state.rounds[mode] = round;
        const best = saved.best?.[mode];
        if (best?.total === questionCount(mode) && Number.isInteger(best.score) && best.score >= 0 && best.score <= best.total) {
          state.best[mode] = { score: best.score, total: best.total };
        }
      }
      persisted = true;
    }
  } catch {
    // A restricted browser still supports a round during the visit.
  }

  function save() {
    try {
      localStorage.setItem(storageKey, JSON.stringify(state));
      persisted = true;
    } catch {
      persisted = false;
    }
  }

  function shuffled(values) {
    const result = [...values];
    for (let index = result.length - 1; index > 0; index--) {
      const other = Math.floor(Math.random() * (index + 1));
      [result[index], result[other]] = [result[other], result[index]];
    }
    return result;
  }

  function newRound(mode) {
    const available = (topic) => Array.from(bank).filter(([, question]) => question.topic === topic).map(([id]) => id);
    const ids = mode === "mixed"
      ? topics.flatMap((topic) => shuffled(available(topic)).slice(0, questionCount(mode) / topics.length))
      : available(mode);
    const queue = shuffled(ids).map((id) => [id, shuffled([0, 1, 2])]);
    return { queue, answers: [], cursor: 0 };
  }

  function score(round) {
    return round.answers.reduce((total, answer, index) => total + Number(answer === bank.get(round.queue[index][0]).correct), 0);
  }

  function show(view, focus) {
    for (const screen of screens) screen.hidden = screen.dataset.screen !== view;
    focus?.focus();
  }

  function updateSetup() {
    for (const [mode, input] of modes) {
      input.checked = mode === state.mode;
      const card = input.closest(".competition-mode");
      card.querySelector("[data-mode-count]").textContent = format("question_count", { count: questionCount(mode) });
      const best = card.querySelector("[data-best]");
      best.hidden = state.best[mode] === undefined;
      if (!best.hidden) best.textContent = format("best", state.best[mode]);
    }
    const active = state.rounds[state.mode];
    const canResume = active && active.cursor < active.queue.length;
    start.textContent = labels[canResume ? "resume" : active ? "finish" : "start"];
    find("[data-setup-note]").textContent = labels[canResume && persisted ? "resume_note" : "start_note"];
  }

  function displayQuestion(focusFeedback = false) {
    const round = state.rounds[state.mode];
    const [id, order] = round.queue[round.cursor];
    const question = bank.get(id);
    const answer = round.answers[round.cursor];
    const checked = answer !== undefined;
    const total = round.queue.length;
    find("[data-position]").textContent = format("position", { current: round.cursor + 1, total });
    find("[data-score]").textContent = format("score", { score: score(round) });
    progress.max = total;
    progress.value = round.answers.length;
    legend.textContent = question.prompt;
    options.replaceChildren(...order.map((index) => {
      const choice = element("label", null, "competition-choice");
      const input = element("input");
      input.type = "radio";
      input.name = "competition-option";
      input.value = String(index);
      input.checked = checked && index === answer;
      input.disabled = checked;
      if (checked && index === question.correct) choice.dataset.tone = "correct";
      if (checked && index === answer && answer !== question.correct) choice.dataset.tone = "incorrect";
      choice.append(input, element("span", question.options[index]));
      return choice;
    }));
    feedback.hidden = !checked;
    confirm.hidden = checked;
    confirm.disabled = true;
    next.hidden = !checked;
    next.textContent = labels[round.cursor + 1 === total ? "finish" : "next"];
    if (checked) {
      const tone = answer === question.correct ? "correct" : "incorrect";
      feedback.dataset.tone = tone;
      find("[data-feedback-heading]").textContent = labels[tone];
      find("[data-explanation]").textContent = question.explanation;
      feedbackSource.textContent = question.sourceLabel;
      feedbackSource.href = question.source;
    }
    show("play", checked && focusFeedback ? feedback : legend);
  }

  function displayResult() {
    const round = state.rounds[state.mode];
    const total = round.queue.length;
    const points = score(round);
    state.best[state.mode] = { score: Math.max(points, state.best[state.mode]?.score ?? 0), total };
    save();
    find("[data-final-score]").textContent = format("score_total", { score: points, total });
    find("[data-final-best]").textContent = format("best", state.best[state.mode]);
    shareField.hidden = true;
    shareStatus.textContent = "";
    review.open = false;
    find(".competition-review-items").replaceChildren(...round.queue.map(([id], index) => {
      const question = bank.get(id);
      const selected = round.answers[index];
      const article = element("article", null, "competition-review-item");
      const tone = selected === question.correct ? "correct" : "incorrect";
      article.dataset.tone = tone;
      const source = element("a", question.sourceLabel);
      source.href = question.source;
      article.append(element("h3", question.prompt), element("p", labels[tone]),
        element("p", format("your_answer", { answer: question.options[selected] })));
      if (tone === "incorrect") article.append(element("p", format("right_answer", { answer: question.options[question.correct] })));
      article.append(element("p", question.explanation), source);
      return article;
    }));
    show("result", find("#competition-result-title"));
  }

  function begin(force = false) {
    const round = state.rounds[state.mode];
    if (force || !round || round.cursor === round.queue.length) state.rounds[state.mode] = newRound(state.mode);
    save();
    displayQuestion();
  }

  async function shareResult() {
    const round = state.rounds[state.mode];
    const url = new URL(location.pathname, location.origin).href;
    const message = format("share_text", { title: labels.title, mode: labels[state.mode], score: score(round), total: round.queue.length });
    const text = `${message}\n${url}`;
    shareField.hidden = true;
    shareStatus.textContent = "";
    if (typeof navigator.share === "function") {
      try {
        await navigator.share({ text: message, url });
        return;
      } catch (error) {
        if (error.name === "AbortError") return;
      }
    }
    try {
      await navigator.clipboard.writeText(text);
      shareStatus.textContent = labels.share_copied;
    } catch {
      shareField.hidden = false;
      shareText.value = text;
      shareText.focus();
      shareText.select();
      shareStatus.textContent = labels.share_manual;
    }
  }

  for (const [mode, input] of modes) {
    input.addEventListener("change", () => {
      state.mode = mode;
      save();
      updateSetup();
    });
  }
  start.addEventListener("click", () => {
    const active = state.rounds[state.mode];
    if (active && active.cursor === active.queue.length) displayResult();
    else begin();
  });
  find("[data-retry]").addEventListener("click", () => begin(true));
  find("[data-share-result]").addEventListener("click", shareResult);
  for (const trigger of root.querySelectorAll("[data-back]")) {
    trigger.addEventListener("click", () => {
      updateSetup();
      show("setup", find("#competition-setup-title"));
    });
  }
  form.addEventListener("change", () => { confirm.disabled = false; });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const round = state.rounds[state.mode];
    const selected = options.querySelector("input:checked");
    if (!selected || round.answers.length !== round.cursor) return;
    round.answers.push(Number(selected.value));
    save();
    displayQuestion(true);
  });
  next.addEventListener("click", () => {
    const round = state.rounds[state.mode];
    round.cursor += 1;
    if (round.cursor === round.queue.length) displayResult();
    else {
      save();
      displayQuestion();
    }
  });

  updateSetup();
  library.hidden = true;
  show("setup");
})();
