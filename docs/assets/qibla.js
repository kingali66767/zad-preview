"use strict";

(() => {
  // Kaaba center, WGS84. https://hrcak.srce.hr/file/311124
  const kaabaLatitude = 21.4225;
  const kaabaLongitude = 39.8262;
  const earthRadiusMetres = 6_371_008.8;
  const toRadians = degrees => degrees * Math.PI / 180;
  const translations = {
    ar: {
      heading: "اتجاه القبلة",
      city: city => "اتجاه تقريبي من مركز " + city,
      device: "اتجاه تقريبي من موقع جهازك",
      instructions: "الرسم ثابت. طابق N مع الشمال الحقيقي ثم اتّبع السهم. تُقاس الدرجة مع عقارب الساعة من الشمال الحقيقي.",
      location: "استخدم موقعي", back: "استخدم المدينة المختارة",
      choose: "اختر مدينة لعرض اتجاه القبلة.",
      unclear: "تعذّر تحديد اتجاه موثوق من هذا الموقع.",
      loading: "جارٍ تحديد الموقع…",
      denied: "لم يُمنح إذن الموقع. يمكنك استخدام اتجاه المدينة.",
      unavailable: "تعذّر الوصول إلى موقع الجهاز. يمكنك استخدام اتجاه المدينة.",
      timeout: "استغرق تحديد الموقع وقتًا طويلًا. يمكنك المحاولة مجددًا أو استخدام اتجاه المدينة.",
      directions: ["شمال", "شمال شرقي", "شرق", "جنوب شرقي", "جنوب", "جنوب غربي", "غرب", "شمال غربي"]
    },
    en: {
      heading: "Qibla direction",
      city: city => "Approximate bearing from the center of " + city,
      device: "Approximate bearing from your device location",
      instructions: "The dial is fixed. Align N with true north, then follow the arrow. Degrees are measured clockwise from true north.",
      location: "Use my location", back: "Use selected city",
      choose: "Choose a city to see the Qibla direction.",
      unclear: "A reliable bearing could not be determined for this location.",
      loading: "Finding your location…",
      denied: "Location permission was denied. You can use the city bearing.",
      unavailable: "Your device location is unavailable. You can use the city bearing.",
      timeout: "Finding your location took too long. Try again or use the city bearing.",
      directions: ["North", "Northeast", "East", "Southeast", "South", "Southwest", "West", "Northwest"]
    },
    fr: {
      heading: "Direction de la qibla",
      city: city => "Direction approximative depuis le centre de " + city,
      device: "Direction approximative depuis la position de votre appareil",
      instructions: "Le cadran est fixe. Alignez N sur le nord géographique, puis suivez la flèche. L’angle se mesure dans le sens des aiguilles d’une montre à partir du nord géographique.",
      location: "Utiliser ma position", back: "Utiliser la ville sélectionnée",
      choose: "Choisissez une ville pour afficher la direction de la qibla.",
      unclear: "Impossible de déterminer une direction fiable pour ce lieu.",
      loading: "Recherche de votre position…",
      denied: "L’accès à votre position a été refusé. Vous pouvez utiliser la direction calculée pour la ville.",
      unavailable: "La position de votre appareil est indisponible. Vous pouvez utiliser la direction calculée pour la ville.",
      timeout: "La localisation a pris trop de temps. Réessayez ou utilisez la direction calculée pour la ville.",
      directions: ["Nord", "Nord-est", "Est", "Sud-est", "Sud", "Sud-ouest", "Ouest", "Nord-ouest"]
    },
    ur: {
      heading: "قبلے کی سمت",
      city: city => city + " کے مرکز سے قبلے کی تقریبی سمت",
      device: "آپ کے آلے کے مقام سے تقریبی سمت",
      instructions: "یہ خاکہ اپنی جگہ ثابت ہے۔ N کو حقیقی شمال کے رخ پر رکھیں، پھر تیر کی سمت دیکھیں۔ زاویہ حقیقی شمال سے گھڑی کی سمت میں ناپا جاتا ہے۔",
      location: "میرا مقام استعمال کریں", back: "منتخب شہر استعمال کریں",
      choose: "قبلے کی سمت دیکھنے کے لیے شہر منتخب کریں۔",
      unclear: "اس مقام کے لیے قابل اعتماد سمت معلوم نہیں ہو سکی۔",
      loading: "آپ کا مقام معلوم کیا جا رہا ہے…",
      denied: "مقام تک رسائی کی اجازت نہیں ملی۔ آپ شہر کی سمت استعمال کر سکتے ہیں۔",
      unavailable: "آلے کا مقام دستیاب نہیں ہے۔ آپ شہر کی سمت استعمال کر سکتے ہیں۔",
      timeout: "مقام معلوم کرنے میں زیادہ وقت لگا۔ دوبارہ کوشش کریں یا شہر کی سمت استعمال کریں۔",
      directions: ["شمال", "شمال مشرق", "مشرق", "جنوب مشرق", "جنوب", "جنوب مغرب", "مغرب", "شمال مغرب"]
    },
    zh: {
      heading: "礼拜朝向",
      city: city => "从" + city + "市中心计算的近似朝向",
      device: "根据设备位置计算的近似朝向",
      instructions: "刻度盘是固定的。请将 N 对准真北，再沿箭头方向。角度从真北顺时针测量。",
      location: "使用我的位置", back: "使用所选城市",
      choose: "请选择城市以查看礼拜朝向。",
      unclear: "无法为此位置确定可靠的朝向。",
      loading: "正在确定您的位置…",
      denied: "未获位置权限。您可以使用所选城市的朝向。",
      unavailable: "无法获取设备位置。您可以使用所选城市的朝向。",
      timeout: "定位超时。请重试或使用所选城市的朝向。",
      directions: ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]
    }
  };
  const locale = document.documentElement.lang.toLowerCase().split("-")[0];
  const labels = translations[locale] || translations.ar;
  const formatAngle = new Intl.NumberFormat(locale || "ar", {maximumFractionDigits: 0});

  function validPosition(latitude, longitude) {
    return Number.isFinite(latitude) && Math.abs(latitude) <= 90 &&
      Number.isFinite(longitude) && Math.abs(longitude) <= 180;
  }

  function bearingFromTrueNorth(latitude, longitude, accuracy) {
    const origin = toRadians(latitude);
    const target = toRadians(kaabaLatitude);
    const longitudeDifference = toRadians(kaabaLongitude - longitude);
    const chord = Math.sin((target - origin) / 2) ** 2 +
      Math.cos(origin) * Math.cos(target) * Math.sin(longitudeDifference / 2) ** 2;
    const distanceAngle = 2 * Math.asin(Math.sqrt(Math.min(1, Math.max(0, chord))));
    // The direction is ambiguous at the destination and at its antipode.
    // Also suppress estimates when the device uncertainty overlaps either point.
    const distanceToAmbiguity = Math.min(distanceAngle, Math.PI - distanceAngle) * earthRadiusMetres;
    if (distanceToAmbiguity <= Math.max(25, accuracy)) return null;

    const east = Math.sin(longitudeDifference) * Math.cos(target);
    const north = Math.cos(origin) * Math.sin(target) -
      Math.sin(origin) * Math.cos(target) * Math.cos(longitudeDifference);
    return (Math.atan2(east, north) * 180 / Math.PI + 360) % 360;
  }

  function drawCompass(canvas, bearing) {
    const context = canvas.getContext("2d");
    if (!context) return false;
    const colors = getComputedStyle(canvas);
    const ink = colors.getPropertyValue("--qibla-ink").trim() || "#183f33";
    const muted = colors.getPropertyValue("--qibla-muted").trim() || "#60756a";
    const ring = colors.getPropertyValue("--qibla-ring").trim() || "#92a69a";
    const accent = colors.getPropertyValue("--qibla-accent").trim() || "#0b6c4e";
    context.clearRect(0, 0, canvas.width, canvas.height);
    context.save();
    context.translate(canvas.width / 2, canvas.height / 2);
    context.lineWidth = 2;
    context.strokeStyle = ring;
    context.beginPath();
    context.arc(0, 0, 107, 0, 2 * Math.PI);
    context.stroke();
    for (let angle = 0; angle < 360; angle += 15) {
      const radians = toRadians(angle);
      const outer = 101;
      const inner = angle % 90 === 0 ? 87 : 94;
      const x = Math.sin(radians);
      const y = -Math.cos(radians);
      context.strokeStyle = angle % 90 === 0 ? ink : ring;
      context.beginPath();
      context.moveTo(x * inner, y * inner);
      context.lineTo(x * outer, y * outer);
      context.stroke();
    }
    context.font = "700 16px system-ui";
    context.textAlign = "center";
    context.textBaseline = "middle";
    context.fillStyle = ink;
    context.fillText("N", 0, -75);
    context.fillStyle = muted;
    context.fillText("E", 75, 0);
    context.fillText("S", 0, 75);
    context.fillText("W", -75, 0);
    context.rotate(toRadians(bearing));
    context.fillStyle = accent;
    context.beginPath();
    context.moveTo(0, -58);
    context.lineTo(15, 14);
    context.lineTo(0, 5);
    context.lineTo(-15, 14);
    context.closePath();
    context.fill();
    context.fillStyle = ink;
    context.beginPath();
    context.arc(0, 0, 4, 0, 2 * Math.PI);
    context.fill();
    context.restore();
    return true;
  }

  function initialize(panel) {
    const prayer = panel.closest("[data-prayer-widget]") || document;
    const city = prayer.querySelector("[data-prayer-city]");
    const result = panel.querySelector("[data-qibla-result]");
    const degrees = panel.querySelector("[data-qibla-degrees]");
    const direction = panel.querySelector("[data-qibla-direction]");
    const source = panel.querySelector("[data-qibla-source]");
    const compass = panel.querySelector("[data-qibla-compass]");
    const fallback = panel.querySelector("[data-qibla-fallback]");
    const location = panel.querySelector("[data-qibla-location]");
    const back = panel.querySelector("[data-qibla-city]");
    const status = panel.querySelector("[data-qibla-status]");
    let version = 0;
    let mode = "city";

    panel.querySelector("[data-qibla-heading]").textContent = labels.heading;
    panel.querySelector("[data-qibla-instructions]").textContent = labels.instructions;
    location.textContent = labels.location;
    back.textContent = labels.back;

    function showDirection(latitude, longitude, sourceLabel, accuracy = 0) {
      const bearing = validPosition(latitude, longitude) ? bearingFromTrueNorth(latitude, longitude, accuracy) : null;
      if (bearing === null) {
        result.hidden = true;
        compass.hidden = true;
        for (const node of [degrees, direction, source]) node.textContent = "";
        fallback.textContent = sourceLabel ? labels.unclear : labels.choose;
        fallback.hidden = false;
        return;
      }
      degrees.textContent = formatAngle.format(Math.round(bearing) % 360) + "°";
      direction.textContent = labels.directions[Math.round(bearing / 45) % 8];
      source.textContent = sourceLabel;
      fallback.hidden = true;
      result.hidden = false;
      compass.hidden = !drawCompass(compass, bearing);
    }

    function showCity(message = "") {
      version++;
      mode = "city";
      location.disabled = false;
      back.hidden = true;
      status.textContent = message;
      const option = city?.selectedOptions[0];
      showDirection(Number(option?.dataset.latitude), Number(option?.dataset.longitude),
        option ? labels.city(option.textContent) : "");
    }

    function showPosition() {
      if (!window.isSecureContext || !navigator.geolocation) {
        showCity(labels.unavailable);
        return;
      }
      const attempt = ++version;
      mode = "waiting";
      location.disabled = true;
      back.hidden = false;
      status.textContent = labels.loading;
      try {
        navigator.geolocation.getCurrentPosition(position => {
          if (version !== attempt) return;
          const {latitude, longitude, accuracy} = position.coords;
          if (!validPosition(latitude, longitude) || !Number.isFinite(accuracy) || accuracy < 0) {
            showCity(labels.unavailable);
            return;
          }
          mode = "device";
          location.disabled = false;
          status.textContent = "";
          showDirection(latitude, longitude, labels.device, accuracy);
        }, error => {
          if (version !== attempt) return;
          showCity(error.code === 1 ? labels.denied : error.code === 3 ? labels.timeout : labels.unavailable);
        }, {enableHighAccuracy: false, maximumAge: 0, timeout: 10_000});
      } catch {
        showCity(labels.unavailable);
      }
    }

    city?.addEventListener("change", () => showCity());
    back.addEventListener("click", () => {
      showCity();
      location.focus();
    });
    location.addEventListener("click", showPosition);
    window.addEventListener("pageshow", () => {
      if (mode === "city") showCity(status.textContent);
    });
    showCity();
    panel.hidden = false;
  }

  for (const panel of document.querySelectorAll("[data-qibla]")) initialize(panel);
})();
