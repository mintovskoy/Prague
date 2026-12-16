/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this file,
 * You can obtain one at http://mozilla.org/MPL/2.0/. */

// Pure labels, icon paths and numeric routines excerpted from Prague's
// stage-dock/widgets/Prague.jsx. No browser data, stores, prefs or privileged APIs.
export const captions = {
  en: {
    notes: "Scratchpad", calc: "Calculator", units: "Unit converter", progress: "Time progress",
    clear: "Clear", write: "Jot something down…", ephemeral: "Cleared on reload or close",
    expression: "Expression", result: "Result", swap: "Swap units", value: "Value",
    period: "Period", day: "Day", month: "Month", year: "Year", passed: "Elapsed",
    tone: "Palette", mint: "Mint", mono: "Graphite", sky: "Sky", sand: "Sand",
    curves: "Corners", square: "Square", soft: "Soft", round: "Round",
    columns: "Max. columns", auto: "Auto", style: "Card appearance",
    off: "Widgets are off. Switch them on to restore your selection.",
    choose: "Pick a widget to see it on the page.",
    today: "Today", clock: "Clock", here: "Local time", week: "Week",
    prev: "Previous week", next: "Next week", back: "Back to today",
    focus: "Focus", done: "Time is up", go: "Start", resume: "Resume",
    pause: "Pause", restart: "Reset timer", min: "min", duration: "Duration",
    workspace: "New tab", widgets: "Prague widgets", position: "Position",
    above: "Above search", below: "Below search", hour12: "12-hour clock",
    spacing: "Spacing", compact: "Compact", regular: "Balanced", airy: "Spacious",
    search: "Search bar", logo: "Prague logo", reset: "Reset layout",
    left: "Move earlier", right: "Move later", wide: "Wide search bar",
    clockZone: "Time zone", alternate: "Shown in additional widgets",
    legacy: "Use classic clock and focus widgets", other: "Additional widgets", time: "Time", custom: "Layout",
  },
  ru: {
    notes: "Черновик", calc: "Калькулятор", units: "Конвертер", progress: "Ход времени",
    clear: "Очистить", write: "Запишите мысль…", ephemeral: "До обновления или закрытия вкладки",
    expression: "Выражение", result: "Результат", swap: "Поменять единицы местами", value: "Число",
    period: "Период", day: "День", month: "Месяц", year: "Год", passed: "Прошло",
    tone: "Палитра", mint: "Мята", mono: "Графит", sky: "Небо", sand: "Песок",
    curves: "Углы", square: "Прямые", soft: "Мягкие", round: "Круглые",
    columns: "Макс. столбцов", auto: "Авто", style: "Вид карточек",
    off: "Виджеты скрыты. Включите их, чтобы вернуть свой набор.",
    choose: "Включите нужные виджеты, чтобы они появились на странице.",
    today: "Сегодня", clock: "Часы", here: "Местное время", week: "Неделя",
    prev: "Предыдущая неделя", next: "Следующая неделя", back: "К сегодняшнему дню",
    focus: "Фокус", done: "Время вышло", go: "Начать", resume: "Продолжить",
    pause: "Пауза", restart: "Сбросить таймер", min: "мин", duration: "Длительность",
    workspace: "Новая вкладка", widgets: "Виджеты Prague", position: "Расположение",
    above: "Над поиском", below: "Под поиском", hour12: "12-часовой формат",
    spacing: "Интервалы", compact: "Плотные", regular: "Обычные", airy: "Широкие",
    search: "Строка поиска", logo: "Логотип Prague", reset: "Сбросить раскладку",
    left: "Переместить на позицию раньше", right: "Переместить на позицию позже", wide: "Широкий поиск",
    clockZone: "Часовой пояс", alternate: "Показан в дополнительных виджетах",
    legacy: "Классические часы и таймер", other: "Другие виджеты", time: "Время", custom: "Раскладка",
  },
};
export const locations = [
  ["local", "", ""],
  ["Europe/Prague", "Прага", "Prague"],
  ["Europe/Moscow", "Москва", "Moscow"],
  ["Asia/Almaty", "Алматы", "Almaty"],
  ["Asia/Yekaterinburg", "Екатеринбург", "Yekaterinburg"],
  ["Europe/London", "Лондон", "London"],
  ["America/New_York", "Нью-Йорк", "New York"],
  ["Asia/Tokyo", "Токио", "Tokyo"],
];
export const cards = { c: "clock", w: "week", f: "focus", n: "notes", a: "calc", u: "units", p: "progress" };
export const icons = {
  notes: "M5 3h14v12l-6 6H5ZM9 8h6M9 12h4M13 21v-6h6",
  calc: "M5 3h14v18H5ZM8 7h8M8 12h.1m4 0h.1m4 0h.1M8 16h.1m4 0h.1m4 0h.1",
  units: "M3 15L15 3l6 6L9 21ZM7 11l2 2m1-5 3 3m0-6 2 2",
  progress: "M4 12a8 8 0 1 0 8-8M12 4v8h8M4 8h.1M7 5h.1",
  trash: "M4 6h16M6 6l1 14h10l1-14M9 6V3h6v3M10 10v6m4-6v6",
  down: "M6 9l6 6 6-6", check: "M5 12l4 4L19 6",
  swap: "M3 8h17l-4-4M21 16H4l4 4",
  prev: "M14 6l-6 6 6 6", next: "M10 6l6 6-6 6",
  reset: "M4 10a8 8 0 1 1 1.5 7M4 4v6h6",
  play: "M7 4l12 8-12 8Z", pause: "M8 5v14M16 5v14",
  focus: "M9 2h6M12 6v-4m-8 12a8 8 0 1 0 16 0 8 8 0 1 0-16 0M12 14l3-3",
  clock: "M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0M12 7v5l3 2",
  week: "M4 7q0-2 2-2h12q2 0 2 2v12q0 2-2 2H6q-2 0-2-2ZM8 3v4m8-4v4M4 10h16",
};
export const minutes = [5, 10, 15, 25, 45, 60];
export function calculate(input) {
  if (input.length > 96) {
    return null;
  }
  const src = input.replaceAll(",", ".").replaceAll("×", "*").replaceAll("÷", "/").replaceAll("−", "-");
  let i = 0;
  const peek = () => {
    while (src[i] === " ") {
      i++;
    }
    return src[i];
  };
  function atom() {
    const first = peek();
    if (first === "-" || first === "+") {
      i++;
      return (first === "-" ? -1 : 1) * atom();
    }
    if (first === "(") {
      i++;
      const value = sum();
      if (peek() !== ")") {
        return NaN;
      }
      i++;
      return value;
    }
    const number = /^(?:\d+(?:\.\d*)?|\.\d+)/.exec(src.slice(i));
    if (!number) {
      return NaN;
    }
    i += number[0].length;
    return Number(number[0]);
  }
  function product() {
    let value = atom();
    while (peek() === "*" || peek() === "/") {
      const op = src[i++];
      const next = atom();
      value = op === "*" ? value * next : value / next;
    }
    return value;
  }
  function sum() {
    let value = product();
    while (peek() === "+" || peek() === "-") {
      const op = src[i++];
      value += (op === "+" ? 1 : -1) * product();
    }
    return value;
  }
  const result = sum();
  return peek() === undefined && Number.isFinite(result) ? result : null;
}
export const numberOf = (value, lang) => {
  if (value === null || !Number.isFinite(value)) {
    return "—";
  }
  const magnitude = Math.abs(value);
  return (value || 0).toLocaleString(lang === "ru" ? "ru-RU" : "en-US", {
    notation: magnitude >= 1e11 || (magnitude && magnitude < 1e-7) ? "scientific" : "standard",
    maximumSignificantDigits: 10,
  });
};
export const units = [
  [["км", "км/ч", "кг", "см", "ГиБ", "°C", "л"], ["ми", "м/с", "фунт", "дюйм", "МиБ", "°F", "гал (США)"]],
  [["km", "km/h", "kg", "cm", "GiB", "°C", "L"], ["mi", "m/s", "lb", "in", "MiB", "°F", "US gal"]],
];
export const factors = [1 / 1.609344, 1 / 3.6, 1 / .45359237, 1 / 2.54, 1024, 1.8, 1 / 3.785411784];

// Only these native labels are needed to update the live UI after a click.
export const liveLabels = {
  "en": {
    "focus": "Focus",
    "done": "Time is up",
    "go": "Start",
    "resume": "Resume",
    "pause": "Pause",
    "value": "Value"
  },
  "ru": {
    "focus": "Фокус",
    "done": "Время вышло",
    "go": "Начать",
    "resume": "Продолжить",
    "pause": "Пауза",
    "value": "Число"
  }
}

export const pad = value => String(value).padStart(2, '0')
export const dateFmt = (date, lang, options) => date.toLocaleDateString(lang === 'ru' ? 'ru-RU' : 'en-GB', options)

export function weekFor(now, offset = 0) {
  const start = new Date(now)
  const current = (start.getDay() + 6) % 7
  start.setHours(12, 0, 0, 0)
  start.setDate(start.getDate() - current + 7 * offset)
  const days = Array.from({ length: 7 }, (_, i) => {
    const date = new Date(start)
    date.setDate(start.getDate() + i)
    return date
  })
  return { current, days, month: offset ? days[3] : new Date(now) }
}

export function convert(value, unit, reverse) {
  const input = /^[+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)$/.test(value) ? Number(value.replace(',', '.')) : NaN
  const offset = unit === 5 ? 32 : 0
  return reverse ? (input - offset) / factors[unit] : input * factors[unit] + offset
}

export function elapsed(now, period) {
  const date = new Date(now)
  const year = date.getFullYear()
  const month = period === 'year' ? 0 : date.getMonth()
  const day = period === 'day' ? date.getDate() : 1
  const start = new Date(year, month, day).getTime()
  const end = new Date(year + Number(period === 'year'), month + Number(period === 'month'), day + Number(period === 'day')).getTime()
  return Math.max(0, Math.min(1, (now - start) / (end - start)))
}
