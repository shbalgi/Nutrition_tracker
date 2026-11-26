/* Page behaviour for dashboard, log, dishes, targets, history, and register pages. */
(function () {
  "use strict";

  const TARGET_FIELDS = ["calories_kcal", "carbs_g", "protein_g", "fat_g", "water_ml"];
  const PROFILE_FIELDS = ["sex", "age", "weight_lb", "height_in", "goal", "timezone"];
  const GAUGES = [
    { key: "calories_kcal", label: "Calories", unit: "kcal" },
    { key: "carbs_g", label: "Carbs", unit: "g" },
    { key: "protein_g", label: "Protein", unit: "g" },
    { key: "fat_g", label: "Fat", unit: "g" },
    { key: "water_ml", label: "Water", unit: "ml" },
  ];
  const BASIS_NAMES = { gram: "grams", cup: "cups", piece: "pieces" };
  const ROW_CLASS = "flex flex-wrap items-center justify-between gap-2 rounded border p-2";

  async function request(url, method, body) {
    const options = { method: method, headers: { "Content-Type": "application/json" }, credentials: "same-origin" };
    if (body !== undefined) options.body = JSON.stringify(body);
    try {
      const response = await fetch(url, options);
      const data = await response.json().catch(() => ({}));
      return { ok: response.ok, data: data };
    } catch (_err) {
      return { ok: false, data: { error: "Network error. Please try again.", field: null } };
    }
  }

  function errorMessage(data) {
    return data.error || "Something went wrong. Please try again.";
  }

  function el(tag, attrs, text) {
    const node = document.createElement(tag);
    Object.entries(attrs || {}).forEach(([name, value]) => node.setAttribute(name, value));
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function setPageError(page, message) {
    const box = page.querySelector("[data-form-error]");
    if (box) box.textContent = message || "";
  }

  function clearFormErrors(form) {
    form.querySelectorAll("[data-error-for]").forEach((node) => (node.textContent = ""));
    setPageError(form, "");
  }

  function showFormErrors(form, data) {
    const fieldNode = data.field && form.querySelector(`[data-error-for="${data.field}"]`);
    if (fieldNode) {
      fieldNode.textContent = errorMessage(data);
    } else {
      setPageError(form, errorMessage(data));
    }
  }

  function renderList(list, emptyNote, items) {
    list.replaceChildren(...items);
    emptyNote.hidden = items.length > 0;
  }

  function shiftDate(isoDate, days) {
    const [year, month, day] = isoDate.split("-").map(Number);
    return new Date(Date.UTC(year, month - 1, day + days)).toISOString().slice(0, 10);
  }

  function dishSummary(dish) {
    return `${dish.name} (per ${dish.basis}): ${dish.carbs_per_unit} g carbs, ${dish.protein_per_unit} g protein, ${dish.fat_per_unit} g fat`;
  }

  function buildGauge(item, gauge) {
    const li = el("li", { class: "rounded-lg bg-white p-4 shadow" });
    li.append(el("h2", { class: "mb-2 font-semibold" }, item.label));
    if (gauge.no_target) {
      li.append(el("p", { class: "text-sm" }, `${gauge.consumed} ${item.unit} eaten. No target set.`));
      return li;
    }
    li.append(el("p", { class: "text-sm" }, `${gauge.consumed} of ${gauge.target} ${item.unit} (${gauge.percent}%)`));
    const track = el("div", {
      class: "mt-2 h-3 w-full rounded bg-slate-200",
      role: "progressbar",
      "aria-label": `${item.label} progress`,
      "aria-valuemin": "0",
      "aria-valuemax": String(Math.max(100, gauge.percent)),
      "aria-valuenow": String(gauge.percent),
    });
    const fill = el("div", { class: gauge.over_target ? "h-3 rounded bg-red-500" : "h-3 rounded bg-emerald-600" });
    fill.style.width = `${Math.min(gauge.percent, 100)}%`;
    track.append(fill);
    li.append(track);
    if (gauge.over_target) {
      li.append(el("p", { class: "text-sm text-red-700" }, "Over target"));
    }
    return li;
  }

  async function initDashboard(page) {
    const result = await request("/api/summary/daily", "GET");
    if (!result.ok) {
      setPageError(page, errorMessage(result.data));
      return;
    }
    page.querySelector("[data-summary-date]").textContent = result.data.date;
    page.querySelector("[data-gauges]").replaceChildren(
      ...GAUGES.map((item) => buildGauge(item, result.data.gauges[item.key]))
    );
  }

  async function initLog(page) {
    const dateInput = page.querySelector("[data-date-input]");
    const dishSelect = page.querySelector("[data-dish-select]");
    const basisSelect = page.querySelector("[data-basis-select]");
    const mealList = page.querySelector("[data-meal-list]");
    const mealEmpty = page.querySelector("[data-meal-empty]");
    const waterList = page.querySelector("[data-water-list]");
    const waterEmpty = page.querySelector("[data-water-empty]");
    let currentDate = "";
    let dishes = [];

    function syncBasis() {
      const dish = dishes.find((item) => item.ref === dishSelect.value);
      basisSelect.replaceChildren();
      if (dish) {
        basisSelect.append(el("option", { value: dish.basis }, BASIS_NAMES[dish.basis]));
      }
    }

    function buildItem(text, apiUrl, onEdit) {
      const li = el("li", { class: ROW_CLASS });
      const actions = el("div", { class: "flex gap-2" });
      const edit = el("button", { type: "button", class: "underline" }, "Edit");
      edit.addEventListener("click", onEdit);
      actions.append(edit, el("button", { type: "button", class: "underline text-red-700", "data-api": apiUrl, "data-method": "DELETE" }, "Delete"));
      li.append(el("span", { class: "text-sm" }, text), actions);
      return li;
    }

    function buildMealItem(meal) {
      const summary = `${meal.dish_name}: ${meal.quantity} ${meal.basis}, ${meal.calories_kcal} kcal (carbs ${meal.carbs_g} g, protein ${meal.protein_g} g, fat ${meal.fat_g} g)`;
      return buildItem(summary, `/api/meals/${meal.id}`, () => editMeal(meal));
    }

    function buildWaterItem(entry) {
      return buildItem(`${entry.amount_ml} ml`, `/api/water/${entry.id}`, () => editWater(entry));
    }

    async function editMeal(meal) {
      const answer = window.prompt(`New quantity (${meal.basis}s) for ${meal.dish_name}:`, String(meal.quantity));
      if (answer === null) return;
      const result = await request(`/api/meals/${meal.id}`, "PUT", { quantity: answer.trim() });
      if (!result.ok) {
        window.alert(errorMessage(result.data));
        return;
      }
      refresh();
    }

    async function editWater(entry) {
      const answer = window.prompt("New water amount (ml):", String(entry.amount_ml));
      if (answer === null) return;
      const result = await request(`/api/water/${entry.id}`, "PUT", { amount_ml: answer.trim() });
      if (!result.ok) {
        window.alert(errorMessage(result.data));
        return;
      }
      refresh();
    }

    async function refresh() {
      if (!currentDate) return;
      setPageError(page, "");
      dateInput.value = currentDate;
      page.querySelectorAll("[data-date-field]").forEach((field) => (field.value = currentDate));
      syncBasis();
      const [meals, water] = await Promise.all([
        request(`/api/meals?date=${currentDate}`, "GET"),
        request(`/api/water?date=${currentDate}`, "GET"),
      ]);
      if (!meals.ok || !water.ok) {
        setPageError(page, errorMessage(meals.ok ? water.data : meals.data));
        return;
      }
      renderList(mealList, mealEmpty, meals.data.map(buildMealItem));
      renderList(waterList, waterEmpty, water.data.map(buildWaterItem));
    }

    dishSelect.addEventListener("change", syncBasis);
    page.querySelectorAll("[data-shift-day]").forEach((button) => {
      button.addEventListener("click", () => {
        currentDate = shiftDate(currentDate, Number(button.dataset.shiftDay));
        refresh();
      });
    });
    dateInput.addEventListener("change", () => {
      if (dateInput.value) {
        currentDate = dateInput.value;
        refresh();
      }
    });
    document.addEventListener("app:changed", refresh);

    const [daily, dishResult] = await Promise.all([
      request("/api/summary/daily", "GET"),
      request("/api/dishes", "GET"),
    ]);
    if (!daily.ok || !dishResult.ok) {
      setPageError(page, errorMessage(daily.ok ? dishResult.data : daily.data));
      return;
    }
    currentDate = daily.data.date;
    dishes = dishResult.data;
    dishSelect.replaceChildren(...dishes.map((dish) => el("option", { value: dish.ref }, `${dish.name} (per ${dish.basis})`)));
    refresh();
  }

  async function initDishes(page) {
    const form = page.querySelector("[data-dish-form]");
    const heading = page.querySelector("[data-form-heading]");
    const cancel = page.querySelector("[data-cancel-edit]");
    const customList = page.querySelector("[data-custom-list]");
    const customEmpty = page.querySelector("[data-custom-empty]");
    const starterList = page.querySelector("[data-starter-list]");
    const fieldNames = ["name", "basis", "carbs_per_unit", "protein_per_unit", "fat_per_unit"];

    function resetToCreate() {
      form.reset();
      form.dataset.api = "/api/dishes";
      delete form.dataset.method;
      heading.textContent = "Add a custom dish";
      cancel.hidden = true;
    }

    function startEdit(dish) {
      fieldNames.forEach((name) => (form.elements.namedItem(name).value = dish[name]));
      form.dataset.api = `/api/dishes/${dish.id}`;
      form.dataset.method = "PUT";
      heading.textContent = `Edit ${dish.name}`;
      cancel.hidden = false;
      form.elements.namedItem("name").focus();
    }

    function buildCustomItem(dish) {
      const li = el("li", { class: ROW_CLASS });
      const actions = el("div", { class: "flex gap-2" });
      const edit = el("button", { type: "button", class: "underline" }, "Edit");
      edit.addEventListener("click", () => {
        clearFormErrors(form);
        startEdit(dish);
      });
      actions.append(edit, el("button", { type: "button", class: "underline text-red-700", "data-api": `/api/dishes/${dish.id}`, "data-method": "DELETE" }, "Delete"));
      li.append(el("span", { class: "text-sm" }, dishSummary(dish)), actions);
      return li;
    }

    async function loadDishes() {
      const result = await request("/api/dishes", "GET");
      if (!result.ok) {
        setPageError(page, errorMessage(result.data));
        return;
      }
      const custom = result.data.filter((dish) => dish.source === "custom");
      const starter = result.data.filter((dish) => dish.source === "starter");
      renderList(customList, customEmpty, custom.map(buildCustomItem));
      starterList.replaceChildren(...starter.map((dish) => el("li", { class: "rounded border bg-white p-2 text-sm" }, dishSummary(dish))));
    }

    cancel.addEventListener("click", resetToCreate);
    document.addEventListener("app:changed", () => {
      resetToCreate();
      loadDishes();
    });
    loadDishes();
  }

  async function initTargets(page) {
    const targetForm = page.querySelector('form[data-api="/api/targets"]');
    const profileForm = page.querySelector("[data-profile-form]");
    const sourceNote = page.querySelector("[data-target-source]");
    const warningNote = page.querySelector("[data-target-warning]");
    const recalcButton = page.querySelector('[data-api="/api/targets/recalculate"]');

    async function loadTargets() {
      const result = await request("/api/targets", "GET");
      if (!result.ok) {
        setPageError(page, errorMessage(result.data));
        return;
      }
      TARGET_FIELDS.forEach((name) => (targetForm.elements.namedItem(name).value = result.data[name]));
      sourceNote.textContent = result.data.source === "manual"
        ? "Your targets were edited by hand."
        : "Your targets are calculated from your profile.";
      warningNote.textContent = result.data.low_calorie_warning
        ? "Your calorie target is below 1000 kcal. You can keep it, but check it with a health professional."
        : "";
    }

    async function loadProfile() {
      const result = await request("/api/profile", "GET");
      if (!result.ok) {
        setPageError(profileForm, errorMessage(result.data));
        return;
      }
      PROFILE_FIELDS.forEach((name) => (profileForm.elements.namedItem(name).value = result.data[name]));
    }

    recalcButton.addEventListener("click", async () => {
      const result = await request("/api/targets/recalculate", "POST", {});
      if (!result.ok) {
        window.alert(errorMessage(result.data));
        return;
      }
      loadTargets();
    });

    profileForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearFormErrors(profileForm);
      const result = await request("/api/profile", "PUT", Object.fromEntries(new FormData(profileForm)));
      if (!result.ok) {
        showFormErrors(profileForm, result.data);
        return;
      }
      if (result.data.needs_confirmation && window.confirm("Your targets were edited by hand. Recalculate them from your new profile?")) {
        await request("/api/targets/recalculate", "POST", {});
      }
      loadTargets();
    });

    document.addEventListener("app:changed", loadTargets);
    loadTargets();
    loadProfile();
  }

  function svgEl(tag, attrs) {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs || {}).forEach(([name, value]) => node.setAttribute(name, value));
    return node;
  }

  // Draws shaded lines for several series on shared axes. Null values are skipped, which breaks a line.
  function drawShadedLines(container, series, yMax, dateRange) {
    const W = 600, H = 220, PAD_L = 48, PAD_R = 12, PAD_T = 12, PAD_B = 28;
    const plotW = W - PAD_L - PAD_R, plotH = H - PAD_T - PAD_B, baseY = PAD_T + plotH;
    const count = dateRange.dates;
    const xAt = (i) => PAD_L + (count > 1 ? (i / (count - 1)) * plotW : plotW / 2);
    const yAt = (v) => baseY - (Math.min(v, yMax) / yMax) * plotH;
    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, class: "w-full", role: "img", "aria-label": dateRange.label });

    [0, 0.5, 1].forEach((fraction) => {
      const y = yAt(yMax * fraction);
      svg.append(svgEl("line", { x1: PAD_L, x2: W - PAD_R, y1: y, y2: y, stroke: "#e2e8f0" }));
      const tick = svgEl("text", { x: PAD_L - 6, y: y + 4, "text-anchor": "end", "font-size": 12, fill: "#475569" });
      tick.textContent = String(Math.round(yMax * fraction));
      svg.append(tick);
    });
    [[0, "start", dateRange.start], [count - 1, "end", dateRange.end]].forEach(([i, anchor, text]) => {
      const label = svgEl("text", { x: xAt(i), y: H - 8, "text-anchor": anchor, "font-size": 12, fill: "#475569" });
      label.textContent = text;
      svg.append(label);
    });

    series.forEach(({ values, color }) => {
      let run = [];
      const flush = () => {
        if (run.length === 1) {
          svg.append(svgEl("circle", { cx: run[0][0], cy: run[0][1], r: 3, fill: color }));
        } else if (run.length > 1) {
          const line = run.map(([x, y]) => `${x},${y}`).join(" L ");
          const first = run[0][0], last = run[run.length - 1][0];
          svg.append(svgEl("path", { d: `M ${first},${baseY} L ${line} L ${last},${baseY} Z`, fill: color, "fill-opacity": 0.25 }));
          svg.append(svgEl("path", { d: `M ${line}`, fill: "none", stroke: color, "stroke-width": 2 }));
        }
        run = [];
      };
      values.forEach((value, i) => {
        if (value === null) flush();
        else run.push([xAt(i), yAt(value)]);
      });
      flush();
    });
    container.replaceChildren(svg);
  }

  function initHistory(page) {
    const form = page.querySelector("[data-history-form]");
    const period = form.elements.namedItem("period");
    const endDate = form.elements.namedItem("end_date");
    const range = page.querySelector("[data-history-range]");
    const empty = page.querySelector("[data-history-empty]");
    const charts = page.querySelector("[data-history-charts]");
    let latest = null;

    function legendItem(swatchClass, text) {
      const item = document.createElement("span");
      item.className = "flex items-center gap-1 text-sm font-normal";
      const swatch = document.createElement("span");
      swatch.className = `inline-block h-3 w-3 rounded-sm ${swatchClass}`;
      item.append(swatch, text);
      return item;
    }

    function buildChart({ key, label }, days) {
      const figure = document.createElement("figure");
      figure.className = "rounded-lg bg-white p-4 shadow";
      const caption = document.createElement("figcaption");
      caption.className = "mb-2 flex flex-wrap gap-4 font-semibold";
      const title = document.createElement("span");
      title.textContent = `${label} per day`;
      caption.append(title, legendItem("bg-slate-500", "Target"), legendItem("bg-emerald-600", "Actual"));
      const body = document.createElement("div");
      figure.append(caption, body);

      const target = days.map((day) => day.targets[key]);
      const actual = days.map((day) => day[key]);
      const yMax = Math.max(...target, ...actual.filter((value) => value !== null), 1) * 1.1;
      drawShadedLines(body, [
        { values: target, color: "#64748b" },
        { values: actual, color: "#059669" },
      ], yMax, {
        start: days[0].date,
        end: days[days.length - 1].date,
        dates: days.length,
        label: `${label} per day: target and actual`,
      });
      return figure;
    }

    function renderCharts() {
      if (!latest || latest.empty) return;
      charts.replaceChildren(...GAUGES.map((gauge) => buildChart(gauge, latest.days)));
    }

    async function load() {
      setPageError(page, "");
      const params = new URLSearchParams({ period: period.value });
      if (endDate.value) params.set("end_date", endDate.value);
      const result = await request(`/api/summary/history?${params}`, "GET");
      if (!result.ok) {
        setPageError(page, errorMessage(result.data));
        return;
      }
      latest = result.data;
      endDate.value = latest.end_date;
      range.textContent = `Showing ${latest.start_date} to ${latest.end_date}.`;
      empty.hidden = !latest.empty;
      charts.hidden = latest.empty;
      renderCharts();
    }

    form.addEventListener("change", load);
    load();
  }

  function initRegister(page) {
    const timezone = page.querySelector('input[name="timezone"]');
    timezone.value = Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";
  }

  const page = document.querySelector("[data-page]");
  if (page) {
    const initializers = {
      dashboard: initDashboard,
      log: initLog,
      dishes: initDishes,
      targets: initTargets,
      history: initHistory,
      register: initRegister,
    };
    const init = initializers[page.dataset.page];
    if (init) init(page);
  }
})();
