// SPDX-License-Identifier: MPL-2.0
import React from 'react'
import { copy as c } from './copy.mjs'
import { L } from './language.jsx'
import { Icon } from './icons.jsx'

// Both languages share a stable frame. Each asset is a native clean-profile
// capture from Prague, not a re-creation of the browser in HTML.
export function Screen({ name, description, hero = false, priority = false }) {
  return ['ru', 'en'].map((lang, i) => {
    const url = './captures/' + lang + '-' + name + '.webp'
    return <a className="shot" lang={lang} key={lang} href={url} data-expand=""
      aria-label={c.enlarge[i] + ': ' + description[i]}>
      <img alt={description[i]} src={url} width={hero ? 1440 : undefined}
        height={hero ? 900 : undefined} loading={priority ? 'eager' : 'lazy'}
        decoding="async" fetchPriority={priority ? 'high' : 'low'} />
      <span className="zoom"><Icon name="expand" size={17}/>{hero && c.enlarge[i]}</span>
    </a>
  })
}

export function Intro() {
  return <div className="hero" data-place="">
    <div className="wrap intro">
      <h1>Prague<L text={c.heading} /></h1>
      <div className="lead">
        <L as="p" text={c.intro} />
        <div className="links">
          <a className="primary" href="#preview"><L text={c.explore}/><Icon name="down" size={17}/></a>
          <a href="#releases"><L text={c.nav[3]}/><Icon name="down" size={16}/></a>
        </div>
      </div>
    </div>
    <div className="city">
      <img className="city-photo" src="/prague-skyline.webp" width="1440" height="960"
        fetchPriority="low" alt="" aria-hidden="true" />
      <fieldset id="preview" className="edge" data-place="">
        <L as="legend" text={c.placement} className="sr"/>
        <L as="strong" text={c.mode} />
        {c.edges.map(([key, label]) => <React.Fragment key={key}>
          <input className="sr" id={key} type="radio" name="edge" value={key} defaultChecked={key === 'top'}/>
          <label htmlFor={key}><Icon name={key}/><L text={label} /></label>
        </React.Fragment>)}
        <div className="screens">
          {c.edges.map(([key, , alt]) => <div className={'pane ' + key} key={key}>
            <Screen name={key} description={alt} hero priority={key === 'top'}/>
          </div>)}
        </div>
        <L text={c.capture} className="caption" />
      </fieldset>
    </div>
  </div>
}

export function Lightbox() {
  return <dialog aria-labelledby="shot-name">
    <div className="viewer">
      <header>
        <strong id="shot-name"></strong>
        <button type="button" className="ratio" aria-pressed="false"><span>1:1</span><L text={['Вписать', 'Fit']}/></button>
        <button type="button" className="close"><L text={c.close}/><Icon name="close" size={18}/></button>
      </header>
      <div className="viewer-body" tabIndex={0}><img alt="" /></div>
    </div>
  </dialog>
}
