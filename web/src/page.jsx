// SPDX-License-Identifier: MPL-2.0
import React from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { Brand, Icon } from './icons.jsx'
import { copy, repository } from './copy.mjs'
import { Demo } from './window.jsx'
import { Widgets } from './widgets.jsx'

function Top({ c }) {
  const ru = c.lang === 'ru'
  return <header id="top" className="wrap site-top">
    <a href="#content" className="skip">{c.skip}</a>
    <a href="#top" aria-label={c.home}><Brand /></a>
    <nav aria-label={c.menu}>
      {['widgets', 'privacy', 'releases'].map((id, i) => <a key={id} href={'#' + id}>{c.nav[i]}</a>)}
    </nav>
    <div className="actions">
      <a href={ru ? './en.html' : './index.html'} className="language"
        lang={ru ? 'en' : 'ru'} hrefLang={ru ? 'en' : 'ru'} aria-label={c.other}>
        {ru ? 'EN' : 'RU'}
      </a>
      {repository && <a className="source" href={repository} rel="noreferrer"><Icon name="code" /> GitHub</a>}
    </div>
  </header>
}

function Privacy({ c }) {
  return <section id="privacy" className="privacy" aria-labelledby="privacy-heading">
    <div className="wrap pair" data-show="">
      <div><h2 id="privacy-heading">{c.privacy}</h2><p>{c.privacyIntro}</p></div>
      <div className="questions">
        {c.details.map(([heading, description], i) =>
          <details key={heading} open={i === 0}>
            <summary>{heading}<Icon name="plus" size={24} /></summary>
            <p>{description}</p>
          </details>
        )}
      </div>
    </div>
  </section>
}

function Releases({ c }) {
  const builds = [['Windows', 'x64', c.testing], ['Linux', 'x64', c.planned], ['macOS', 'Apple Silicon', c.planned]]
  return <section id="releases" className="wrap releases pair" aria-labelledby="releases-heading" data-show="">
    <div>
      <h2 id="releases-heading">{c.versionsTitle}</h2>
      <p>{c.availability}</p>
      {repository && <a href={repository} className="code" rel="noreferrer"><Icon name="code" />{c.source}</a>}
    </div>
    <table aria-labelledby="releases-heading">
      <thead><tr>{[c.platform, c.arch, c.status].map(label => <th key={label} scope="col">{label}</th>)}</tr></thead>
      <tbody>{builds.map(([platform, arch, status]) => <tr key={platform}>
        <th scope="row">{platform}</th><td>{arch}</td><td>{status}</td>
      </tr>)}</tbody>
    </table>
  </section>
}

function Bottom({ c }) {
  return <footer className="wrap site-bottom">
    <a href="#top" aria-label={c.home}><Brand /></a>
    <a href="./MPL-2.0.txt">MPL 2.0</a>
    <a href="./Manrope-LICENSE.txt">{c.credits}</a>
    <a href="#top">{c.up}</a>
  </footer>
}

function Page({ c }) {
  return <>
    <Top c={c} />
    <main id="content" tabIndex={-1}>
      <Demo c={c} />
      <Widgets c={c} />
      <Privacy c={c} />
      <Releases c={c} />
    </main>
    <Bottom c={c} />
  </>
}

export function render(language) {
  return renderToStaticMarkup(<Page c={copy[language]} />)
}
