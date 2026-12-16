// SPDX-License-Identifier: MPL-2.0
import React from 'react'
import { Icon, Brand } from './icons.jsx'

const edges = ['left', 'top', 'bottom', 'right']
const papers = ['vltava', 'fold', 'tram', 'charles']

function Options({ c }) {
  return <div className="controls">
    <fieldset className="switches">
      <legend className="sr">{c.edge}</legend>
      {edges.map((edge, i) =>
        <label className="edge" key={edge}>
          <input className="sr" type="radio" name="edge" value={edge} defaultChecked={edge === 'top'} />
          <span><Icon name={edge} />{c.edges[i]}</span>
        </label>
      )}
    </fieldset>
    <fieldset className="papers">
      <legend className="sr">{c.wallpaper}</legend>
      {papers.map((paper, i) =>
        <label className="paper" key={paper} title={c.wallpapers[i]}>
          <input className="sr" type="radio" name="paper" value={paper} defaultChecked={i === 0} />
          <span className={'swatch ' + paper}><span className="sr">{c.wallpapers[i]}</span></span>
        </label>
      )}
    </fieldset>
  </div>
}

function TabStrip({ c }) {
  return <div className="strip">
    {c.tabs.map((name, i) =>
      <div key={name} className={'tab' + (i === 0 ? ' active' : '')}>
        {i === 0 ? <img alt="" src="/Prague.svg" width="16" height="16" /> :
          <Icon name={i === 1 ? 'place' : 'map'} />}
        <span>{name}</span><Icon name="close" />
      </div>
    )}
    <Icon name="plus" />
    <div className="tools">
      {['tabs', 'star', 'clock', 'key', 'resources'].map(name => <Icon key={name} name={name} />)}
    </div>
  </div>
}

function Window({ c }) {
  return <div className="window" role="img" aria-label={c.demo}>
    <div className="window-grid" aria-hidden="true">
      <TabStrip c={c} />
      <div className="location">
        <Icon name="left" />
        <Icon name="back" /><Icon name="forward" /><Icon name="reload" />
        <span className="url"><Icon name="search" /><span className="url-full">{c.address}</span><span className="url-compact">{c.shortAddress}</span></span>
        <Icon name="menu" />
      </div>
      <span className="system">
        <Icon name="minimize" /><Icon name="maximize" /><Icon name="close" />
      </span>
      <div className="wall">
        {papers.map(name =>
          <img className={'wall-art ' + name} key={name} width="1600" height="1000" alt=""
            fetchPriority={name === 'vltava' ? 'high' : 'low'} src={'/prague-' + name + '.svg'} />
        )}
        <div className="newtab">
          <Brand />
          <span className="search"><Icon name="search" />{c.search}</span>
        </div>
        <span className="pencil"><Icon name="pen" /></span>
      </div>
    </div>
  </div>
}

export function Demo({ c }) {
  return <section className="hero wrap" aria-labelledby="main-title">
    <h1 id="main-title">{c.title}</h1>
    <p className="intro">{c.intro}</p>
    <div className="demo" data-preview="">
      <Options c={c} />
      <Window c={c} />
    </div>
  </section>
}
