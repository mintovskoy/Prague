// SPDX-License-Identifier: MPL-2.0
import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { resolve, sep } from 'node:path'
import { gzipSync } from 'node:zlib'
import { createHash } from 'node:crypto'
import { copy, repository, site } from '../src/copy.mjs'

const dist = resolve(import.meta.dirname, '../dist')
const read = name => readFileSync(resolve(dist, name), 'utf8')

function checkLocal(url) {
  assert.match(url, /^\.\//, url)
  const path = resolve(dist, url)
  assert.ok(path.startsWith(dist + sep) && existsSync(path), 'Missing deployed asset: ' + url)
}

for (const [i, lang, filename, other] of [[0, 'ru', 'index.html', 'en.html'], [1, 'en', 'en.html', 'index.html']]) {
  const page = read(filename)
  test(lang + ': complete document, language fallbacks and stable anchors', () => {
    assert.ok(page.includes('<html lang="' + lang + '">'))
    assert.ok(page.includes('rel="canonical" href="' + site + (i ? '/en' : '/') + '"'))
    assert.ok(page.includes('href="./' + other + '"'))
    for (const value of [copy.title, copy.description, copy.heading, copy.testing, copy.planned]) {
      assert.ok(page.includes(value[i]) && page.includes(value[1-i]))
    }
    assert.equal((page.match(/<h1\b/g) || []).length, 1)
    assert.equal((page.match(/<details\b/g) || []).length, 4)
    assert.equal((page.match(/type="radio"/g) || []).length, 11)
    assert.equal((page.match(/\bchecked=""/g) || []).length, 2)
    const ids = [...page.matchAll(/\bid="([^"]+)"/g)].map(match => match[1])
    assert.equal(ids.length, new Set(ids).size, 'duplicate id (including label targets)')
    for (const [, target] of page.matchAll(/(?:href="#|aria-(?:labelledby|describedby)="|for=")([^"]+)"/g)) {
      assert.ok(ids.includes(target), 'Missing anchor, label or description: ' + target)
    }
    for (const [name] of [...copy.edges, ...copy.widgets]) {
      assert.ok(page.includes('for="' + name + '"'))
      assert.ok(page.includes('#' + name + ':checked'))
    }
  })
  test(lang + ': no speculative downloads or third-party assets', () => {
    assert.doesNotMatch(page, /\bdownload=|<iframe|\.exe\b|\.dmg\b|\.msi\b|\.tar\./i)
    assert.ok(page.includes('href="' + repository + '"'))
    assert.doesNotMatch(page, /<!--prague-->|prague-(?:vltava|charles|fold|tram)\.svg/)
    const allowed = new Set([site + '/', site + '/en', repository,
      repository + '/blob/main/config/policies.json', repository + '/blob/main/docs/BUILD.md'])
    for (const [, url] of page.matchAll(/\b(?:href|src)="([^"]+)"/g)) {
      if (url[0] !== '#' && !allowed.has(url)) checkLocal(url)
    }
    for (const [, url] of page.matchAll(/url\(["']?([^)'"]+)/g)) checkLocal(url)
  })
  test(lang + ': a single HTML response includes CSS and locale switching', () => {
    assert.doesNotMatch(page, /<link rel="stylesheet"|<script [^>]*src=|<script type="module"/)
    assert.equal((page.match(/<style>/g) || []).length, 1)
    assert.equal((page.match(/<script>/g) || []).length, 1)
    assert.match(page, /prefers-reduced-motion/)
    const js = page.match(/<script>([\s\S]+?)<\/script>/)[1]
    assert.ok(gzipSync(js).length < 2500, 'Client script exceeded 2.5KB gzip')
    assert.ok(gzipSync(page).length < 16500, 'Document exceeds 16.5KB gzip')
    assert.doesNotMatch(js, /https?:|XMLHttpRequest|fetch\(|sendBeacon|localStorage|sessionStorage|\.cookie\b|location.hash/)
    assert.ok(js.startsWith('(()=>{"use strict";'), 'Preserve strict, isolated module semantics')
    assert.match(js, /replaceState/)
    assert.match(js, /popstate/)
  })
}

test('preview captures and widget crops are unchanged lossless assets', () => {
  const expected = JSON.parse(readFileSync(new URL('./captures.json', import.meta.url)))
  const files = readdirSync(resolve(dist, 'captures'))
  assert.equal(files.length, 24)
  for (const lang of ['ru', 'en']) {
    for (const [name] of [...copy.edges, ...copy.widgets, ['privacy']]) {
      const file = lang + '-' + name + '.webp'
      const buffer = readFileSync(resolve(dist, 'captures', file))
      assert.equal(buffer.subarray(8, 16).toString('ascii'), 'WEBPVP8L')
      assert.equal(createHash('sha256').update(buffer).digest('hex'), expected[file])
      for (const doc of ['index.html', 'en.html']) assert.ok(read(doc).includes('/captures/' + file))
    }
  }
})

test('font assets, local licences and safe SVG', () => {
  assert.equal(readdirSync(resolve(dist, 'assets')).filter(name => name.endsWith('.woff2')).length, 2)
  assert.doesNotMatch(read('Prague.svg'), /<script|onload=|<foreignObject|href="https?:/i)
  assert.match(read('Manrope-LICENSE.txt'), /SIL Open Font License/)
  assert.match(read('MPL-2.0.txt'), /Mozilla Public License Version 2\.0/)
})
