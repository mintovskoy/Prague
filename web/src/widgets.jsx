/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this file,
 * You can obtain one at http://mozilla.org/MPL/2.0/. */

// Elements and styling adapted from stage-dock/widgets/Prague.jsx. Native
// HTML selects replace the desktop-specific popovers. Interactive demo state
// lives only in this document, not in browser profiles or on the network.
import React from 'react'
import { L, labLabels, useAltAttr } from './language.jsx'
import { copy as c } from './copy.mjs'
import { captions, icons, minutes, locations, units } from './prague-primitives.mjs'

const widgetKeys = { focus: 'f', clock: 'c', week: 'w', draft: 'n', calculator: 'a', converter: 'u', progress: 'p' }
const t = key => labLabels({ru: captions.ru[key], en: captions.en[key]})

function Symbol({ name }) {
  return <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"
    fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
    <path d={icons[name]}/>
  </svg>
}

function Action({ action, label, glyph, primary = false }) {
  const attributes = useAltAttr('aria-label', t(label))
  return <button type="button" className={'pg-action' + (primary ? ' pg-primary' : '')}
    disabled data-enable="" data-action={action} {...attributes}>
    <Symbol name={glyph}/>
  </button>
}

function Select({ name, label, initial, choices }) {
  const attributes = useAltAttr('aria-label', t(label))
  return <select data-control={name} data-enable="" defaultValue={initial} disabled {...attributes}>
    {choices.map(([value, description]) => <L key={value} as="option" value={value} text={description}/>)}
  </select>
}

function Card({ kind, title, children }) {
  const name = useAltAttr('aria-label', title)
  return <article className={'pg-card pg-' + kind} data-card={kind} {...name}>{children}</article>
}

function Focus({ title }) {
  const name = useAltAttr('aria-label', title)
  return <Card kind="focus" title={title}>
    <div className="pg-row">
      <L text={t('focus')} data-timer-label=""/>
      <Select name="duration" label="duration" initial={25}
        choices={minutes.map(n => [n, t('min').map(unit => n + ' ' + unit)])}/>
    </div>
    <div className="pg-split">
      <time role="timer">25:00</time>
      <div className="pg-actions">
        <Action action="reset-timer" glyph="reset" label="restart"/>
        <Action action="toggle-timer" glyph="play" label="go" primary/>
      </div>
    </div>
    <progress max="1500" value="0" {...name}/>
  </Card>
}

function Clock({ title }) {
  return <Card kind="clock" title={title}>
    <div className="pg-row">
      <Select name="zone" label="clockZone" initial="Europe/Prague"
        choices={locations.map(([key, ru, en]) => [key, ru ? [ru, en] : t('here')])}/>
      <Select name="hours" label="hour12" initial="24" choices={[[24,['24 ч','24h']], [12,['12 ч','12h']]]}/>
    </div>
    <div className="pg-split">
      <div className="pg-clock-body">
        <time><span>--:--</span><small></small></time>
        <div className="pg-date"></div>
      </div>
      <svg className="pg-dial" aria-hidden="true" viewBox="-32 -32 64 64" fill="none"
        stroke="currentColor" strokeLinecap="round">
        <circle r="31" opacity=".21"/>
        {Array.from({length: 12}, (_, i) =>
          <path key={i} transform={'rotate(' + i * 30 + ')'} d={i % 3 ? 'M0 -26v1' : 'M0 -27v4'}
            opacity={i % 3 ? '.5' : '.94'} strokeWidth="1.5"/>)}
        <path d="M0 1v-15" strokeWidth="3.2" data-hand="hours"/>
        <path d="M0 3v-24" strokeWidth="2" data-hand="minutes"/>
        <circle r="1.9" fill="currentColor"/>
      </svg>
    </div>
  </Card>
}

function Week({ title }) {
  const date = useAltAttr('aria-label', t('back'))
  return <Card kind="week" title={title}>
    <div className="pg-row">
      <button type="button" disabled data-enable="" className="pg-month" data-action="this-week" {...date}>—</button>
      <div className="pg-actions">
        <Action action="previous-week" glyph="prev" label="prev"/>
        <Action action="next-week" glyph="next" label="next"/>
      </div>
    </div>
    <div className="pg-dates">
      {Array.from({length: 7}, (_, i) => <time key={i}><span></span><b>—</b></time>)}
    </div>
  </Card>
}

function Draft({ title }) {
  const hint = useAltAttr('placeholder', t('write'))
  return <Card kind="draft" title={title}>
    <div className="pg-row">
      <L text={title}/>
      <Action action="clear-draft" glyph="trash" label="clear"/>
    </div>
    <textarea aria-labelledby="lab-n-label" data-control="draft" data-enable="" disabled
      dir="auto" rows="2" autoComplete="off" spellCheck={false} maxLength={4096} {...hint}/>
    <L as="small" text={t('ephemeral')}/>
  </Card>
}

function Calculator({ title }) {
  const field = useAltAttr('aria-label', t('expression'))
  const result = useAltAttr('aria-label', t('result'))
  return <Card kind="calculator" title={title}>
    <div className="pg-row">
      <L text={title}/>
      <Action action="clear-calculator" glyph="reset" label="clear"/>
    </div>
    <input type="text" data-enable="" disabled data-control="expression" dir="ltr" spellCheck={false}
      autoComplete="off" maxLength={96} placeholder="(48 + 12) × 3" {...field}/>
    <output {...result}>—</output>
  </Card>
}

function Converter({ title }) {
  const field = useAltAttr('aria-label', t('value'))
  const result = useAltAttr('aria-label', t('result'))
  return <Card kind="converter" title={title}>
    <div className="pg-row">
      <Select name="units" label="units" initial={5} choices={units[0][0].map((_, i) =>
        [i, units.map(([from, to]) => from[i] + ' → ' + to[i])])}/>
      <Action action="swap-units" glyph="swap" label="swap"/>
    </div>
    <input type="text" inputMode="decimal" defaultValue="20" data-enable="" disabled data-control="convert"
      dir="ltr" maxLength={18} autoComplete="off" spellCheck={false} {...field}/>
    <output {...result}><span>68</span> <small>°F</small></output>
  </Card>
}

function Progress({ title }) {
  const name = useAltAttr('aria-label', title)
  return <Card kind="progress" title={title}>
    <div className="pg-row">
      <L text={t('passed')}/>
      <Select name="period" label="period" initial="year" choices={['day','month','year'].map(v => [v,t(v)])}/>
    </div>
    <div className="pg-split"><b>—</b><small></small></div>
    <progress max="1" value="0" {...name}/>
  </Card>
}

const cardView = { focus: Focus, clock: Clock, week: Week, draft: Draft,
  calculator: Calculator, converter: Converter, progress: Progress }

export function Widgets() {
  return <section id="widgets" className="wrap widgets" aria-labelledby="widget-heading" data-place="">
    <div className="pair" data-show="">
      <L as="h2" text={c.widgetTitle} id="widget-heading"/>
      <L as="p" text={c.widgetIntro}/>
    </div>
    <fieldset className="widget-lab" data-place="">
      <L as="legend" text={c.widgetChoice} className="sr"/>
      {c.widgets.map(([key, title], i) => <React.Fragment key={key}>
        <input className="sr" type="radio" id={'lab-' + widgetKeys[key]} name="widget" value={key} defaultChecked={i === 0}/>
        <label htmlFor={'lab-' + widgetKeys[key]}><L text={title} id={'lab-' + widgetKeys[key] + '-label'}/></label>
      </React.Fragment>)}
      <div id="prague-deck" className="examples">
        {c.widgets.map(([key, title, description]) => {
          const Widget = cardView[key]
          return <div className={'example ' + key} key={key} data-demo={key}>
            <Widget title={title}/>
            <L as="p" className="widget-detail" text={description}/>
          </div>
        })}
        <L as="p" className="widget-local" text={c.widgetLocal}/>
        <noscript><L as="p" className="widget-noscript" text={c.enableJS}/></noscript>
      </div>
    </fieldset>
  </section>
}
