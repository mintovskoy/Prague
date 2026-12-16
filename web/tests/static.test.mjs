// SPDX-License-Identifier: MPL-2.0
import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { resolve, sep } from 'node:path'
import { gzipSync } from 'node:zlib'
import { copy, repository, site } from '../src/copy.mjs'
import { calculate, convert, elapsed, weekFor, cards } from '../src/prague-primitives.mjs'

const dist = resolve(import.meta.dirname, '../dist')
const read = name => readFileSync(resolve(dist, name), 'utf8')

function checkLocal(url) {
  assert.match(url, /^\.\//, url)
  const path = resolve(dist, url)
  assert.ok(path.startsWith(dist + sep) && existsSync(path), 'Missing deployed file: ' + url)
}

for (const [i, lang, filename, other] of [[0, 'ru', 'index.html', 'en.html'], [1, 'en', 'en.html', 'index.html']]) {
  const page = read(filename)
  test(lang + ': localized DOM, protection controls and coherent tab preview', () => {
    assert.ok(page.includes('<html lang="' + lang + '">'))
    assert.ok(page.includes('rel="canonical" href="' + site + (i ? '/en' : '/') + '"'))
    assert.ok(page.includes('href="./' + other + '"'))
    for (const value of [copy.title, copy.description, copy.heading, copy.testing, copy.planned]) {
      assert.ok(page.includes(value[i]) && page.includes(value[1-i]))
    }
    assert.equal((page.match(/<h1\b/g) || []).length, 1)
    assert.equal((page.match(/<details\b/g) || []).length, 6)
    assert.equal((page.match(/type="radio"/g) || []).length, 11)
    assert.equal((page.match(/\bchecked=""/g) || []).length, 2)
    const ids = [...page.matchAll(/\bid="([^"]+)"/g)].map(match => match[1])
    assert.equal(ids.length, new Set(ids).size, 'duplicate id (including label targets)')
    for (const [, target] of page.matchAll(/(?:href="#|aria-(?:labelledby|describedby)="|for=")([^"]+)"/g)) {
      assert.ok(ids.includes(target), 'Missing anchor, label or description: ' + target)
    }
    for (const id of [...copy.edges.map(row => row[0]), ...Object.keys(cards).map(key => 'lab-' + key)]) {
      assert.ok(page.includes('for="' + id + '"'))
      if (id !== 'top') assert.ok(page.includes('#' + id + ':checked'))
    }
    assert.equal((page.match(/<article[^>]+data-card="/g) || []).length, 7)
    assert.match(page, /class="browser-demo" role="group"/)
    assert.match(page, /class="protection"[^>]*>/)
    assert.doesNotMatch(page, /captures\/|\.shot\b|data-expand|<dialog\b/)
  })
  test(lang + ': no speculative downloads, browser privileges or off-site assets', () => {
    assert.doesNotMatch(page, /\bdownload=|<iframe|\.exe\b|\.dmg\b|\.msi\b|\.tar\./i)
    assert.ok(page.includes('href="' + repository + '"'))
    assert.doesNotMatch(page, /<!--prague-->|prague-(?:vltava|charles|fold|tram)\.svg/)
    assert.doesNotMatch(page, /chrome:\/\/|resource:\/\/|moz-extension:\/\/|user_pref\(|Services\.prefs/i)
    const allowed = new Set([site + '/', site + '/en', repository,
      repository + '/blob/main/config/policies.json', repository + '/blob/main/docs/BUILD.md'])
    for (const [, url] of page.matchAll(/\b(?:href|src)="([^"]+)"/g)) {
      if (url[0] !== '#' && !allowed.has(url)) checkLocal(url)
    }
    for (const [, url] of page.matchAll(/url\(["']?([^)'"]+)/g)) checkLocal(url)
    const source = page.match(/src[Ss]et="([^"]+)"/)?.[1] || ''
    const entries = source.split(',').map(entry => entry.trim().split(/\s+/))
    assert.deepEqual(entries.map(([, size]) => size), ['640w','1280w','1920w','3840w'])
    for (const [url] of entries) checkLocal(url.startsWith('./') ? url : './' + url)
    assert.equal((page.match(/class="city-photo"/g) || []).length, 1)
    assert.match(page, /width="3840" height="2056"/)
  })
  test(lang + ': one response has CSS and strict isolated JS, no external service or browser storage', () => {
    assert.doesNotMatch(page, /<link rel="stylesheet"|<script [^>]*src=|<script type="module"/)
    assert.equal((page.match(/<style>/g) || []).length, 1)
    assert.equal((page.match(/<script>/g) || []).length, 1)
    assert.match(page, /prefers-reduced-motion/)
    const js = page.match(/<script>([\s\S]+?)<\/script>/)[1]
    assert.ok(gzipSync(js).length < 5600, 'Enhancement exceeded its 5.6KB gzip budget')
    assert.ok(gzipSync(page).length < 22500, 'Document exceeds 22.5KB gzip')
    assert.doesNotMatch(js, /https?:|XMLHttpRequest|fetch\(|sendBeacon|localStorage|sessionStorage|\.cookie\b|location.hash|(?<!\w)eval\(/)
    assert.ok(js.startsWith('(()=>{"use strict";'), 'Preserve strict, isolated module semantics')
    assert.match(js, /replaceState/)
    assert.match(js, /popstate/)
  })
}

test('actual photo and responsive derivatives are local, credited and separately licensed', () => {
  const names = ['prague-skyline-640.webp','prague-skyline-1280.webp','prague-skyline-1920.webp','prague-skyline.webp']
  const maxBytes = [40000,130000,320000,2700000]
  for (const [i, name] of names.entries()) {
    const data = readFileSync(resolve(dist, name))
    assert.equal(data.subarray(8, 12).toString(), 'WEBP')
    assert.ok(data.length > 8192 && data.length < maxBytes[i], name)
  }
  assert.match(read('prague-photo.html'), /Vltava_in_Prague_at_sunset\.jpg/)
  assert.match(read('prague-photo.html'), /creativecommons\.org\/licenses\/by-sa\/3\.0\//)
  assert.match(read('prague-photo.txt'), /5590×2993/)
  assert.ok(!existsSync(resolve(dist, 'captures')), 'Do not ship obsolete mockup/capture assets')
})

test('native arithmetic, unit conversion, progress and week boundaries', () => {
  for (const [expr, answer] of [['(48 + 12) × 3', 180], ['2,5 ÷ 2', 1.25], ['--1', 1], ['1 / 0', null],
    ['2(3)', null], ['4*(2+3)', 20], ['globalThis', null], ['('.repeat(100), null], ['<img>', null]]) {
    assert.equal(calculate(expr), answer)
  }
  assert.equal(convert('20', 5, false), 68)
  assert.equal(convert('68', 5, true), 20)
  assert.ok(Math.abs(convert('2,54', 3, false) - 1) < 1e-9)
  assert.ok(Number.isNaN(convert('abc',0,false)))
  const now = new Date(2027, 0, 4, 12).getTime()
  assert.equal(elapsed(now, 'day'), .5)
  const week = weekFor(now, -1)
  assert.equal(week.days[0].getDay(), 1)
  assert.equal(week.days[0].getDate(), 28)
})

test('font assets, local licences and safe branding SVG', () => {
  assert.equal(readdirSync(resolve(dist, 'assets')).filter(name => name.endsWith('.woff2')).length, 2)
  assert.doesNotMatch(read('Prague.svg'), /<script|onload=|<foreignObject|href="https?:/i)
  assert.match(read('Manrope-LICENSE.txt'), /SIL Open Font License/)
  assert.match(read('MPL-2.0.txt'), /Mozilla Public License Version 2\.0/)
})
