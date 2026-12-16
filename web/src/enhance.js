// SPDX-License-Identifier: MPL-2.0
const preview = document.querySelector('[data-preview]')
const widgets = document.querySelector('.widgets')
const radios = [...document.querySelectorAll('input[type=radio]')]
const lang = document.querySelector('.language')
const page = lang.getAttribute('href')
const query = new URLSearchParams(location.search)
const legacy = !CSS.supports('selector(:has(*))')

// No tracking or storage. Carry only validated non-default demo choices
// when switching language, never arbitrary URL parameters or text.
for (const input of radios) {
  if (query.get(input.name) === input.value) input.checked = true
}
function sync() {
  const settings = new URLSearchParams()
  for (const input of radios) {
    if (!input.checked) continue
    if (!input.defaultChecked) settings.set(input.name, input.value)
    // CSS handles the preview without JS in browsers supporting :has().
    if (legacy) {
      const parent = input.name === 'widget' ? widgets : preview
      parent.dataset[input.name] = input.value
    }
  }
  const id = location.hash
  lang.href = page + (settings.toString() ? '?' + settings : '') +
    (['#widgets', '#privacy', '#releases'].includes(id) ? id : '')
}
sync()
document.addEventListener('change', sync)
window.addEventListener('hashchange', sync)
window.addEventListener('pageshow', sync)

if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const once = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue
      entry.target.classList.add('entered')
      once.unobserve(entry.target)
    }
  }, { rootMargin: '0px 0px -8% 0px' })
  document.querySelectorAll('[data-show]').forEach(item => once.observe(item))
}
