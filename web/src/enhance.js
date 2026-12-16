// SPDX-License-Identifier: MPL-2.0
// The localized page is complete before this enhancement runs. Never use
// a hash from an earlier navigation to infer where the reader is now.
const root = document.documentElement
const language = document.querySelector('.language')
const translated = [...document.querySelectorAll('[data-other]')]
const regions = [...document.querySelectorAll('[data-place]')]
const local = location.protocol === 'file:'
const hosted = /^(?:\/|\/index\.html|\/en(?:\.html|\/)?)$/.test(location.pathname)
const initial = new URL(location.href)
let refreshURL

function route(lang) {
  if (hosted && !local) return lang === 'en' ? '/en' : '/'
  return lang === 'en' ? './en.html' : './index.html'
}

function configureLink() {
  const next = root.lang === 'ru' ? 'en' : 'ru'
  language.lang = next
  language.hreflang = next
  language.textContent = next.toUpperCase()
  language.href = route(next)
  language.setAttribute('aria-label', next === 'ru' ? 'Русский' : 'English')
}

function readerPosition() {
  const y = window.scrollY
  if (y <= 2) return () => 0
  if (y + innerHeight >= root.scrollHeight - 2) return () => root.scrollHeight
  const line = Math.min(180, innerHeight * .3)
  const visible = regions.filter(node => node.getBoundingClientRect().top <= line)
  const region = visible[visible.length - 1] || regions[0]
  const before = region.getBoundingClientRect().top
  return () => y + region.getBoundingClientRect().top - before
}

function writeURL() {
  clearTimeout(refreshURL)
  const target = local ? initial.pathname : route(root.lang)
  try {
    history.replaceState(null, '', target)
  } catch {
    // A browser can rate-limit History writes. The UI never depends on them.
    // On file://, some implementations disallow changing a local path.
    if (!local) refreshURL = setTimeout(() => {
      try { history.replaceState(null, '', route(root.lang)) } catch { /* optional */ }
    }, 850)
  }
}

function swapLocale() {
  root.lang = language.lang
  for (const item of translated) {
    const before = item.tagName === 'META' ? item.content : item.textContent
    if (item.tagName === 'META') item.content = item.dataset.other
    else item.textContent = item.dataset.other
    item.dataset.other = before
  }
  configureLink()
  const canonical = document.querySelector('link[rel=canonical]')
  canonical.href = document.querySelector('link[hreflang="' + root.lang + '"]').href
}

function switchLanguage(event) {
  if (event.button !== 0 || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return
  event.preventDefault()
  const restore = readerPosition()
  swapLocale()
  writeURL()
  // Cancel any still-running smooth anchor scroll, even if the Y is unchanged.
  window.scrollTo({ top: restore(), behavior: 'instant' })
}

configureLink()
language.addEventListener('click', switchLanguage)
window.addEventListener('popstate', () => {
  if (local) return
  const expected = /\/en(?:\.html|\/)?$/.test(location.pathname) ? 'en' : 'ru'
  if (root.lang !== expected) swapLocale()
})

// Keep valid legacy preview links working. Do not pass arbitrary incoming
// parameters or previous section names into a locale switch.
const query = new URLSearchParams(location.search)
for (const radio of document.querySelectorAll('input[type=radio]')) {
  if (query.get(radio.name) === radio.value) radio.checked = true
}

const viewer = document.querySelector('dialog')
if (viewer && typeof viewer.showModal === 'function') {
  const image = viewer.querySelector('img')
  const title = viewer.querySelector('strong')
  const ratio = viewer.querySelector('.ratio')
  const body = viewer.querySelector('.viewer-body')
  function setZoom(full) {
    ratio.setAttribute('aria-pressed', String(full))
    body.classList.toggle('full', full)
    // At 1:1, start at the subject rather than the upper left of the window.
    body.scrollTo(full ? (body.scrollWidth - body.clientWidth) / 2 : 0,
      full ? (body.scrollHeight - body.clientHeight) / 2 : 0)
  }
  ratio.addEventListener('click', () => setZoom(!body.classList.contains('full')))
  document.addEventListener('click', event => {
    const link = event.target.closest('[data-expand]')
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return
    event.preventDefault()
    image.src = link.href
    image.alt = title.textContent = link.querySelector('img').alt
    viewer.showModal()
    setZoom(false)
  })
  viewer.addEventListener('click', event => {
    if (event.target === viewer || event.target.closest('.close')) viewer.close()
  })
  viewer.addEventListener('close', () => { if (!viewer.open) image.removeAttribute('src') })
}

if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const once = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue
      entry.target.classList.add('entered')
      once.unobserve(entry.target)
    }
  }, { rootMargin: '0px 0px -4% 0px' })
  document.querySelectorAll('[data-show]').forEach(item => once.observe(item))
}
