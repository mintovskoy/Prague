// SPDX-License-Identifier: MPL-2.0
import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { resolve, sep } from 'node:path'
import { gzipSync } from 'node:zlib'
import { copy, repository } from '../src/copy.mjs'

const dist = resolve(import.meta.dirname, '../dist')
const assets = resolve(dist, 'assets')
const read = name => readFileSync(resolve(dist, name), 'utf8')
const files = readdirSync(assets)

function checkLocal(directory, url) {
  assert.doesNotMatch(url, /^(?:[a-z]+:|\/|\\)/i, url)
  const path = resolve(directory, url)
  assert.ok(path.startsWith(dist + sep) && existsSync(path), 'Missing deployed asset: ' + url)
}

for (const [lang, filename, other] of [['ru', 'index.html', 'en.html'], ['en', 'en.html', 'index.html']]) {
  const page = read(filename)
  test(lang + ': complete pre-rendered page and keyboard controls', () => {
    assert.ok(page.includes('lang="' + lang + '"'))
    assert.equal((page.match(/<h1\b/g) || []).length, 1)
    assert.ok(page.includes(copy[lang].title))
    assert.ok(page.includes(copy[lang].testing))
    assert.ok(page.includes(copy[lang].planned))
    assert.match(page, /Apple Silicon/)
    assert.equal((page.match(/type="radio"/g) || []).length, 15)
    assert.equal((page.match(/\bchecked=""/g) || []).length, 3)
    assert.equal((page.match(/<details\b/g) || []).length, 3)
    const ids = [...page.matchAll(/\bid="([^"]+)"/g)].map(match => match[1])
    assert.equal(ids.length, new Set(ids).size)
    for (const [, target] of page.matchAll(/(?:href="#|aria-(?:labelledby|describedby)=")([^"]+)"/g)) {
      assert.ok(ids.includes(target), 'Missing anchor or description: ' + target)
    }
  })
  test(lang + ': no invented downloads, off-site embeds or broken references', () => {
    assert.doesNotMatch(page, /\bdownload=|<iframe|\.exe\b|\.dmg\b|\.msi\b|\.tar\./i)
    assert.ok(page.includes('href="./' + other + '"'))
    if (repository) assert.ok(page.includes('href="' + repository + '"'))
    for (const [, url] of page.matchAll(/\b(?:href|src)="([^"]+)"/g)) {
      if (url[0] === '#' || url === repository) continue
      checkLocal(dist, url)
    }
    assert.ok(!page.includes('<!--prague-->'))
    assert.match(page, /<script defer src=/)
    assert.doesNotMatch(page, /<link rel="stylesheet" crossorigin/)
    assert.doesNotMatch(page, /href="\.\/assets\/[^"]+\.html"/)
  })
}

test('local graphics / fonts, no client framework or tracking', () => {
  const scripts = files.filter(file => file.endsWith('.js'))
  assert.equal(scripts.length, 1)
  const js = read('assets/' + scripts[0])
  assert.ok(gzipSync(js).length < 2500, 'Client script exceeded the 2.5 KB gzip budget')
  assert.doesNotMatch(js, /https?:|XMLHttpRequest|fetch\(|sendBeacon|localStorage|sessionStorage|\.cookie\b/)
  assert.equal(files.filter(file => file.endsWith('.woff2')).length, 2)
  for (const name of files.filter(file => file.endsWith('.css'))) {
    const css = read('assets/' + name)
    assert.match(css, /prefers-reduced-motion/)
    for (const [, url] of css.matchAll(/url\(["']?([^)'"]+)/g)) checkLocal(assets, url)
  }
  for (const name of readdirSync(dist).filter(file => file.endsWith('.svg'))) {
    assert.doesNotMatch(read(name), /<script|onload=|<foreignObject|href="https?:/i)
  }
  assert.match(read('Manrope-LICENSE.txt'), /SIL Open Font License/)
  assert.match(read('MPL-2.0.txt'), /Mozilla Public License Version 2\.0/)
})
