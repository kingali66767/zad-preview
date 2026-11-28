"use strict";

(() => {
  const timeZone = "Asia/Riyadh";
  const locale = typeof zadServiceLocale === "string" ? zadServiceLocale : "ar";
  const method = 4;
  const school = 0;
  const cityKey = "zad-prayer-city-v1";
  const minuteMs = 60_000;
  const dayMs = 24 * 60 * minuteMs;
  const prayers = [
    ["Fajr", "الفجر"], ["Dhuhr", "الظهر"], ["Asr", "العصر"],
    ["Maghrib", "المغرب"], ["Isha", "العشاء"]
  ];
  const saudiClockFormat = new Intl.DateTimeFormat("en-GB", {
    timeZone, calendar: "gregory", numberingSystem: "latn",
    day: "2-digit", month: "2-digit", year: "numeric",
    hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23"
  });
  const displayDateFormat = new Intl.DateTimeFormat(locale, {
    timeZone, calendar: "gregory", dateStyle: "full"
  });

  function prayerMessage(key, fallback) {
    return typeof zadServiceText === "function" ? zadServiceText("prayer", key, fallback) : fallback;
  }

  function saudiClock(date = new Date()) {
    const parts = Object.fromEntries(saudiClockFormat.formatToParts(date).map(({type, value}) => [type, value]));
    const midnight = Date.UTC(Number(parts.year), Number(parts.month) - 1, Number(parts.day));
    // UTC arithmetic on the Saudi wall clock keeps the device's zone and DST out of the countdown.
    const wallTime = midnight + ((Number(parts.hour) * 60 + Number(parts.minute)) * 60 +
      Number(parts.second)) * 1000 + date.getUTCMilliseconds();
    const tomorrow = new Date(midnight + dayMs);
    return {
      date, midnight, wallTime,
      today: [parts.day, parts.month, parts.year].join("-"),
      tomorrow: [tomorrow.getUTCDate(), tomorrow.getUTCMonth() + 1, tomorrow.getUTCFullYear()]
        .map(value => String(value).padStart(2, "0")).join("-")
    };
  }

  function matchesRequest(data, latitude, longitude, date) {
    const meta = data?.meta;
    return data?.date?.gregorian?.date === date &&
      meta?.timezone === timeZone &&
      meta.method?.id === method &&
      meta.school === "STANDARD" &&
      Number.isFinite(meta.latitude) && Math.abs(meta.latitude - latitude) <= 0.001 &&
      Number.isFinite(meta.longitude) && Math.abs(meta.longitude - longitude) <= 0.001;
  }

  function verifiedTimings(timings) {
    let previousMinutes = -1;
    return prayers.map(([key, label]) => {
      const rawTime = timings?.[key];
      const value = typeof rawTime === "string" &&
        rawTime.trim().match(/^((?:[01]\d|2[0-3]):[0-5]\d)(?: \([A-Za-z0-9+:-]{1,12}\))?$/)?.[1];
      if (!value) throw new Error("Missing or invalid prayer time");
      const minutes = Number(value.slice(0, 2)) * 60 + Number(value.slice(3));
      if (minutes <= previousMinutes) throw new Error("Prayer times are out of order");
      previousMinutes = minutes;
      return {name: prayerMessage(key, label), value, minutes};
    });
  }

  function prayerRows(timings, compact) {
    return timings.map(({name, value}) => {
      const row = document.createElement(compact ? "li" : "div");
      const label = document.createElement("span");
      const time = document.createElement(compact ? "time" : "strong");
      label.textContent = name;
      time.textContent = value;
      time.dir = "ltr";
      if (compact) time.dateTime = value;
      row.append(label, time);
      return row;
    });
  }

  async function requestTimings(city, date, controller) {
    const {latitude, longitude} = city;
    const params = new URLSearchParams({latitude, longitude, method, school, timezonestring: timeZone});
    const timeout = setTimeout(() => controller.abort(), 9000);
    try {
      const response = await fetch("https://api.aladhan.com/v1/timings/" + date + "?" + params, {
        signal: controller.signal
      });
      if (!response.ok) throw new Error("Prayer API request failed");
      const {code, data} = await response.json();
      if (controller.signal.aborted || code !== 200 || !matchesRequest(data, latitude, longitude, date)) {
        throw new Error("Prayer response does not match the selected city and date");
      }
      return verifiedTimings(data.timings);
    } finally {
      clearTimeout(timeout);
    }
  }

  function initializeNextPrayer(widget) {
    const panel = widget.querySelector("[data-next-prayer]");
    if (!panel) return;
    const heading = panel.querySelector("[data-next-prayer-heading]");
    const values = panel.querySelector("[data-next-prayer-values]");
    const name = panel.querySelector("[data-next-prayer-name]");
    const time = panel.querySelector("[data-next-prayer-time]");
    const day = panel.querySelector("[data-next-prayer-day]");
    const until = panel.querySelector("[data-next-prayer-until]");
    const countdown = panel.querySelector("[data-next-prayer-countdown]");
    const message = panel.querySelector("[data-next-prayer-message]");
    heading.textContent = prayerMessage("next", "الصلاة القادمة");
    day.textContent = prayerMessage("tomorrow", "غدًا");
    until.textContent = prayerMessage("until", "الوقت المتبقي");

    function clearValues() {
      if (values.hidden) return;
      values.hidden = true;
      for (const node of [name, time, countdown]) node.textContent = "";
      time.removeAttribute("datetime");
    }

    return {
      hide() {
        if (panel.hidden) return;
        panel.hidden = true;
        clearValues();
        message.textContent = "";
      },
      showMessage(failed) {
        panel.hidden = false;
        clearValues();
        const text = failed ? prayerMessage("nextUnavailable", "تعذر التحقق من موعد الفجر غدًا.") :
          prayerMessage("nextLoading", "جارٍ تحميل مواقيت الغد…");
        if (message.textContent !== text) message.textContent = text;
      },
      show(prayer, remaining, tomorrow) {
        panel.hidden = false;
        values.hidden = false;
        if (message.textContent) message.textContent = "";
        if (name.textContent !== prayer.name) name.textContent = prayer.name;
        if (time.dateTime !== prayer.value) {
          time.dateTime = prayer.value;
          time.textContent = prayer.value;
        }
        day.hidden = !tomorrow;
        const seconds = Math.ceil(remaining / 1000);
        const text = [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, seconds % 60]
          .map(value => String(value).padStart(2, "0")).join(":");
        if (countdown.textContent !== text) countdown.textContent = text;
      }
    };
  }

  function searchableCityName(name) {
    return name.normalize("NFKD").replace(/\p{M}|ـ/gu, "")
      .replace(/[أإآٱ]/g, "ا").replace(/[ىيی]/g, "ي").replace(/[ةہ]/g, "ه").replace(/ک/g, "ك")
      .replace(/[’‘'`]/g, "").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
  }

  function setupCityDirectory(widget, select) {
    const search = widget.querySelector("[data-city-search]");
    const input = search.querySelector("input");
    const feedback = search.querySelector("small");
    const regions = {
      "02": ["الباحة", "Al Bahah"], "05": ["المدينة المنورة", "Medina"],
      "06": ["الشرقية", "Eastern Province"], "08": ["القصيم", "Al Qassim"],
      "10": ["الرياض", "Riyadh"], "11": ["عسير", "Asir"],
      "13": ["حائل", "Hail"], "14": ["مكة المكرمة", "Mecca"],
      "15": ["الحدود الشمالية", "Northern Borders"], "16": ["نجران", "Najran"],
      "17": ["جازان", "Jazan"], "19": ["تبوك", "Tabuk"], "20": ["الجوف", "Al Jawf"]
    };
    const featured = {
      riyadh: ["10", "الرياض", "ریاض", "利雅得", "Riyad"],
      mecca: ["14", "مكة", "مكة المكرمة", "مکہ", "麦加", "Makkah", "La Mecque"],
      medina: ["05", "المدينة", "المدينة المنورة", "مدینہ", "麦地那", "Madinah", "Médine"],
      jeddah: ["14", "جدة", "吉达", "Djeddah"],
      dammam: ["06", "الدمام", "دمام", "达曼"],
      khobar: ["06", "الخبر", "胡拜尔", "Al Khobar"],
      taif: ["14", "الطائف", "طائف", "塔伊夫"],
      buraydah: ["08", "بريدة", "布赖代"],
      hail: ["13", "حائل", "哈伊勒"],
      tabuk: ["19", "تبوك", "塔布克", "Tabouk"],
      abha: ["11", "أبها", "艾卜哈"],
      jazan: ["17", "جازان", "吉赞"],
      najran: ["16", "نجران", "纳季兰"],
      albaha: ["02", "الباحة", "巴哈", "Al Bahah"],
      sakaka: ["20", "سكاكا", "塞卡卡"],
      arar: ["15", "عرعر", "阿拉尔"],
      hofuf: ["06", "الهفوف", "胡富夫", "Al Hofuf", "Al Hufuf"]
    };
    const exactLabels = {
      ar: ["مطابقة تامة", "أكثر من مكان يحمل الاسم نفسه. اختر المكان بحسب المنطقة أو الإحداثيات."],
      en: ["Exact match", "Several places have this name. Choose by region or coordinates."],
      fr: ["Correspondance exacte", "Plusieurs lieux portent ce nom. Choisissez selon la région ou les coordonnées."],
      ur: ["درست مماثلت", "اس نام کے کئی مقامات ہیں۔ علاقہ یا جغرافیائی نقاط دیکھ کر منتخب کریں۔"],
      zh: ["完全匹配", "有多个同名地点，请按地区或坐标选择。"]
    };
    const [exactLabel, multipleExactLabel] = exactLabels[locale] || exactLabels.ar;
    const keys = names => [...new Set(names.map(searchableCityName).filter(Boolean))];
    const makeEntry = (option, aliases, areas) => {
      const names = keys(aliases);
      const areaNames = keys(areas);
      return {
        option, names, areaNames,
        nameWords: [...new Set(names.flatMap(name => name.split(" ")))]
      };
    };
    const entries = [...select.options].map(option => {
      const [region, ...aliases] = featured[option.value] || [];
      return makeEntry(option, [option.textContent, option.value, ...aliases], regions[region] || []);
    });
    if (typeof zadSaudiPlaces !== "undefined") {
      for (const [id, latin, arabic, chinese, latitude, longitude, region] of zadSaudiPlaces) {
        const name = (locale === "ar" || locale === "ur") && arabic ? arabic :
          locale === "zh" && chinese ? chinese : latin;
        const area = regions[region];
        const areaLabel = area?.[locale === "ar" || locale === "ur" ? 0 : 1];
        const option = new Option(areaLabel ? name + " · " + areaLabel : name, "geo-" + id);
        option.dataset.latitude = latitude;
        option.dataset.longitude = longitude;
        entries.push(makeEntry(option, [name, latin, arabic, chinese], area || []));
      }
      search.hidden = false;
    }
    const labelCounts = new Map();
    for (const {option} of entries) {
      const label = searchableCityName(option.textContent);
      labelCounts.set(label, (labelCounts.get(label) || 0) + 1);
    }
    for (const {option} of entries) {
      if (labelCounts.get(searchableCityName(option.textContent)) > 1) {
        option.textContent += " · \u2066(" + option.dataset.latitude + ", " + option.dataset.longitude + ")\u2069";
      }
    }
    const ids = new Map(entries.map(entry => [entry.option.value, entry.option]));

    function matchRank(entry, query, words) {
      if (!query) return 0;
      if (entry.names.includes(query) || entry.names.some(name =>
        entry.areaNames.some(area => query === name + " " + area || query === area + " " + name))) return 0;
      if (entry.names.some(name => name.startsWith(query))) return 1;
      if (words.every(word => entry.nameWords.some(name => name.startsWith(word)))) return 2;
      if (words.every(word => entry.names.some(name => name.includes(word)))) return 3;
      if (words.every(word => [...entry.names, ...entry.areaNames].some(name => name.includes(word)))) return 4;
      return -1;
    }

    function show(value = select.value) {
      const query = searchableCityName(input.value);
      const words = query.split(" ");
      const groups = [[], [], [], [], []];
      for (const entry of entries) {
        const rank = matchRank(entry, query, words);
        if (rank >= 0) groups[rank].push(entry.option);
      }
      const options = groups.flat();
      const selected = ids.get(value);
      const exact = query ? groups[0] : [];
      if (selected && !options.includes(selected)) options.push(selected);
      select.replaceChildren(...options);
      if (selected) select.value = value;
      const count = groups.reduce((total, group) => total + group.length, 0);
      feedback.textContent = !count ? feedback.dataset.empty :
        exact.length === 1 ? exactLabel + " · " + exact[0].textContent :
        exact.length > 1 ? multipleExactLabel : "";
      return {count, exact, first: options[0]};
    }

    input.addEventListener("input", () => show());
    input.addEventListener("keydown", event => {
      if (event.key !== "Enter" || event.isComposing || event.keyCode === 229) return;
      event.preventDefault();
      if (!searchableCityName(input.value)) return;
      const {count, exact, first} = show();
      if (!count) return;
      const target = exact.length === 1 ? exact[0] : count === 1 ? first : null;
      if (target) {
        select.value = target.value;
        select.dispatchEvent(new Event("change"));
      }
      select.focus();
    });
    show();
    return {ids, show};
  }

  function initializePrayer(widget) {
    const compact = widget.hasAttribute("data-prayer-compact");
    const form = widget.querySelector("form");
    const citySelect = widget.querySelector("[data-prayer-city]");
    const times = widget.querySelector("[data-prayer-times]");
    const status = widget.querySelector("[data-prayer-status]");
    const retry = widget.querySelector("[data-prayer-retry]");
    const cityDirectory = setupCityDirectory(widget, citySelect);
    const cityIds = cityDirectory.ids;
    const nextPrayer = compact ? initializeNextPrayer(widget) : undefined;
    const schedules = new Map();
    let city;
    let displayedSchedule;
    let displayedPhase;

    function restoreCity() {
      try {
        const saved = localStorage.getItem(cityKey);
        if (cityIds.has(saved) && saved !== citySelect.value) {
          cityDirectory.show(saved);
          return true;
        }
      } catch {
        // Prayer times remain available with storage disabled.
      }
      return false;
    }

    function saveCity() {
      if (!cityIds.has(citySelect.value)) return;
      try {
        localStorage.setItem(cityKey, citySelect.value);
      } catch {
        // The current selection still works without persistence.
      }
    }

    function discardSchedule(date) {
      schedules.get(date)?.controller.abort();
      schedules.delete(date);
    }

    function scheduleFor(date) {
      const existing = schedules.get(date);
      if (existing) return existing;
      const entry = {phase: "loading", controller: new AbortController()};
      schedules.set(date, entry);

      function settle(phase, timings) {
        if (schedules.get(date) !== entry) return;
        entry.phase = phase;
        entry.timings = timings;
        refresh();
      }
      requestTimings(city, date, entry.controller).then(
        timings => settle("ready", timings),
        () => settle("failed")
      );
      return entry;
    }

    function displayToday(entry, clock) {
      if (displayedSchedule === entry && displayedPhase === entry.phase) return;
      displayedSchedule = entry;
      displayedPhase = entry.phase;
      times.replaceChildren();
      if (compact) times.hidden = true;

      const cityAndDate = city.name + " · " + displayDateFormat.format(clock.date);
      const caption = compact ? city.name : [
        cityAndDate, prayerMessage("method", "أم القرى"), prayerMessage("school", "العصر وفق حساب الجمهور")
      ].join(" · ");
      if (entry.phase === "loading") {
        status.textContent = prayerMessage("loading", "جارٍ تحميل المواقيت") + " · " + caption;
        times.setAttribute("aria-busy", "true");
      } else if (entry.phase === "ready") {
        times.replaceChildren(...prayerRows(entry.timings, compact));
        times.hidden = false;
        times.removeAttribute("aria-busy");
        status.textContent = caption + " · " + prayerMessage("clock", "بنظام ٢٤ ساعة");
      } else {
        times.removeAttribute("aria-busy");
        const message = (compact && widget.dataset.prayerFailure) ||
          prayerMessage("failed", "تعذر تحميل مواقيت مطابقة للطلب. حاول مجددًا أو راجع التقويم المحلي.");
        status.textContent = message + " · " + caption;
      }
    }

    function displayNext(entry, clock) {
      if (!nextPrayer) return false;
      if (entry.phase !== "ready") {
        nextPrayer.hide();
        return false;
      }
      const elapsed = clock.wallTime - clock.midnight;
      const later = entry.timings.find(prayer => prayer.minutes * minuteMs > elapsed);
      if (later) {
        nextPrayer.show(later, later.minutes * minuteMs - elapsed, false);
        return false;
      }
      const tomorrow = scheduleFor(clock.tomorrow);
      if (tomorrow.phase === "ready") {
        const [fajr] = tomorrow.timings;
        nextPrayer.show(fajr, dayMs + fajr.minutes * minuteMs - elapsed, true);
      } else {
        nextPrayer.showMessage(tomorrow.phase === "failed");
      }
      return tomorrow.phase === "failed";
    }

    function refresh() {
      if (!city) return;
      const clock = saudiClock();
      for (const date of schedules.keys()) {
        if (date !== clock.today && date !== clock.tomorrow) discardSchedule(date);
      }
      const today = scheduleFor(clock.today);
      displayToday(today, clock);
      const nextFailed = displayNext(today, clock);
      if (retry) retry.hidden = today.phase !== "failed" && !nextFailed;
    }

    function loadTimes(force = false) {
      const selected = citySelect.selectedOptions[0];
      const latitude = Number(selected?.dataset.latitude);
      const longitude = Number(selected?.dataset.longitude);
      if (!cityIds.has(selected?.value) || !Number.isFinite(latitude) || !Number.isFinite(longitude)) {
        for (const date of schedules.keys()) discardSchedule(date);
        city = undefined;
        times.replaceChildren();
        times.removeAttribute("aria-busy");
        if (compact) times.hidden = true;
        nextPrayer?.hide();
        if (retry) retry.hidden = true;
        status.textContent = prayerMessage("choose", "اختر مدينة سعودية من القائمة.");
        return;
      }
      if (city?.id !== selected.value) {
        for (const date of schedules.keys()) discardSchedule(date);
        nextPrayer?.hide();
      } else {
        for (const [date, entry] of schedules) {
          if (entry.phase === "failed" || (force && !compact)) discardSchedule(date);
        }
      }
      if (retry && document.activeElement === retry) citySelect.focus();
      city = {id: selected.value, name: selected.textContent, latitude, longitude};
      refresh();
    }

    function watchClock() {
      const period = nextPrayer ? 1000 : minuteMs;
      setTimeout(() => {
        if (!document.hidden) refresh();
        watchClock();
      }, period - Date.now() % period);
    }

    form.addEventListener("submit", event => {
      event.preventDefault();
      loadTimes(true);
    });
    citySelect.addEventListener("change", () => {
      saveCity();
      loadTimes();
    });
    window.addEventListener("pageshow", () => {
      if (restoreCity() && city) loadTimes();
      else refresh();
    });
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden) refresh();
    });
    restoreCity();
    if (compact) loadTimes();
    watchClock();
  }

  for (const widget of document.querySelectorAll("[data-prayer-widget]")) initializePrayer(widget);
})();
