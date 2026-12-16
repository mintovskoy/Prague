// SPDX-License-Identifier: MPL-2.0
import { liveLabels, icons, pad, dateFmt, convert, elapsed, weekFor, numberOf, calculate, units } from './prague-primitives.mjs'

export function widgetLab(lab) {
  const select = name => lab.querySelector('[data-control="' + name + '"]')
  const action = name => lab.querySelector('[data-action="' + name + '"]')
  const card = name => lab.querySelector('[data-card="' + name + '"]')
  const language = () => document.documentElement.lang
  const clock = card('clock'), month = action('this-week'), dates = card('week').querySelectorAll('.pg-dates time')
  const notes = select('draft'), expression = select('expression'), converter = select('convert')
  const focus = card('focus'), toggle = action('toggle-timer'), reset = action('reset-timer')
  const unitSelect = select('units'), duration = select('duration'), period = select('period')
  const calcOut = card('calculator').querySelector('output'), convOut = card('converter').querySelector('output')
  const progress = card('progress')
  const dayTimeOptions = { weekday:'short', day:'numeric', month:'short' }
  let week = 0, reversed = false, deadline = 0, remaining = 1500, wake

  for (const node of lab.querySelectorAll('[data-enable]')) node.disabled = false
  notes.value = ''
  expression.value = ''
  converter.value = converter.defaultValue

  function minutesTotal() {
    return Number(duration.value) * 60
  }

  function updateTimer(now, lang) {
    const total = minutesTotal()
    const t = liveLabels[lang]
    const left = deadline ? Math.max(0, Math.min(total, Math.ceil((deadline - now) / 1000))) : remaining
    const running = deadline > 0 && left > 0
    if (deadline && !left) {
      deadline = 0
      remaining = 0
    }
    focus.querySelector('time').textContent = pad(Math.floor(left / 60)) + ':' + pad(left % 60)
    const status = focus.querySelector('[data-timer-label]')
    status.textContent = left ? t.focus : t.done
    toggle.setAttribute('aria-label', running ? t.pause : left && left !== total ? t.resume : t.go)
    toggle.querySelector('path').setAttribute('d', icons[running ? 'pause' : 'play'])
    const bar = focus.querySelector('progress')
    bar.max = total
    bar.value = total - left
    duration.disabled = running
    reset.disabled = !running && total === left
  }

  function updateClock(now, lang) {
    const timeZone = select('zone').value
    const options = timeZone === 'local' ? {} : { timeZone }
    const twelve = select('hours').value === '12'
    const date = new Date(now)
    const [h, m] = date.toLocaleTimeString('en-GB', { ...options, hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).split(':').map(Number)
    clock.querySelector('time span').textContent = (twelve ? h % 12 || 12 : pad(h)) + ':' + pad(m)
    clock.querySelector('time small').textContent = twelve ? h < 12 ? 'AM' : 'PM' : ''
    clock.querySelector('.pg-date').textContent = dateFmt(date, lang, { ...options, ...dayTimeOptions })
    clock.querySelector('[data-hand="hours"]').setAttribute('transform', 'rotate(' + (30 * h + m / 2) + ')')
    clock.querySelector('[data-hand="minutes"]').setAttribute('transform', 'rotate(' + m * 6 + ')')
  }

  function updateWeek(now, lang) {
    const data = weekFor(now, week)
    month.textContent = dateFmt(data.month, lang, { month: 'long', year: 'numeric' })
    for (const [i, d] of data.days.entries()) {
      const time = dates[i]
      time.title = dateFmt(d, lang, { dateStyle: 'full' })
      time.setAttribute('aria-current', !week && i === data.current ? 'date' : 'false')
      time.querySelector('span').textContent = dateFmt(d, lang, { weekday: lang === 'ru' ? 'short' : 'narrow' })
      time.querySelector('b').textContent = String(d.getDate())
    }
  }

  function updateProgress(now, lang) {
    const threshold = period.value
    const date = new Date(now)
    const share = elapsed(now, threshold)
    progress.querySelector('progress').value = share
    progress.querySelector('b').textContent = (Math.floor(share * 1000) / 1000).toLocaleString(lang, {
      style: 'percent', maximumFractionDigits: 1,
    })
    progress.querySelector('.pg-split small').textContent = threshold === 'year' ? date.getFullYear() :
      dateFmt(date, lang, threshold === 'month' ? { month: 'long' } : { day: 'numeric', month: 'short' })
  }

  function updateCalculator(lang) {
    calcOut.textContent = numberOf(calculate(expression.value), lang)
    action('clear-calculator').disabled = !expression.value
  }

  function updateConverter(lang) {
    const names = units[lang === 'ru' ? 0 : 1], unit = Number(unitSelect.value)
    const from = names[Number(reversed)], to = names[Number(!reversed)]
    ;[...unitSelect.options].forEach((option, i) => { option.textContent = from[i] + ' → ' + to[i] })
    convOut.querySelector('span').textContent = numberOf(convert(converter.value, unit, reversed), lang)
    convOut.querySelector('small').textContent = to[unit]
    converter.setAttribute('aria-label', liveLabels[lang].value + ', ' + from[unit])
  }

  function tick() {
    window.clearTimeout(wake)
    const now = Date.now()
    const lang = language()
    const current = lab.querySelector('[name=widget]:checked')?.value
    if (current === 'focus') updateTimer(now, lang)
    else if (current === 'clock') updateClock(now, lang)
    else if (current === 'week') updateWeek(now, lang)
    else if (current === 'progress') updateProgress(now, lang)
    if (document.hidden) return
    const follow = current === 'focus' && deadline > now ? 1000 :
      current === 'clock' || current === 'week' || current === 'progress' ? 60000 : 0
    if (follow) {
      const delay = follow === 1000 ? ((deadline - now) % follow || follow) : follow - now % follow
      wake = window.setTimeout(tick, delay + 18)
    }
  }

  function refresh() {
    const lang = language()
    updateCalculator(lang)
    updateConverter(lang)
    action('clear-draft').disabled = !notes.value
    tick()
  }

  lab.addEventListener('change', event => {
    const name = event.target.dataset.control
    if (name === 'duration') {
      deadline = 0
      remaining = minutesTotal()
    }
    if (name === 'units') updateConverter(language())
    tick()
  })
  lab.addEventListener('input', event => {
    const name = event.target.dataset.control
    if (name === 'draft') action('clear-draft').disabled = !notes.value
    if (name === 'expression') updateCalculator(language())
    if (name === 'convert') updateConverter(language())
  })
  lab.addEventListener('click', event => {
    const button = event.target.closest('button[data-action]')
    if (!button) return
    switch (button.dataset.action) {
      case 'toggle-timer': {
        const now = Date.now()
        if (deadline > now) {
          remaining = Math.max(1, Math.ceil((deadline - now) / 1000))
          deadline = 0
        } else deadline = now + (remaining || minutesTotal()) * 1000
        break
      }
      case 'reset-timer':
        remaining = minutesTotal()
        deadline = 0
        // Reset disables itself; keep keyboard users in the card.
        toggle.focus()
        break
      case 'previous-week': week = Math.max(-520, week - 1); break
      case 'next-week': week = Math.min(520, week + 1); break
      case 'this-week': week = 0; break
      case 'clear-draft': notes.value = ''; notes.focus(); break
      case 'clear-calculator': expression.value = ''; expression.focus(); break
      case 'swap-units': reversed = !reversed; break
    }
    refresh()
  })
  document.addEventListener('visibilitychange', tick)
  refresh()
  return refresh
}
