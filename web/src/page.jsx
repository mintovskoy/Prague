// SPDX-License-Identifier: MPL-2.0
import React from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { Brand, Icon } from './icons.jsx'
import { copy as c, repository } from './copy.mjs'
import { L, Locale } from './language.jsx'
import { Intro } from './window.jsx'
import { Widgets } from './widgets.jsx'

function Top({ lang }) {
  const ru = lang === 'ru'
  return <header className="site-top">
    <div className="wrap bar">
      <L as="a" href="#content" className="skip" text={c.skip}/>
      <a className="home" href="#page-top"><Brand /></a>
      <nav>
        {['preview', 'privacy', 'widgets', 'releases'].map((id, i) =>
          <L as="a" key={id} href={'#' + id} text={c.nav[i]}/>)}
      </nav>
      <div className="actions">
        <a className="language" href={ru ? './en.html' : './index.html'}
          lang={ru ? 'en' : 'ru'} hrefLang={ru ? 'en' : 'ru'}
          aria-label={ru ? 'English' : 'Русский'}>{ru ? 'EN' : 'RU'}</a>
        <a className="source" href={repository} rel="noreferrer">
          <Icon name="code" size={18}/> GitHub <Icon name="external" size={12}/>
        </a>
      </div>
    </div>
  </header>
}

function Highlights() {
  return <ul className="wrap features" data-place="" data-show="">
    {c.highlights.map(([key, title, text]) => <li key={key}>
      <L as="h3" text={title}/><L as="p" text={text}/>
    </li>)}
  </ul>
}

function Protection() {
  return <section className="protection" aria-labelledby="protection-title">
    <div className="prefs-title">
      <Icon name="shield" size={21}/>
      <L as="h3" text={c.protectionHeading} id="protection-title"/>
    </div>
    <details>
      <summary>
        <L text={c.protectionMode}/>
        <L text={c.newProfile} className="protection-state"/>
        <Icon name="down" size={17}/>
      </summary>
      <L as="p" text={c.protectionExplain}/>
    </details>
    <details>
      <summary>
        <L text={c.httpsLabel}/>
        <L text={c.enabled} className="protection-state"/>
        <Icon name="down" size={17}/>
      </summary>
      <L as="p" text={c.httpsExplain}/>
    </details>
    <L as="p" className="protection-note" text={c.protectionDemo}/>
  </section>
}

function Privacy() {
  return <section id="privacy" className="privacy" aria-labelledby="privacy-heading" data-place="">
    <div className="wrap pair">
      <div data-show="">
        <L as="h2" id="privacy-heading" text={c.privacy}/>
        <L as="p" text={c.privacyIntro}/>
        <Protection/>
      </div>
      <div className="questions" data-place="">
        {c.questions.map(([question, answer], i) =>
          <details key={i} open={i === 0}>
            <summary><L text={question}/><Icon name="plus" size={20}/></summary>
            <L as="p" text={answer}/>
          </details>)}
        <a className="text-link" href={repository + '/blob/main/config/policies.json'} rel="noreferrer">
          <L text={c.privacySource}/><Icon name="external" size={15}/>
        </a>
      </div>
    </div>
  </section>
}

function Releases() {
  const builds = [['Windows', 'x64', c.testing], ['Linux', 'x64', c.planned], ['macOS', 'Apple Silicon', c.planned]]
  return <section id="releases" className="releases" aria-labelledby="releases-heading" data-place="">
    <div className="wrap pair">
      <div data-show="">
        <L as="h2" text={c.versionsTitle} id="releases-heading"/>
        <L as="p" text={c.availability}/>
        <div className="links">
          <a className="primary" href={repository} rel="noreferrer"><L text={c.source}/><Icon name="external" size={15}/></a>
          <a href={repository + '/blob/main/docs/BUILD.md'} rel="noreferrer"><L text={c.build}/><Icon name="external" size={15}/></a>
        </div>
      </div>
      <table aria-labelledby="releases-heading">
        <thead><tr>{[c.platform, c.arch, c.status].map((label,i) => <L key={i} as="th" text={label} scope="col"/>)}</tr></thead>
        <tbody>{builds.map(([platform, arch, status]) => <tr key={platform}>
          <th scope="row">{platform}</th><td>{arch}</td><L as="td" text={status}/>
        </tr>)}</tbody>
      </table>
    </div>
  </section>
}

function Bottom() {
  return <footer className="wrap site-bottom" data-place="">
    <a href="#page-top"><Brand /></a>
    <L as="p" text={c.attribution}/>
    <a href="./MPL-2.0.txt">MPL 2.0</a>
    <L as="a" href="./Manrope-LICENSE.txt" text={c.credits}/>
    <L as="a" href="./prague-photo.html" text={c.photoCredit}/>
    <a href="#page-top"><L text={c.up}/><Icon name="up" size={16}/></a>
  </footer>
}

export function render(lang) {
  return renderToStaticMarkup(<Locale.Provider value={lang === 'ru' ? 0 : 1}>
    <Top lang={lang}/>
    <main id="content" tabIndex={-1}>
      <Intro/>
      <Highlights/>
      <Privacy/>
      <Widgets/>
      <Releases/>
    </main>
    <Bottom/>
  </Locale.Provider>)
}
