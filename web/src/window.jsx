// SPDX-License-Identifier: MPL-2.0
import React from 'react'
import { copy as c } from './copy.mjs'
import { L, useAltAttr } from './language.jsx'
import { Icon } from './icons.jsx'

// The web preview uses Prague's dark theme tokens and native layout. Only the
// edge controls are live. No address is accepted, no chrome API is called.
const G = ({name, children}) => <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24"
  fill="none" stroke="currentColor" strokeWidth="1.65" strokeLinecap="round"
  strokeLinejoin="round" data-glyph={name}>{children}</svg>

const Sidebar = () => <G name="sidebar"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M9 5v14"/></G>

function DotGlyphs({ kind }) {
  if (kind === 'window') return <span className="prague-glyphs sys" aria-hidden="true">
    <G name="min"><path d="M7 12h10"/></G>
    <G name="max"><rect x="7" y="7" width="10" height="10" rx="1"/></G>
    <Icon name="close" size={16}/>
  </span>
  if (kind === 'tools') return <span className="prague-glyphs extras" aria-hidden="true">
    <Icon name="star" size={16}/>
    <Icon name="ai" size={16}/>
    <Icon name="history" size={16}/>
    <Icon name="key" size={16}/>
    <Icon name="energy" size={16}/>
  </span>
  return <span className="prague-glyphs nav-glyphs" aria-hidden="true">
    <Sidebar/>
    <G name="back"><path d="M18.5 12h-13m6-6.5L5.4 12l6.1 6.5"/></G>
    <G name="forward"><path d="M5.5 12h13m-6-6.5 6.1 6.5-6.1 6.5"/></G>
    <G name="reload"><path d="M18 8a7 7 0 1 0 .4 7m.5-10.5.1 4.5-4.5-.1"/></G>
  </span>
}

function BrowserDemo() {
  const name = useAltAttr('aria-label', c.browserDemo)
  return <div className="browser-demo" role="group" {...name}>
    <div className="demo-tab-strip" aria-hidden="true">
      <span className="demo-tab">
        <img width="16" height="16" src="/Prague.svg" alt=""/>
        <L text={c.newTab}/><Icon name="close" size={12}/>
      </span>
      <span className="demo-add"><Icon name="plus" size={16}/><L text={c.newTab}/></span>
      <span className="demo-tab-search"><Icon name="tabs" size={16}/></span>
      <span className="demo-tools">
        <DotGlyphs kind="tools"/>
        <span className="demo-settings"><Icon name="gear" size={16}/></span>
      </span>
      <DotGlyphs kind="window"/>
    </div>
    <div className="demo-nav" aria-hidden="true">
      <DotGlyphs kind="nav"/>
      <div className="demo-address"><Icon name="search" size={16}/><L text={c.address}/></div>
      <Icon name="puzzle" size={16}/>
      <span className="demo-tab-search"><Icon name="tabs" size={16}/></span>
      <Sidebar/>
      <Icon name="menu" size={16}/>
      <DotGlyphs kind="window"/>
    </div>
    <div className="demo-workspace">
      <div className="pg-home">
        <div className="logo-and-wordmark" aria-label="Prague">
          <img width="62" height="62" src="/Prague.svg" alt=""/><span>Prague</span>
        </div>
        <div className="search-wrapper" aria-hidden="true">
          <Icon name="search" size={19}/><L text={c.search}/>
        </div>
      </div>
      <span className="demo-edit" aria-hidden="true"><Icon name="pencil" size={16}/></span>
    </div>
  </div>
}

export function Intro() {
  return <div className="hero" data-place="">
    <div className="wrap intro">
      <h1>Prague<L text={c.heading}/></h1>
      <div className="lead">
        <L as="p" text={c.intro}/>
        <div className="links">
          <a className="primary" href="#preview"><L text={c.explore}/><Icon name="down" size={17}/></a>
          <a href="#releases"><L text={c.nav[3]}/><Icon name="down" size={16}/></a>
        </div>
      </div>
    </div>
    <div className="city">
      <img className="city-photo" src="/prague-skyline-1280.webp"
        srcSet="/prague-skyline-640.webp 640w, /prague-skyline-1280.webp 1280w, /prague-skyline-1920.webp 1920w, /prague-skyline.webp 3840w"
        sizes="100vw" width="3840" height="2056" decoding="async"
        fetchPriority="low" alt="" aria-hidden="true"/>
      <fieldset id="preview" className="edge wrap" data-place="">
        <L as="legend" text={c.placement} className="sr"/>
        <L as="strong" text={c.mode}/>
        {c.edges.map(([key, label]) => <React.Fragment key={key}>
          <input className="sr" id={key} type="radio" name="edge" value={key} defaultChecked={key === 'top'}/>
          <label htmlFor={key}><Icon name={key}/><L text={label}/></label>
        </React.Fragment>)}
        <BrowserDemo/>
        <span className="demo-caption"><L text={c.demoBadge} className="demo-badge"/><L text={c.demoNote}/></span>
      </fieldset>
    </div>
  </div>
}
