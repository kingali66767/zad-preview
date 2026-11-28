"use strict";

(() => {
  const groups = [...document.querySelectorAll("[data-dhikr-counters]")];
  if (!groups.length) return;

  const root = new URL("../", document.currentScript.src).pathname;
  const prefix = `zad:adhkar:v1:${root}:`;
  const numbers = new Intl.NumberFormat(document.documentElement.lang);
  const counters = new Map();
  let storage;

  function showStorageWarning() {
    storage = null;
    for (const group of groups) group.querySelector("[data-count-warning]").hidden = false;
  }

  try {
    storage = window.localStorage;
  } catch {
    showStorageWarning();
  }

  function readCount(counter) {
    if (!storage) return counter.count;
    try {
      const saved = storage.getItem(counter.key);
      if (saved === null || !/^\d+$/.test(saved)) return 0;
      const count = Number(saved);
      return Number.isSafeInteger(count) ? Math.min(count, counter.target) : 0;
    } catch {
      showStorageWarning();
      return counter.count;
    }
  }

  function showCount(counter, count) {
    counter.count = count;
    const complete = count === counter.target;
    const message = counter.format
      .replace("{count}", numbers.format(count))
      .replace("{target}", numbers.format(counter.target));
    if (counter.progress.textContent !== message) counter.progress.textContent = message;
    counter.meter.value = count;
    counter.complete.hidden = !complete;
    counter.increment.setAttribute("aria-disabled", String(complete));
    counter.reset.setAttribute("aria-disabled", String(count === 0));
  }

  function update(counter, reset) {
    const previous = readCount(counter);
    const count = reset ? 0 : Math.min(previous + 1, counter.target);
    if (storage && count !== previous) {
      try {
        if (reset) storage.removeItem(counter.key);
        else storage.setItem(counter.key, String(count));
      } catch {
        showStorageWarning();
      }
    }
    showCount(counter, count);
  }

  for (const group of groups) {
    for (const track of group.querySelectorAll("[data-dhikr-counter]")) {
      const { category, dhikrCounter, target, progressFormat } = track.dataset;
      const key = `${prefix}${category}:${dhikrCounter}`;
      const counter = {
        key,
        target: Number(target),
        format: progressFormat,
        progress: track.querySelector("[data-count-progress]"),
        meter: track.querySelector("progress"),
        complete: track.querySelector("[data-count-complete]"),
        increment: track.querySelector("[data-count-increment]"),
        reset: track.querySelector("[data-count-reset]"),
        count: 0,
      };
      counters.set(key, counter);
      showCount(counter, readCount(counter));
      counter.increment.addEventListener("click", () => update(counter, false));
      counter.reset.addEventListener("click", () => update(counter, true));
    }
    group.hidden = false;
  }

  function refresh() {
    for (const counter of counters.values()) showCount(counter, readCount(counter));
  }

  window.addEventListener("storage", (event) => {
    if (!storage || event.storageArea !== storage) return;
    if (event.key === null) {
      refresh();
      return;
    }
    const counter = counters.get(event.key);
    if (counter) showCount(counter, readCount(counter));
  });
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) refresh();
  });
})();
