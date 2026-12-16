"""Prague desktop: local settings hub, navigation, and neutral in-product art.
Applies to the unpacked 162.0.1 sources before building a candidate. Keep the old
package intact and preserve native security controls, local data, and licenses.
"""
import json
import re
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]
assert (ROOT / "src").resolve() == ROOT / "src"
SRC = ROOT / 'src'
UI = ROOT / 'ui'
B = SRC / 'browser'
C = B / 'components'
S = C / 'sidebar'
P = C / 'preferences'
T = SRC / 'toolkit'
THEME = B / 'themes/shared'
BRAND = B / 'branding/prague'
MARK = "/* Prague Desktop: local UI */"
def patch(file, f):
    original = file.read_bytes()
    after = f(original.decode("utf-8-sig").replace('\r\n','\n')).encode("utf-8")
    if original != after:
        base = ROOT / 'logs/refresh-base' / file.relative_to(ROOT)
        if not base.is_file():
            base.parent.mkdir(exist_ok=True, parents=True)
            base.write_bytes(original)
        file.write_bytes(after)
        print("Updated", file.relative_to(ROOT))
def sub(s, a, b):
    if b and b in s: return s
    if a not in s: raise ValueError(f"No match: {a!r}")
    return s.replace(a,b,1)
def css(file, additions):
    patch(file, lambda s: s.split(MARK)[0].rstrip()+'\n\n'+MARK+'\n'+additions.strip()+'\n')
def add_ftl(s, key, value):
    pattern = r'(?m)^'+re.escape(key)+r' =[^\n]*(?:\n[ \t][^\n]*)*'
    text = (key+' = '+value).replace(" = \n"," =\n")
    if not re.search(pattern,s): return s.rstrip()+'\n'+text+'\n'
    return re.sub(pattern,lambda _:text,s,count=1)

# The app's own policy, never the Windows installation or a user's prefs.
policy=ROOT/'config/policies.json'
data=json.loads(policy.read_text(encoding='utf-8-sig'))
data["policies"]["DisableAccounts"]=True
for target in [B/"app/distribution/policies.json"]:
    patch(target,lambda _:json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def defaults(s):
    for key,value in [('identity.fxaccounts.enabled','false'),('browser.resourceMonitor.enabled','true')]:
        line = f'pref("{key}", {value});'
        if line not in s:
            assert f'"{key}"' not in s
            s=s.rstrip()+'\n'+line+'\n'
    return s
patch(BRAND/'pref/firefox-branding.js',defaults)
# Hide even an old profile's serialized "syncedtabs" tool; _canShow consults
# visible before restoring a sidebar, not just on rendering new sidebar tools.
patch(S/'browser-sidebar.js',lambda s:sub(s,'name: "syncedtabs",','''name: "syncedtabs",
          visible: Services.prefs.getBoolPref("identity.fxaccounts.enabled", false),'''))
patch(S/'SidebarManager.sys.mjs',lambda s:s.replace('opentabs,bookmarks,aichat,history,syncedtabs,passwords','opentabs,bookmarks,history,passwords,resourcemonitor'))
patch(B/'base/content/main-popupset.inc.xhtml',lambda s:s.replace('''    <menuseparator/>
    <menuitem data-l10n-id="synced-tabs-context-connect-another-device"
              id="sidebar-opentabs-connect-another-device"/>
''',''))
patch(S/'sidebar-history.mjs',lambda s:s.replace('''      type="vibrant"
      imageSrc="chrome://browser/skin/sidebar/kit-history-import.svg"
''',''))
patch(C/'aboutlogins/content/aboutLogins.html',lambda s:re.sub(r'(?m)^ +<li data-l10n-id="login-intro-instructions-fxa(?:2|-settings)"></li>\n','',s))
css(C/'aboutlogins/content/aboutLogins.css','''fxaccounts-button { display: none !important; }''')
css(S/'sidebar.css','''
fxview-empty-state::part(container) { padding-block-start: clamp(20px, 7vh, 62px); }
fxview-empty-state::part(image-container) { max-width: 130px; margin-inline: auto; }
@media (forced-colors: none) {
  :root {
    --color-accent-primary: light-dark(#265548,#bdd8cf);
    --focus-outline-color: light-dark(#27564a,#c4dcd1);
    --link-color: light-dark(#225143,#c3ddd3);
    --color-accent-primary-selected: light-dark(#264138,#e7ede9);
  }
}
''')
css(T/'components/satchel/megalist/content/megalist.css','''
.no-logins-card-content > img, .reauth-card-content > img {
  width: min(128px, 100%); height: auto; margin-inline: auto;
}
''')
# Reuse original controls. New menu actions open only built-in, local documents.
patch(B/'base/content/appmenu-viewcache.inc.xhtml',lambda s:sub(s,'      <toolbarbutton id="appMenu-settings-button"', '''      <toolbarbutton id="appMenu-prague-keys" class="subviewbutton"
                     data-l10n-id="prague-menu-keys"/>
      <toolbarbutton id="appMenu-prague-unloads" class="subviewbutton"
                     data-l10n-id="prague-menu-unloads"/>
      <toolbarbutton id="appMenu-settings-button"'''))
patch(C/'customizableui/content/panelUI.js',lambda s:sub(s,'      case "appMenu-settings-button":','''      case "appMenu-prague-keys":
        openTrustedLinkIn("about:keyboard", "tab");
        break;
      case "appMenu-prague-unloads":
        openTrustedLinkIn("about:unloads", "tab");
        break;
      case "appMenu-settings-button":'''))
css(THEME/'customizableui/panelUI-shared.css','''
#appMenu-fxa-status2, #appMenu-fxa-sign-in-promo, #appMenu-fxa-separator,
#fxa-toolbar-menu-button, #menu_tabsSidebar, #sidebar-switcher-tabs, .sync-ui-item {
  display: none !important;
}
#appMenu-prague-keys { list-style-image: url("chrome://global/skin/icons/edit-outline.svg"); }
#appMenu-prague-unloads { list-style-image: url("chrome://global/skin/icons/performance.svg"); }
@media (forced-colors: none) {
  :root:not([lwtheme]) {
    --focus-outline-color: light-dark(#25473e,#b7d6ce);
    --color-accent-primary: light-dark(#244b42,#c9ded7);
    --color-accent-primary-selected: light-dark(#21483e,#c6ded6);
    --text-color-accent-primary-selected: light-dark(#fff,#101917);
    --toolbarbutton-icon-fill-attention: light-dark(#275449,#b7d7cc);
    --urlbarView-highlight-background: light-dark(#e2ece8,#2e3938);
    --urlbarView-highlight-color: light-dark(#101715,#eff6f2);
    --arrowpanel-background: light-dark(#fafbf9,#1d2023);
    --arrowpanel-border-color: light-dark(#d4dad7,#363b40);
    --arrowpanel-border-radius: 13px;
    --arrowpanel-menuitem-border-radius: 7px;
    --toolbar-field-focus-border-color: light-dark(#46665e,#a4c1b8);
  }
}
''')
# Keep the MPL notice on every upstream vector being replaced.
art = {
    'history':'''<rect x="22" y="22" width="106" height="76" rx="11" fill="#6e8279" fill-opacity=".11" stroke="#84948e" stroke-width="2"/>
    <path d="M23 40h104M38 54h36m-36 12h52M38 78h24" stroke="#82958c" stroke-width="2.6"/>
    <path d="M34 31h1m7 0h1m7 0h1" stroke="#82948a" stroke-width="3"/>
    <circle cx="111" cy="79" r="26" fill="#26332f" stroke="#a9beb5" stroke-width="2.5"/>
    <path d="M111 63v16l11 7" stroke="#f1f0e7" stroke-width="3.4"/>''',
    'passwords':'''<g transform="rotate(-8 76 56)">
      <rect x="23" y="24" width="105" height="66" rx="12" fill="#8aa096" fill-opacity=".10" stroke="#82958c" stroke-width="2.4"/>
      <path d="M37 44h19m-19 29h37" stroke="#82958c" stroke-width="2.6"/>
      <path d="M38 59h1m9 0h1m9 0h1m9 0h1m9 0h1" stroke="#82958c" stroke-width="4"/>
    </g>
    <path d="M97 67V55a14 14 0 0 1 28 0v12" stroke="#a5beb4" stroke-width="5"/>
    <rect x="87" y="63" width="48" height="39" rx="8" fill="#26332f" stroke="#a9beb5" stroke-width="2.5"/>
    <path d="M111 80v8" stroke="#f0f2e9" stroke-width="3.5"/><circle cx="111" cy="79" r="4" fill="#f0f2e9"/>''',
    'tabs':'''<rect x="44" y="18" width="89" height="66" rx="9" stroke="#8ca197" stroke-width="2.2" fill="#82958c" fill-opacity=".10"/>
    <rect x="23" y="38" width="90" height="66" rx="9" fill="#293732" stroke="#9fb6ac" stroke-width="2.3"/>
    <path d="M24 55h89M36 47h1m8 0h1m8 0h1M39 70h44M39 82h29" stroke="#cadaD2" stroke-width="2.5"/>''',
    'extensions':'''<path d="M43 38h23a14 14 0 1 1 28 0h21v20a14 14 0 1 1 0 28v14H43V80a14 14 0 1 0 0-28Z" fill="#82958c" fill-opacity=".15" stroke="#8ba197" stroke-width="3"/>''',
}
def draw(s,kind):
    header=s.partition('<svg')[0]
    return header+'''<svg xmlns="http://www.w3.org/2000/svg" width="156" height="120" viewBox="0 0 156 120" fill="none" stroke-linecap="round" stroke-linejoin="round">
    '''+art[kind]+'\n</svg>\n'
for f in (THEME/'sidebar').glob('kit-*.svg'):
    patch(f,lambda s:draw(s,'history' if 'history' in f.name else 'tabs'))
for f in (THEME/'addons').glob('extensions-panel-empty*.svg'):
    patch(f,lambda s:draw(s,'extensions'))
for name in ['history-empty','synced-tabs-empty','synced-tabs-error']:
    patch(C/f'firefoxview/content/{name}.svg',lambda s:draw(s,'history' if 'history' in name else 'tabs'))
patch(T/'components/satchel/megalist/content/icons/cpm-fox-illustration.svg',lambda s:draw(s,'passwords'))
patch(THEME/'sidebar/firefox.svg',lambda s:s.partition('<svg')[0]+'''<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><path fill="context-fill" d="M3 1h6a5 5 0 0 1 0 10H7l3.7-3.5A2 2 0 0 0 9 4H6v9l-3 2Z"/></svg>
''')
for f in [P/'preferences.js',P/'preferences.xhtml',P/'config/browser-icon.mjs',P/'config/appearance.mjs',P/'config/languages.mjs',B/'base/content/aboutRestartRequired.xhtml']:
    if f.exists():
        patch(f,lambda s:re.sub(r'chrome://(?:browser/skin/sidebar/firefox|global/skin/illustrations/kit-(?:holding-lock|confetti|sad|happy|concerned))\.svg','chrome://branding/content/about-logo.svg',s))


# Keep the upstream pane identifier so all deep links and back/forward history
# still work; the only controls in the landing pane now concern this machine.
def settings_js(s):
    s=s.replace('groupIds: ["updates", "support", "newsletter"]','groupIds: ["updates", "support"]')
    s=s.replace('visible: () => NimbusFeatures.moreFromMozilla.getVariable("enabled"),','visible: () => false,')
    s=re.sub(r'(l10nId: "account-sync-section",\n    iconSrc: )".+?",\n    groupIds: \[[\s\S]+?\],',r'''\1"chrome://global/skin/icons/settings.svg",
    groupIds: ["defaultBrowserSync", "importBrowserData", "profiles", "backup"],''',s)
    assert 'groupIds: ["defaultBrowserSync", "importBrowserData", "profiles", "backup"]' in s
    s=sub(s,"  categories.currentView = currentView;",'''  categories.currentView = currentView;
  document.getElementById("prague-actions").hidden = category != "paneSync";''')
    return s
patch(P/'preferences.js',settings_js)
patch(P/'config/about-firefox.mjs',lambda s:s.replace('supportPage: "preferences",','controlAttrs: { href: "about:support" },').replace('href: "https://connect.mozilla.org/",','href: "about:license",'))
def settings_nav(s):
    src=s[s.index('      <html:moz-page-nav-button id="category-general"'):s.index('      <!-- Hidden sub-page entries')]
    controls={k:v for v,k in re.findall(r'(?ms)(^      <html:moz-page-nav-button id="category-([^"]+)".*?</html:moz-page-nav-button>)',src)}
    groups=[('work',['general','sync','appearance','tabs-browsing','home','search','downloads']),
            ('safety',['privacy','passwords-autofill','permissions-data']),
            ('system',['languages','accessibility','ai-features','experimental','about-firefox','more-from-mozilla'])]
    assert set(controls) == {key for _,keys in groups for key in keys}, controls.keys()
    controls['sync']=controls['sync'].replace('chrome://browser/skin/fxa/avatar-empty.svg','chrome://global/skin/icons/settings.svg')
    blocks=[]
    for title,names in groups:
        if title=='safety':
            blocks.append('      <html:hr class="nav-separator" id="nav-separator" role="presentation" />')
        blocks.append(f'      <html:span class="prague-group" data-l10n-id="prague-nav-{title}" role="presentation" />')
        blocks.extend(controls[name] for name in names)
    # Include existing group label on repeat applications, not twice.
    s=re.sub(r'(?m)^      <html:span class="prague-group" data-l10n-id="prague-nav-work" role="presentation" />\n','',s)
    s=s.replace(src,'\n'.join(blocks)+'\n\n')
    s=s.replace('        support-page="preferences"\n        iconsrc="chrome://global/skin/icons/help.svg"','        href="about:support"\n        iconsrc="chrome://global/skin/icons/help.svg"')
    s=re.sub(r'(?s)        <html:nav id="prague-actions".*?</html:nav>\n','',s)
    parts=['        <html:nav id="prague-actions" hidden="true" aria-labelledby="prague-actions-title">',
           '          <html:h2 id="prague-actions-title" data-l10n-id="prague-tools" />']
    for key,url,icon in [('keys','about:keyboard','global/skin/icons/edit-outline'),('processes','about:processes?groupby=tab','global/skin/icons/performance'),('unloads','about:unloads','browser/skin/open-tabs')]:
        parts.append(f'''          <html:a href="{url}" target="_blank" rel="noopener" id="prague-{key}">
            <html:img src="chrome://{icon}.svg" alt="" width="18" height="18" />
            <html:strong data-l10n-id="prague-{key}-title"/>
            <html:span data-l10n-id="prague-{key}-detail"/>
          </html:a>''')
    parts.append('        </html:nav>')
    return s.replace('        <vbox id="mainPrefPane">','\n'.join(parts)+'\n        <vbox id="mainPrefPane">')
patch(P/'preferences.xhtml',settings_nav)
css(THEME/'preferences/preferences.css',(UI/'preferences.css').read_text(encoding='utf8'))
# Clear, non-promotional copy in both locales. Never call the fork a Mozilla
# product; keep the CA program, engine, license and actual import sources intact.
for ru in (False,True):
    loc = ROOT/'l10n/ru' if ru else SRC
    br = loc/'browser/browser' if ru else loc/'browser/locales/en-US/browser'
    tk = loc/'toolkit/toolkit' if ru else loc/'toolkit/locales/en-US/toolkit'
    dom = loc/'dom/chrome' if ru else loc/'dom/locales/en-US/chrome'
    def tr(ruString,enString): return ruString if ru else enString
    def upd(f, strings):
        def convert(s):
            for name,txt in strings.items():s=add_ftl(s,name,txt)
            return s
        patch(f,convert)
    def attr(name,txt): return f'\n    .{name} = {txt}'
    def nav(txt): return txt+attr('title',txt)
    settings={
        "account-sync-section":attr("heading",tr("На этом компьютере","On this computer")),
        "category-nav-heading":attr("heading",tr("Настройки","Settings")),
        "pane-account-sync-title2":nav(tr("Обзор","Overview")),
        "pane-home-startup-title2":nav(tr("При запуске","Home & startup")),
        "pane-accessibility-title":nav(tr("Доступность","Accessibility")),
        "pane-ai-controls-title2":nav(tr("Функции ИИ","AI controls")),
        "pane-tabs-browsing-title2":nav(tr("Вкладки и просмотр","Tabs & browsing")),
        "pane-passwords-autofill-title2":nav(tr("Пароли и автозаполнение","Passwords & autofill")),
        "pane-permissions-data-title2":nav(tr("Разрешения сайтов","Site permissions")),
        "help-button-label2":nav(tr("Диагностика","Troubleshooting")),
        "support-application-heading":attr('label',tr("Сведения о сборке","Build information"))+attr('description',tr("Технические данные и лицензии компонентов.","Technical data and component licenses.")),
        "support-get-help":attr("label",tr("Диагностика браузера","Browser diagnostics")),
        "support-share-ideas":attr("label",tr("Лицензии компонентов","Component licenses")),
        "managed-notice-nav":attr("label",tr("В Prague действуют политики браузера","Browser policies apply to Prague")),
        "is-default-browser-2":attr("message",tr("Ссылки открываются в Prague.","Links open in Prague.")),
        "is-not-default-browser-2":attr("message",tr("Сейчас ссылки открываются в другом браузере.","Links currently open in another browser.")),
        "prague-nav-work":tr("Рабочая среда","Workspace"),
        "prague-nav-safety":tr("Защита и данные","Privacy & data"),
        "prague-nav-system":tr("Система","System"),
        "prague-tools":tr("Быстрый доступ","Quick access"),
        "prague-keys-title":tr("Горячие клавиши","Keyboard shortcuts"),
        "prague-keys-detail":tr("Назначить сочетания","Customize key bindings"),
        "prague-processes-title":tr("Расход ресурсов","Resource usage"),
        "prague-processes-detail":tr("Память и процессор","Memory and CPU per tab"),
        "prague-unloads-title":tr("Выгрузка вкладок","Unload tabs"),
        "prague-unloads-detail":tr("Освободить память","Free memory manually"),
    }
    upd(br/'preferences/preferences.ftl',settings)
    upd(br/'sidebar.ftl',{'sidebar-history-import-promo':attr('message',tr("Перенесите историю из другого браузера.","Bring your history over from another browser.")),
                         'sidebar-history-import-promo-button':attr('label',tr("Импортировать","Import history"))})
    upd(br/'appmenu.ftl',{'prague-menu-keys':attr('label',settings['prague-keys-title']),
                         'prague-menu-unloads':attr('label',settings['prague-unloads-title'])})
    upd(tk/'neterror/certError.ftl',{'cert-error-mitm-mozilla':tr("Prague использует открытое хранилище корневых сертификатов Mozilla. Оно помогает проверять, что центры сертификации соблюдают требования безопасности.","Prague uses Mozilla’s open root certificate store, which helps ensure that certificate authorities follow security practices.")})
    upd(br/'newtab/onboarding.ftl',{'mr2022-onboarding-gratitude-subtitle':tr("Спасибо, что выбрали Prague.","Thank you for choosing Prague.")})
    for props in [br.parent/'chrome/overrides/appstrings.properties',dom/'appstrings.properties']:
        patch(props,lambda s:re.sub(r'(?m)^([^#\n]*=)(.*)$',lambda m:m[1]+m[2].replace("Mozilla Firefox","Prague").replace("Firefox","Prague"),s))
print("Prague local UI prepared")

# Built-in pages use trusted chrome routes. Do not pass any address from a
# document, input box or web origin to a privileged open command.
def internal_routes(s):
    marker='  // Prague: local destinations, never read URLs from the document.'
    if marker in s: s=s.split(marker)[0]+s.split('  // Prague: local routes end.\n')[1]
    return s.replace('  Preferences.forceEnableInstantApply();','''  Preferences.forceEnableInstantApply();
  // Prague: local destinations, never read URLs from the document.
  for (const [id, url] of [
    ["prague-keys", "about:keyboard"],
    ["prague-processes", "about:processes?groupby=tab"],
    ["prague-unloads", "about:unloads"],
    ["helpButton", "about:support"],
  ]) {
    document.getElementById(id).addEventListener("click", event => {
      if (event.button != 0 || event.defaultPrevented) {
        return;
      }
      event.preventDefault();
      window.browsingContext.topChromeWindow.openTrustedLinkIn(url, "tab", {
        inBackground: event.ctrlKey || event.metaKey,
      });
    });
  }
  // Prague: local routes end.''',1)
patch(P/'preferences.js',internal_routes)
# Neutral controls for default new tabs; keep the user's own theme/wallpaper.
for suffix in ("","-noscripts","-debug"):
    def home(s):
        frag='''    <!-- Prague: home controls -->
    <style>
      @media (forced-colors: none) {
        #root .personalizeButtonWrapper .open-customization-button {
          --button-background-color-primary: light-dark(#e4e9e6, #292e30);
          --button-background-color-primary-hover: light-dark(#d7e1db, #384341);
          --button-background-color-primary-active: light-dark(#c4d7cc, #42534e);
          --button-text-color-primary: light-dark(#1f332b, #e5efea);
          --color-accent-primary: light-dark(#27473f, #c9dfd4);
        }
        #root .content-main .search-wrapper content-search-handoff-ui {
          --content-search-handoff-ui-unfocused-border-color: light-dark(#d7deda, #3a4041);
          --content-search-handoff-ui-fakefocus-border-color: light-dark(#35564d, #b3d2c5);
          --content-search-handoff-ui-border-radius: 16px;
          --focus-outline-color: light-dark(#35564d, #b3d2c5);
        }
        body:not([style*="wallpaper"]) #root .container:not([style]) .content-main .search-wrapper content-search-handoff-ui {
          --content-search-handoff-ui-background-color: light-dark(#ffffff, #1e2124);
          --content-search-handoff-ui-color: light-dark(#161a19, #f2f4f1);
        }
      }
      #root .nova-enabled .content-main .logo-and-wordmark-wrapper { margin-block-end: 24px; }
      #root .nova-enabled .content-main .search-wrapper .search-inner-wrapper { max-width: 580px; }
    </style>
    <!-- Prague: home controls end -->
'''
        s=re.sub(r'    <!-- Prague: home controls -->[\s\S]+?    <!-- Prague: home controls end -->\n','',s)
        return s.replace('    <!-- Prague: end handoff -->',frag+'    <!-- Prague: end handoff -->')
    patch(B/f'extensions/newtab/prerendered/activity-stream{suffix}.html',home)
for ru in (False,True):
    br = ROOT/'l10n/ru/browser/browser' if ru else SRC/'browser/locales/en-US/browser'
    upd(br/'contextual-manager.ftl',{
        'contextual-manager-passwords-no-passwords-header-2':tr('Паролей пока нет','No saved passwords'),
        'contextual-manager-passwords-no-passwords-message':tr('Добавьте пароль вручную или перенесите пароли из другого браузера.','Add a password or import saved passwords from another browser.'),
        'contextual-manager-passwords-no-passwords-get-started-message':tr('Пароли хранятся в этом профиле.','Passwords are saved in this profile.'),
    })
    upd(br/'firefoxView.ftl',{
        'firefoxview-history-empty-header-2':tr('Журнал пока пуст','No browsing history yet'),
        'firefoxview-history-empty-header':tr('Журнал пока пуст','No browsing history yet'),
        'firefoxview-history-empty-description-2':tr('Здесь появятся посещённые страницы. Что сохранять, можно выбрать в <a data-l10n-name="history-settings-url">настройках</a>.','Visited pages will appear here. Choose what to keep in <a data-l10n-name="history-settings-url">Settings</a>.'),
    })
    upd(br/'aboutLogins.ftl',{
        'about-logins-login-intro-heading-message':tr("Сохранённые пароли","Saved passwords"),
        'login-intro-description2':tr("Prague хранит пароли в зашифрованном виде в этом профиле.","Prague stores encrypted passwords in this profile."),
    })
    upd(br/'preferences/preferences.ftl',{
        'update-application-updates-managed-by-os':attr('message',tr("Тестовая сборка Prague. Обновления нужно устанавливать вручную.","Prague test build. Install updates manually.")),
    })

# The recommendations belong to the upstream catalog, NOT to Prague.
for ru in (False,True):
    tk = ROOT/'l10n/ru/toolkit/toolkit' if ru else SRC/'toolkit/locales/en-US/toolkit'
    upd(tk/'about/aboutAddons.ftl',{
        'discopane-intro3':tr('Темы меняют оформление Prague, а расширения добавляют новые возможности. Подборку составляет каталог дополнений. <a data-l10n-name="learn-more-trigger">Как отбирают расширения</a>','Themes change how Prague looks, and extensions add features. This collection is curated by the add-ons catalog. <a data-l10n-name="learn-more-trigger">How extensions are selected</a>'),
        'addon-badge-recommended4':attr('title',tr('Каталог рекомендует расширения, соответствующие его требованиям безопасности и производительности.','The catalog recommends extensions that meet its security and performance standards.')),
    })
