// SPDX-License-Identifier: MPL-2.0
import React from 'react'
import { Icon } from './icons.jsx'

const names = ['timer', 'clock', 'calendar', 'note', 'calc', 'units', 'progress']

// These static examples deliberately use no account, location or system time.
function Example({ c, name }) {
  switch (name) {
    case 'timer':
      return <><div className="time"><b>18:24</b><span>25 {c.minute}</span></div><div className="meter" /></>
    case 'clock':
      return <div className="time"><b>16:41</b><span>{c.clock}<br />{c.today}</span></div>
    case 'calendar':
      return <><div className="month">{c.month}</div><div className="week">
        {c.days.map((day, i) => <span key={day}>{day}<strong>{14 + i}</strong></span>)}
      </div></>
    case 'note':
      return <div className="note">{c.draft}</div>
    case 'calc':
      return <div className="calculation"><span>864 ÷ 3</span><b>288</b></div>
    case 'units':
      return <div className="unit">{c.unitLabels.map((label, i) =>
        <div key={label}>{label}<b>{i ? '20' : '72'}</b></div>
      )}</div>
    case 'progress':
      return <><div className="time"><b>72%</b><span>{c.period}</span></div><div className="meter" /></>
  }
}

export function Widgets({ c }) {
  return <section className="widgets wrap" id="widgets" data-show="" aria-labelledby="widgets-heading">
    <div className="widget-selector">
      <h2 id="widgets-heading">{c.widgetTitle}</h2>
      <p>{c.widgetIntro}</p>
      <fieldset className="choices">
        <legend className="sr">{c.widgetChoice}</legend>
        {names.map((name, i) =>
          <label className="choice" key={name}>
            <input className="sr" name="widget" type="radio" value={name}
              defaultChecked={!i} aria-describedby={'info-' + name} />
            <span><Icon name={name} />{c.widgets[i][0]}</span>
          </label>
        )}
      </fieldset>
    </div>
    <div className="widget-panes" aria-live="polite">
      {names.map((name, i) => <figure key={name} className={'pane ' + name}>
        <div className="widget-model" aria-hidden="true">
          <span className="widget-label">{c.widgets[i][0]}</span>
          <Example c={c} name={name} />
        </div>
        <figcaption id={'info-' + name}>{c.widgets[i][1]}</figcaption>
      </figure>)}
    </div>
  </section>
}
