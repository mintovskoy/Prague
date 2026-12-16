// SPDX-License-Identifier: MPL-2.0
import React from 'react'
import { L } from './language.jsx'
import { copy as c } from './copy.mjs'
import { Screen } from './window.jsx'

export function Widgets() {
  return <section id="widgets" className="wrap widgets" aria-labelledby="widget-heading" data-place="">
    <div className="pair" data-show="">
      <L as="h2" text={c.widgetTitle} id="widget-heading"/>
      <L as="p" text={c.widgetIntro}/>
    </div>
    <fieldset className="choice">
      <L as="legend" text={c.widgetChoice} className="sr"/>
      {c.widgets.map(([key, title], i) => <React.Fragment key={key}>
        <input className="sr" type="radio" id={key} name="widget" value={key} defaultChecked={i === 0}/>
        <label htmlFor={key}><L text={title}/></label>
      </React.Fragment>)}
      <div className="examples" aria-live="polite" data-place="">
        {c.widgets.map(([key, title, detail]) => <figure className={'example ' + key} key={key}>
          <div className="native-widget"><Screen name={key} description={title}/></div>
          <figcaption><L as="h3" text={title}/><L as="p" text={detail}/></figcaption>
        </figure>)}
      </div>
    </fieldset>
  </section>
}
