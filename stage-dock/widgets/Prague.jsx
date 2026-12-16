/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this file,
 * You can obtain one at http://mozilla.org/MPL/2.0/. */

import React, { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { actionCreators as ac } from "common/Actions.mjs";
import { WIDGET_REGISTRY, isWidgetEnabled } from "common/WidgetsRegistry.mjs";

// Deliberately no request, permission, history or geolocation dependency.
// The only persisted data is the user's view options and the local timer.
const captions = {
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
const locations = [
  ["local", "", ""],
  ["Europe/Prague", "Прага", "Prague"],
  ["Europe/Moscow", "Москва", "Moscow"],
  ["Asia/Almaty", "Алматы", "Almaty"],
  ["Asia/Yekaterinburg", "Екатеринбург", "Yekaterinburg"],
  ["Europe/London", "Лондон", "London"],
  ["America/New_York", "Нью-Йорк", "New York"],
  ["Asia/Tokyo", "Токио", "Tokyo"],
];
const cards = { c: "clock", w: "week", f: "focus", n: "notes", a: "calc", u: "units", p: "progress" };
const keys = Object.keys(cards).join("");
// Three-card layouts migrate in place, preserving order and appending OFF cards.
const orderOf = prefs => {
  const order = String(prefs["prague.order"] || "").slice(0, keys.length) + keys;
  return [...new Set([...order].filter(key => keys.includes(key)))].join("");
};
const langOf = state => (state.App.locale || "").startsWith("ru") ? "ru" : "en";
const pad = value => String(value).padStart(2, "0");
const dateFmt = (date, lang, options) => date.toLocaleDateString(lang === "ru" ? "ru-RU" : "en-GB", options);
function zoneName(zone, lang) {
  return zone[0] === "local" ? captions[lang].here : zone[lang === "ru" ? 1 : 2];
}

// Existing, explicitly enabled multi-zone / focus widgets are retained. Don't
// show two clocks or timers on profiles upgrading from the old layout.
function delegated(key, prefs) {
  const id = { c: "clocks", f: "focusTimer" }[key];
  if (!id || !prefs["prague.legacy"] || !prefs["widgets.enabled"]) {
    return false;
  }
  const widget = WIDGET_REGISTRY.find(entry => entry.id === id);
  return Boolean(widget && isWidgetEnabled(widget, prefs, true));
}

const icons = {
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
function Icon({ name }) {
  return <svg viewBox="0 0 24 24" width="16" height="16" fill="none" aria-hidden="true"
    stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
    <path d={icons[name]} />
  </svg>;
}
function Action({ icon, label, onClick, disabled, primary = false }) {
  return <button type="button" title={label} aria-label={label} onClick={onClick}
    disabled={disabled} className={"pg-action" + (primary ? " pg-primary" : "")}>
    <Icon name={icon} />
  </button>;
}

// Align timers to wall time. Hidden/prerendered tabs do no periodic work.
function useTime(interval, deadline = 0) {
  const [now, set] = useState(Date.now);
  useEffect(() => {
    let wake;
    const tick = () => {
      window.clearTimeout(wake);
      const value = Date.now();
      set(value);
      if (interval && !document.hidden && (!deadline || deadline > value)) {
        // Use minute boundaries for calendar widgets but align a countdown to
        // its own start; otherwise its first second could last almost two.
        const delay = deadline ? ((deadline - value) % interval || interval) : interval - (value % interval);
        wake = window.setTimeout(tick, delay + 15);
      }
    };
    if (!interval) {
      set(Date.now());
      return undefined;
    }
    tick();
    document.addEventListener("visibilitychange", tick);
    return () => {
      window.clearTimeout(wake);
      document.removeEventListener("visibilitychange", tick);
    };
  }, [interval, deadline]);
  return now;
}

function Clock({ lang, prefs, now }) {
  const zone = locations.find(row => row[0] === prefs["prague.zone"]) || locations[0];
  const timeZone = zone[0] === "local" ? undefined : zone[0];
  const date = new Date(now);
  const [h, m] = date.toLocaleTimeString("en-GB", {
    timeZone, hour: "2-digit", minute: "2-digit", hourCycle: "h23",
  }).split(":").map(Number);
  const hour12 = !!prefs["prague.hour12"];
  return <article className="pg-card pg-clock" aria-label={captions[lang].clock}>
    <div className="pg-row"><span>{zoneName(zone, lang)}</span></div>
    <div className="pg-split">
      <div className="pg-clock-body">
        <time>{hour12 ? h % 12 || 12 : pad(h)}:{pad(m)}
          {hour12 && <small>{h < 12 ? "AM" : "PM"}</small>}
        </time>
        <div className="pg-date">{dateFmt(date, lang, { timeZone, weekday: "short", day: "numeric", month: "short" })}</div>
      </div>
      <svg className="pg-dial" aria-hidden="true" viewBox="-32 -32 64 64" fill="none" stroke="currentColor" strokeLinecap="round">
        <circle r="31" opacity=".21" />
        {Array.from({ length: 12 }, (_, i) =>
          <path key={i} transform={"rotate(" + i * 30 + ")"} d={i % 3 ? "M0 -26v1" : "M0 -27v4"}
            opacity={i % 3 ? ".5" : ".94"} strokeWidth="1.5" />)}
        <path d="M0 1v-15" strokeWidth="3.2" transform={"rotate(" + (30 * h + m / 2) + ")"} />
        <path d="M0 3v-24" strokeWidth="2" transform={"rotate(" + m * 6 + ")"} />
        <circle r="1.9" fill="currentColor" />
      </svg>
    </div>
  </article>;
}

function Week({ lang, now }) {
  const t = captions[lang];
  const [week, setWeek] = useState(0);
  const start = new Date(now);
  const current = (start.getDay() + 6) % 7;
  start.setHours(12, 0, 0, 0);
  start.setDate(start.getDate() - current + 7 * week);
  const days = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(start);
    d.setDate(start.getDate() + i);
    return d;
  });
  const label = dateFmt(week ? days[3] : new Date(now), lang, { month: "long", year: "numeric" });
  return <article className="pg-card pg-week" aria-label={t.week}>
    <div className="pg-row">
      <button className="pg-month" type="button" title={t.back} onClick={() => setWeek(0)}>{label}</button>
      <div className="pg-actions">
        <Action icon="prev" label={t.prev} onClick={() => setWeek(week - 1)} />
        <Action icon="next" label={t.next} onClick={() => setWeek(week + 1)} />
      </div>
    </div>
    <div className="pg-dates">
      {days.map((d, i) => (
        <time key={i} title={dateFmt(d, lang, { dateStyle: "full" })}
          aria-current={!week && i === current ? "date" : undefined}>
          <span>{dateFmt(d, lang, { weekday: lang === "ru" ? "short" : "narrow" })}</span>
          <b>{d.getDate()}</b>
        </time>
      ))}
    </div>
  </article>;
}


// A select-only combobox in the top layer, outside the card's containment.
// The regular select is the fallback for forced colors and older engines.
function WidgetPicker({ id, label, value, options, onPick, disabled = false }) {
  const anchor = React.useRef(null);
  const panel = React.useRef(null);
  const search = React.useRef({ time: 0, text: "" });
  const [cursor, move] = useState(-1);
  const selected = options.findIndex(([v]) => v === value);
  const open = cursor >= 0 && !disabled;
  const close = () => move(-1);
  const pick = i => {
    close();
    if (!disabled && i !== selected) {
      onPick(options[i][0]);
    }
  };

  useEffect(() => {
    if (!open) {
      return;
    }
    const trigger = anchor.current;
    const menu = panel.current;
    const doc = trigger.ownerDocument;
    const win = doc.defaultView;
    // Measure only on open. A scroll inside a short list should not dismiss it.
    const bounds = trigger.getBoundingClientRect();
    const { clientWidth: width, clientHeight: height } = doc.documentElement;
    menu.showPopover();
    menu.style.maxHeight = "";
    const below = height - bounds.bottom - 13;
    const above = bounds.top - 13;
    const upward = menu.offsetHeight > below && above > below;
    menu.style.maxHeight = Math.max(0, upward ? above : below) + "px";
    const left = id === "pg-units" ? bounds.left : bounds.right - menu.offsetWidth;
    menu.style.left = Math.max(8, Math.min(left, width - menu.offsetWidth - 8)) + "px";
    menu.style.top = (upward ? bounds.top - menu.offsetHeight - 5 : bounds.bottom + 5) + "px";
    const outside = e => {
      if (!trigger.contains(e.target) && !menu.contains(e.target)) {
        close();
      }
    };
    doc.addEventListener("pointerdown", outside, true);
    doc.addEventListener("scroll", outside, true);
    win.addEventListener("resize", close);
    win.addEventListener("blur", close);
    return () => {
      doc.removeEventListener("pointerdown", outside, true);
      doc.removeEventListener("scroll", outside, true);
      win.removeEventListener("resize", close);
      win.removeEventListener("blur", close);
      if (menu.matches(":popover-open")) {
        menu.hidePopover();
      }
    };
  }, [open]);

  useEffect(() => {
    if (disabled) {
      move(-1);
    } else if (open) {
      const menu = panel.current;
      const row = menu.children[cursor];
      const top = row.offsetTop;
      const bottom = top + row.offsetHeight;
      if (top < menu.scrollTop) {
        menu.scrollTop = top;
      } else if (bottom > menu.scrollTop + menu.clientHeight) {
        menu.scrollTop = bottom - menu.clientHeight;
      }
    }
  }, [cursor, disabled, open]);

  function keyboard(e) {
    if (disabled || e.ctrlKey || e.metaKey || e.isComposing) {
      return;
    }
    const last = options.length - 1;
    const current = open ? cursor : selected;
    switch (e.key) {
      case "Tab":
        if (open) {
          pick(cursor);
        }
        return;
      case "Escape":
        if (!open) {
          return;
        }
        close();
        break;
      case "Enter": case " ":
        if (open) {
          pick(cursor);
        } else {
          move(selected);
        }
        break;
      case "ArrowDown":
        move(e.altKey ? selected : Math.min(last, current + 1));
        break;
      case "ArrowUp":
        if (e.altKey && open) {
          pick(cursor);
        } else {
          move(Math.max(0, current - 1));
        }
        break;
      case "Home": case "PageUp":
        move(0);
        break;
      case "End": case "PageDown":
        move(last);
        break;
      default: {
        if (e.altKey || e.key.length !== 1) {
          return;
        }
        const now = Date.now();
        const previous = now - search.current.time < 750 ? search.current.text : "";
        const key = e.key.toLowerCase();
        const text = previous === key ? key : previous + key;
        search.current = { time: now, text };
        for (let n = 0; n <= last; n++) {
          const i = (current + (text.length === 1 ? 1 : 0) + n) % options.length;
          if (options[i][1].toLowerCase().startsWith(text)) {
            move(i);
            break;
          }
        }
      }
    }
    e.stopPropagation();
    e.preventDefault();
  }

  return <div className="pg-picker">
    <select aria-label={label} value={value} disabled={disabled}
      onChange={e => onPick(options[e.target.selectedIndex][0])}>
      {options.map(([v, name]) => <option key={v} value={v}>{name}</option>)}
    </select>
    <div ref={anchor} role="combobox" className="pg-trigger" tabIndex={disabled ? -1 : 0}
      aria-label={label} aria-disabled={disabled} aria-controls={id}
      aria-expanded={open} aria-haspopup="listbox" aria-activedescendant={open ? id + "-" + cursor : undefined}
      onKeyDown={keyboard} onBlur={close} onClick={() => {
        if (!disabled) {
          anchor.current.focus({ preventScroll: true });
          move(open ? -1 : selected);
        }
      }}>
      <span>{options[selected][1]}</span>
      <Icon name="down" />
    </div>
    <div ref={panel} id={id} role="listbox" className="pg-menu" popover="manual"
      aria-label={label} onMouseDown={e => e.preventDefault()}>
      {open && options.map(([v, name, pair], i) =>
        <div key={v} id={id + "-" + i} role="option" className="pg-option"
          data-value={v} aria-label={name} aria-selected={i === selected} data-active={i === cursor}
          onClick={() => pick(i)}>
          {pair ? <span className="pg-pair">
            <span>{pair[0]}</span>
            <span>→</span>
            <span>{pair[1]}</span>
          </span> : <span>{name}</span>}
          {i === selected && <Icon name="check" />}
        </div>)}
    </div>
  </div>;
}

const minutes = [5, 10, 15, 25, 45, 60];
function Focus({ lang, prefs }) {
  const t = captions[lang];
  const dispatch = useDispatch();
  const [length, deadline, saved] = String(prefs["prague.timer"] || "").split("/").map(Number);
  const duration = minutes.includes(length) ? length : 25;
  const total = duration * 60;
  const target = Number.isSafeInteger(deadline) && deadline > 0 ? deadline : 0;
  const now = useTime(target && target > Date.now() ? 1000 : 0, target);
  const left = target ? Math.max(0, Math.min(total, Math.ceil((target - now) / 1000))) :
    Number.isInteger(saved) && saved > 0 && saved <= total ? saved : total;
  const running = target > 0 && left > 0;
  const save = (mins, end = 0, secs = mins * 60) =>
    dispatch(ac.SetPref("prague.timer", [mins, end, secs].join("/")));
  const toggle = () => {
    if (running) {
      save(duration, 0, Math.max(1, Math.ceil((target - Date.now()) / 1000)));
    } else {
      save(duration, Date.now() + (left || total) * 1000);
    }
  };
  return <article className="pg-card pg-focus" aria-label={t.focus}>
    <div className="pg-row">
      <span role="status">{left ? t.focus : t.done}</span>
      <WidgetPicker id="pg-duration" label={t.duration} disabled={running} value={duration}
        options={minutes.map(n => [n, n + " " + t.min])} onPick={n => save(n)} />
    </div>
    <div className="pg-split">
      <time role="timer">{pad(Math.floor(left / 60))}:{pad(left % 60)}</time>
      <div className="pg-actions">
        <Action icon="reset" label={t.restart} disabled={!running && total === left} onClick={() => save(duration)} />
        <Action icon={running ? "pause" : "play"} primary
          label={running ? t.pause : left && left !== total ? t.resume : t.go} onClick={toggle} />
      </div>
    </div>
    <progress max={total} value={total - left} aria-label={t.focus} />
  </article>;
}

// A draft belongs to this document, not the Redux store or the profile.
// Hiding/moving a card keeps the draft; another tab (including private tabs)
// cannot observe it. Avoid form/session restore and remote spelling services.
const drafts = new WeakMap();
function Note({ lang }) {
  const t = captions[lang];
  const [text, set] = useState(() => typeof document === "undefined" ? "" : drafts.get(document) || "");
  const update = value => {
    if (value) {
      drafts.set(document, value);
    } else {
      drafts.delete(document);
    }
    set(value);
  };
  return <article className="pg-card pg-notes" aria-label={t.notes}>
    <div className="pg-row">
      <span>{t.notes}</span>
      <Action icon="trash" label={t.clear} disabled={!text} onClick={() => update("")} />
    </div>
    <textarea value={text} dir="auto" rows={2} autoComplete="off" spellCheck={false} maxLength={4096}
      placeholder={t.write} aria-label={t.notes + ". " + t.ephemeral} onChange={e => update(e.target.value)} />
    <small>{t.ephemeral}</small>
  </article>;
}

// Only arithmetic. No eval, no interpretation of JS/HTML, no requests.
// Limit the parser depth by bounding the entire input including parentheses.
function calculate(input) {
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
const numberOf = (value, lang) => {
  if (value === null || !Number.isFinite(value)) {
    return "—";
  }
  const magnitude = Math.abs(value);
  return (value || 0).toLocaleString(lang === "ru" ? "ru-RU" : "en-US", {
    notation: magnitude >= 1e11 || (magnitude && magnitude < 1e-7) ? "scientific" : "standard",
    maximumSignificantDigits: 10,
  });
};
function Calculator({ lang }) {
  const t = captions[lang];
  const [value, set] = useState("");
  const result = calculate(value);
  return <article className="pg-card pg-calc" aria-label={t.calc}>
    <div className="pg-row">
      <span>{t.calc}</span>
      <Action icon="reset" label={t.clear} disabled={!value} onClick={() => set("")} />
    </div>
    <input value={value} type="text" dir="ltr" spellCheck={false} autoComplete="off" maxLength={96}
      placeholder="(48 + 12) × 3" aria-label={t.expression} onChange={e => set(e.target.value)} />
    <output aria-label={t.result}>{numberOf(result, lang)}</output>
  </article>;
}

const units = [
  [["км", "км/ч", "кг", "см", "ГиБ", "°C", "л"], ["ми", "м/с", "фунт", "дюйм", "МиБ", "°F", "гал (США)"]],
  [["km", "km/h", "kg", "cm", "GiB", "°C", "L"], ["mi", "m/s", "lb", "in", "MiB", "°F", "US gal"]],
];
const factors = [1 / 1.609344, 1 / 3.6, 1 / .45359237, 1 / 2.54, 1024, 1.8, 1 / 3.785411784];
function Converter({ lang }) {
  const t = captions[lang];
  const [unit, choose] = useState(0);
  const [reverse, flip] = useState(false);
  const [value, set] = useState("1");
  const names = units[lang === "ru" ? 0 : 1];
  const from = names[Number(reverse)];
  const to = names[Number(!reverse)];
  const input = /^[+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)$/.test(value) ? Number(value.replace(",", ".")) : NaN;
  const offset = unit === 5 ? 32 : 0;
  const result = reverse ? (input - offset) / factors[unit] : input * factors[unit] + offset;
  return <article className="pg-card pg-units" aria-label={t.units}>
    <div className="pg-row">
      <WidgetPicker id="pg-units" label={t.units} value={unit} onPick={choose}
        options={from.map((name, i) => [i, name + " → " + to[i], [name, to[i]]])} />
      <Action icon="swap" label={t.swap} onClick={() => flip(!reverse)} />
    </div>
    <input value={value} type="text" inputMode="decimal" dir="ltr" maxLength={18} autoComplete="off"
      spellCheck={false} aria-label={t.value + ", " + from[unit]} onChange={e => set(e.target.value)} />
    <output aria-label={t.result}>{numberOf(result, lang)} <small>{to[unit]}</small></output>
  </article>;
}

// Piggy-back on the clock's minute boundary, including daylight-saving changes.
function Progress({ lang, now }) {
  const t = captions[lang];
  const [period, select] = useState("year");
  const date = new Date(now);
  const year = date.getFullYear();
  const month = period === "year" ? 0 : date.getMonth();
  const day = period === "day" ? date.getDate() : 1;
  const start = new Date(year, month, day).getTime();
  const end = new Date(year + Number(period === "year"), month + Number(period === "month"), day + Number(period === "day")).getTime();
  const share = Math.max(0, Math.min(1, (now - start) / (end - start)));
  const label = period === "year" ? year : dateFmt(date, lang, period === "month"
    ? { month: "long" } : { day: "numeric", month: "short" });
  return <article className="pg-card pg-progress" aria-label={t.progress}>
    <div className="pg-row">
      <span>{t.passed}</span>
      <WidgetPicker id="pg-period" label={t.period} value={period} onPick={select}
        options={["day", "month", "year"].map(v => [v, t[v]])} />
    </div>
    <div className="pg-split">
      <b>{(Math.floor(share * 1000) / 1000).toLocaleString(lang, {style:"percent", maximumFractionDigits:1})}</b>
      <small>{label}</small>
    </div>
    <progress value={share} max="1" aria-label={t.progress} />
  </article>;
}

const cardUI = { c: Clock, w: Week, f: Focus, n: Note, a: Calculator, u: Converter, p: Progress };
export function PragueWidgets() {
  const enabled = useSelector(state => state.Prefs.values["widgets.enabled"] === true);
  return enabled ? <EnabledDeck /> : null;
}

function EnabledDeck() {
  const prefs = useSelector(state => state.Prefs.values);
  const lang = useSelector(langOf);
  const visible = Array.from(orderOf(prefs)).filter(key =>
    prefs["prague." + cards[key]] === true && !delegated(key, prefs));
  const now = useTime(visible.some(key => "cwp".includes(key)) ? 60000 : 0);
  if (!visible.length) {
    return null;
  }
  return <section id="prague-deck" aria-label={captions[lang].widgets}
    data-pg-tone={prefs["prague.tone"]} data-pg-curves={prefs["prague.curves"]}
    data-pg-columns={prefs["prague.columns"]}>
    {visible.map(key => {
      const Card = cardUI[key];
      return <Card key={key} lang={lang} prefs={prefs} now={now} />;
    })}
  </section>;
}


export function PragueControls({ library = false }) {
  const lang = useSelector(langOf);
  const t = captions[lang];
  const prefs = useSelector(state => state.Prefs.values);
  const dispatch = useDispatch();
  const set = (name, value) => dispatch(ac.SetPref(name, value));
  const order = Array.from(orderOf(prefs));
  const enabled = prefs["widgets.enabled"] === true;
  const shift = (index, by) => {
    const next = order.slice();
    next.splice(index + by, 0, next.splice(index, 1)[0]);
    set("prague.order", next.join(""));
  };
  const setting = (label, name, values) =>
    <label className="pg-field">
      <span>{label}</span>
      <select data-pg-setting={name} value={prefs[name]} onChange={e => set(name, e.target.value)}>
        {values.map(row => <option key={row[0]} value={row[0]}>{row[1]}</option>)}
      </select>
    </label>;
  const switchFor = (name, label, invert = false) =>
    <label className="pg-switch">
      <span>{label}</span>
      <input type="checkbox" role="switch" data-prague-switch={name}
        checked={invert ? !prefs[name] : !!prefs[name]} onChange={e => set(name, invert ? !e.target.checked : e.target.checked)} />
    </label>;
  const reset = () => {
    const defaults = {
      hideLogo: false, showSearch: true, "prague.order": keys, "prague.legacy": false, "prague.zone": "local",
      "prague.density": "regular", "prague.above": false, "prague.hour12": false,
      "prague.notes": false, "prague.calc": false, "prague.units": false, "prague.progress": false,
      "prague.columns": "3", "prague.curves": "soft", "prague.tone": "mint",
      "prague.wide": false, "prague.clock": true, "prague.week": true, "prague.focus": true,
    };
    for (const [key, value] of Object.entries(defaults)) {
      if (prefs[key] !== value) {
        set(key, value);
      }
    }
  };
  return <section id="prague-layout" aria-label={t.custom}>
    {enabled ? <>
    <h2>{t.widgets}</h2>
    {!order.some(key => prefs["prague." + cards[key]]) && <span className="pg-note">{t.choose}</span>}
    {order.map((key, i) => <div className="pg-pick" data-pg-key={key} key={key}>
      <Icon name={cards[key]} />
      {delegated(key, prefs) ? <span className="pg-note">{t[cards[key]]} · {t.other}</span> :
        switchFor("prague." + cards[key], t[cards[key]])}
      <div className="pg-actions">
        <Action icon="prev" label={t[cards[key]] + ": " + t.left} disabled={!i} onClick={() => shift(i, -1)} />
        <Action icon="next" label={t[cards[key]] + ": " + t.right} disabled={i === order.length - 1} onClick={() => shift(i, 1)} />
      </div>
    </div>)}
    {prefs["prague.clock"] && !delegated("c", prefs) &&
      <div className="pg-time-settings">
        {setting(t.clockZone, "prague.zone", locations.map(row => [row[0], zoneName(row, lang)]))}
        {switchFor("prague.hour12", t.hour12)}
      </div>}
    <details className="pg-style">
      <summary>{t.style}</summary>
      {setting(t.tone, "prague.tone", ["mint", "mono", "sky", "sand"].map(v => [v, t[v]]))}
      {setting(t.curves, "prague.curves", ["square", "soft", "round"].map(v => [v, t[v]]))}
      {setting(t.columns, "prague.columns", [["1", "1"], ["2", "2"], ["3", "3"]])}
      {switchFor("prague.legacy", t.legacy)}
    </details>
    </> : <span className="pg-note">{t.off}</span>}
    <details>
      <summary>{t.custom}</summary>
      {setting(t.spacing, "prague.density", ["compact", "regular", "airy"].map(v => [v, t[v]]))}
      {switchFor("hideLogo", t.logo, true)}
      {switchFor("showSearch", t.search)}
      {prefs.showSearch && switchFor("prague.wide", t.wide)}
      {enabled && prefs.showSearch && switchFor("prague.above", t.above)}
      <button type="button" className="pg-defaults" onClick={reset}><Icon name="reset" />{t.reset}</button>
    </details>
    {library && enabled && <h2 className="pg-extras">{t.other}</h2>}
  </section>;
}

