# Prague settings: keep this source-only patch idempotent across prepare.py runs.
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert (root / "src").resolve() == root / "src"
def edit(path,modify):
    file=root/"src"/path
    old=file.read_bytes()
    new=modify(old.decode("utf8")).encode("utf8")
    if old!=new:
        snap=root/"logs"/("base-"+file.name)
        if not snap.exists(): snap.write_bytes(old)
        file.write_bytes(new)
def icons(s):
    for variant in ["happy","concerned"]:
        s=s.replace(f"chrome://global/skin/illustrations/kit-{variant}.svg","chrome://branding/content/about-logo.svg")
    assert s.count("chrome://branding/content/about-logo.svg")==2
    return s.replace('imagedisplay: "cover"','imagedisplay: "padded"')
edit("browser/components/preferences/config/default-browser.mjs",icons)
def prefs(s):
    if 'pref("intl.locale.requested"' not in s:
        s+='pref("intl.locale.requested", "ru,en-US");\n'
    return s
edit("browser/branding/prague/pref/firefox-branding.js",prefs)
def css(s):
    marker='/* Prague: graphite system pages */'
    return s.split(marker)[0].rstrip()+'\n\n'+marker+'''
@media (forced-colors: none) {
  :root:not([lwtheme]) {
    --color-accent-primary: light-dark(#263332, #ecf0ed);
    --color-accent-primary-hover: light-dark(#1d2827, #dbe1de);
    --color-accent-primary-active: light-dark(#111716, #c7d2ce);
    --color-accent-primary-selected: var(--color-accent-primary-active);
    --text-color-accent-primary-selected: light-dark(#fff, #131516);
    --button-text-color-primary: light-dark(#fff, #131516);
    --button-background-color-primary: var(--color-accent-primary);
    --button-background-color-primary-hover: var(--color-accent-primary-hover);
    --button-background-color-primary-active: var(--color-accent-primary-active);
    --link-color: light-dark(#275956, #b7d4cc);
    --focus-outline-color: light-dark(#224d48, #cedfda);
  }
}
'''
edit("toolkit/themes/shared/in-content/common-shared.css",css)
print("Prague settings source prepared")
def preferences(s):
    for key in ("sidebar.verticalTabs.dragToPinPromo.dismissed", "browser.privacySegmentation.createdShortcut", "browser.shell.customIcon.perUserStartMenuShortcutCreated"):
        if f'pref("{key}"' not in s:
            s+=f'pref("{key}", true);\n'
    return s
edit("browser/branding/prague/pref/firefox-branding.js",preferences)
def nav(s):
    return s.rstrip()+'''
@media (forced-colors: none) {
  #categories > html|moz-page-nav-button {
    --page-nav-button-background-color-selected: light-dark(#dde4e4, #34393e);
    --page-nav-button-text-color-selected: light-dark(#172023, #fafafa);
    --page-nav-button-border-radius: 9px;
  }
}
'''
edit("toolkit/themes/shared/in-content/common-shared.css",nav)
edit("browser/base/content/appmenu-viewcache.inc.xhtml",lambda s:s.replace("chrome://browser/content/kit-signed-out.svg","chrome://branding/content/about-logo.svg"))
edit("browser/components/preferences/config/aiFeatures.mjs",lambda s:s.replace("chrome://browser/skin/preferences/fox-ai.svg","chrome://branding/content/about-logo.svg"))
edit("browser/components/preferences/config/account-sync.mjs",lambda s:s.replace("chrome://browser/skin/preferences/mozilla-logo.svg","chrome://browser/skin/fxa/avatar-empty.svg"))
def landing(s):
    start='    <!-- Prague: local handoff -->'
    end='    <!-- Prague: end handoff -->'
    if start in s: s=s.split(start)[0]+s.split(end)[1].lstrip('\r\n')
    marker='    <div id="root"></div>'
    assert marker in s
    return s.replace(marker,marker+'\n'+start+'''
    <style>
      #prague-home {
        display: grid; justify-items: center; align-content: center; min-height: 100dvh;
        width: 100%; padding: 0 1.5rem 8dvh; box-sizing: border-box;
        background: light-dark(#f4f5f3, #141619); color: light-dark(#17191a,#f4efe5);
        font-family: "Segoe UI Variable Display","Segoe UI",sans-serif;
      }
      #root:empty {display:none}
      #root:not(:empty) ~ #prague-home {display:none}
      #prague-home .wordmark {display:flex; align-items:center; gap:16px; margin-bottom:34px; font-size:clamp(34px, 6vw, 54px); font-weight:600; letter-spacing:-.05em; line-height:1.1;}
      #prague-home .wordmark img {width:1.23em; height:1.23em}
      #prague-home content-search-handoff-ui {
        display:flex; width:min(600px, 100%); height:54px;
        --content-search-handoff-ui-background-color:light-dark(#fff,#202327);
        --content-search-handoff-ui-color:light-dark(#151716,#f2f2f2);
        --content-search-handoff-ui-border-radius:16px;
        --content-search-handoff-ui-unfocused-border-color:light-dark(#d9ddda,#383d41);
        --content-search-handoff-ui-fakefocus-border-color:light-dark(#394c44,#b1c3b9);
      }
    </style>
    <main id="prague-home">
      <div class="wordmark"><img src="chrome://branding/content/about-logo.svg" alt="" />Prague</div>
      <content-search-handoff-ui></content-search-handoff-ui>
    </main>
    <script type="module" src="chrome://browser/content/contentSearchHandoffUI.mjs"></script>
'''+end)
for suffix in ("","-noscripts","-debug"):
    edit("browser/extensions/newtab/prerendered/activity-stream"+suffix+".html",landing)
