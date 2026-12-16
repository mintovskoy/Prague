"""Prague Studio, idempotent desktop UI corrections on top of Desktop.
Do not repack a running build. Browser identifiers for platform APIs stay intact.
"""
import re, json, xml.etree.ElementTree as ET
from pathlib import Path as P
from studio_art import prague_gallery

R = P(__file__).resolve().parents[1]
assert (R / "src").resolve() == R / "src"
B, T, RU = R/'src/browser', R/'src/toolkit', R/'l10n/ru'
N, A = B/'extensions/newtab', T/'mozapps/extensions'
TH = B/'themes/shared'
C = B/'components'
D = A/'default-theme'
S = '/* Prague Studio: scoped controls */'
E = '/* End Prague Studio */'

def patch(f,fn):
    old = f.read_bytes() if f.exists() else b''
    y = fn(old.decode('utf-8-sig').replace('\r\n','\n')) if callable(fn) else fn
    if f.suffix == '.svg': ET.fromstring(y)
    out = y.encode('utf8')
    if old == out: return
    bak = R/'logs/studio-base'/f.relative_to(R)
    if old and not bak.exists():
        bak.parent.mkdir(parents=True, exist_ok=True)
        bak.write_bytes(old)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(out)
    print('Updated', f.relative_to(R))
def css(f,add):
    def edit(s):
        chunk = S+'\n'+add.strip()+'\n'+E
        if S in s:
            assert E in s
            return s.split(S)[0]+chunk+s.split(E,1)[1]
        return s.rstrip()+'\n\n'+chunk+'\n'
    patch(f,edit)
def tr(s,key,val):
    q = '(?m)^'+re.escape(key)+r'[ \t]*=[^\n]*(?:\n[ \t][^\n]*)*'
    entry = key+' ='+('' if val.startswith('\n') else ' ')+val
    if re.search(q,s):
        return re.sub(q,lambda _:entry,s,count=1)
    return s.rstrip()+'\n'+entry+'\n'
def put(f,entries):
    def edit(s):
        for k,v in entries.items(): s = tr(s,k,v)
        return s
    patch(f,edit)

# Native history view renders SVG at its intrinsic 156px in a 130px wrapper.
css(C/'sidebar/sidebar.css','''
fxview-empty-state:not(.synced-tabs)::part(image-container) {
  min-inline-size: 0;
  max-inline-size: 156px;
  margin-inline: auto;
  align-self: center;
}
fxview-empty-state:not(.synced-tabs)::part(image) {
  inline-size: min(156px, 100%);
  block-size: auto;
  display: block;
  margin-inline: auto;
}
''')
css(TH/'customizableui/panelUI-shared.css','''
:is(#appMenu-prague-keys, #appMenu-prague-unloads) {
  -moz-context-properties: fill, fill-opacity;
  fill: currentColor;
  align-items: center;
}
:is(#appMenu-prague-keys, #appMenu-prague-unloads) > .toolbarbutton-icon {
  width: 16px !important;
  height: 16px !important;
  max-inline-size: 16px !important;
  max-block-size: 16px !important;
  flex: none;
  margin-inline-end: 8px;
  -moz-context-properties: fill, fill-opacity;
  fill: currentColor;
}
''')
# Keep the switch thumb's native geometry. Button spacing remains on the row.
def prefs(s):
    i = s.index('.ai-controls-description {')
    j = s.index('setting-group[groupid="aiStatesDescription"]',i)
    s = s[:i]+'''.ai-controls-description {
  @media (forced-colors: none) {
    --card-background-color: var(--prague-active);
  }
  > p { margin: 0; }
}

'''+s[j:]
    return s.replace('  --input-height: 36px;\n','')
cssPrefs = TH/'preferences/preferences.css'
patch(cssPrefs,prefs)
nav = '''
@media (forced-colors: none) {
  :root #categories, :root moz-page-nav, :root moz-page-nav-button {
    --page-nav-button-background-color-hover: light-dark(#e0e6e3, #293033);
    --page-nav-button-text-color-hover: light-dark(#182523, #eef4f2);
    --page-nav-button-background-color-active: light-dark(#c8d7d0, #30423d);
    --page-nav-button-text-color-active: light-dark(#0e3028, #e3f0eb);
    --page-nav-button-background-color-selected: light-dark(#d6e3de, #283a35);
    --page-nav-button-text-color-selected: light-dark(#143a31, #dcefe7);
    --page-nav-button-indicator-background-color: light-dark(#224f44, #b5d6c9);
  }
}
'''
css(cssPrefs,nav+'''
#preferences-root html|moz-toggle {
  --input-height: var(--toggle-height);
}
#preferences-root html|moz-toggle::part(button) {
  min-height: var(--toggle-height);
  min-block-size: var(--toggle-height);
}
''')
css(A/'content/aboutaddons.css',nav+'''
@media (forced-colors: none) {
  :root {
    --background-color-canvas: light-dark(#f7f8f7, #101214);
    --background-color-box: light-dark(#fff, #1a1d20);
    --card-background-color: var(--background-color-box);
    --card-border-color: light-dark(#dadddb, #303437);
    --card-border-radius: 12px;
    --card-box-shadow: none;
    --card-box-shadow-hover: none;
    --button-border-radius: 8px;
    --page-nav-button-border-radius: 8px;
    --page-nav-button-border-radius-focused: 8px;
    --text-color: light-dark(#171c1a, #eff2f1);
    --text-color-deemphasized: light-dark(#525e5a, #abb5b2);
    --link-color: light-dark(#244e45, #b8d9cc);
    --focus-outline-color: light-dark(#244e45, #bddad0);
    --color-accent-primary: light-dark(#204d42, #b8d6ca);
    --button-background-color-primary: light-dark(#223a34, #dce9e3);
    --button-text-color-primary: light-dark(#fff, #111b18);
  }
}
''')
# Remove the oversized fixed position decorative mark rather than obscure text.
patch(C/'preferences/config/aiFeatures.mjs',lambda s:re.sub(
  r'          \{\n            control: "img",\n            controlAttrs: \{\n              src: "chrome://branding/content/about-logo\.svg",\n            },\n          },\n','',s))
# No sponsor section in the local Prague Home page.
def noSponsors(s):
    key='        {\n          id: "supportFirefox",\n          subcategory: "support-firefox",'
    if key in s:
        i=s.index(key)
        j=s.index('\n        },',i)+len('\n        },\n')
        assert 'id: "supportFirefoxPromo"' in s[i:j]
        s=s[:i]+s[j:]
    return s
patch(N/'lib/AboutPreferences.sys.mjs',noSponsors)
# A service requiring an account should not be offered in an account-free UI.
patch(C/'preferences/config/privacy.mjs',lambda s:s.replace(
    "return lazy.FirefoxRelay.isAvailable;",
    'return Services.prefs.getBoolPref("identity.fxaccounts.enabled", false) && lazy.FirefoxRelay.isAvailable;'))
# Extension and themes empty states use the same monochrome perspective as
# Prague's panel iconography, with a compact, intrinsically sized canvas.
def illustration(art):
    return '''<!-- This Source Code Form is subject to the terms of the Mozilla Public
   - License, v. 2.0. If a copy of the MPL was not distributed with this
   - file, You can obtain one at http://mozilla.org/MPL/2.0/. -->
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="86" viewBox="0 0 100 86">
<style>:root{color-scheme:light dark;--ink:light-dark(#2d4f48,#b9d6cc);--face:light-dark(#f3f7f5,#222c2a);--base:light-dark(#c6d6d0,#394e49)}</style>
<g stroke="var(--ink)" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.9">
''' + art + '''
</g></svg>
'''
patch(T/'themes/shared/extensions/kit-addons.svg', illustration('''
<rect width="48" height="48" rx="10" x="30" y="18" transform="rotate(13 54 42)" fill="var(--base)" opacity=".7"/>
<g transform="rotate(-10 45 46)" fill="var(--face)">
<path d="M25 23H39C32 7 59 7 52 23H65Q70 23 70 28V39C56 34 56 57 70 52V64Q70 69 65 69H52C58 53 32 53 39 69H25Q20 69 20 64V52C4 59 4 32 20 39V28Q20 23 25 23Z"/>
<path d="M34 44H52M43 35V53" stroke-width="2.6"/>
</g>'''))
patch(T/'themes/shared/extensions/kit-themes.svg', illustration('''
<g transform="rotate(-12 50 45)"><rect x="17" y="21" width="58" height="47" fill="var(--base)" rx="8"/></g>
<rect x="26" y="14" width="58" height="47" rx="8" fill="var(--face)"/>
<path d="M26 28H84M34 21H35M40 21H41"/>
<path d="M34 51L45 39 54 47 66 34 77 51Z" fill="var(--base)"/>
</g><g><circle cx="38" cy="35" r="2" fill="var(--ink)"/>'''))
patch(A/'content/components/addons-promo.css',lambda s:s.replace('--addons-promo-image-size: calc(2 * var(--size-image-xlarge));','--addons-promo-image-size: 100px;'))
# Prague/Graphite. Use the platform's built-in ID for compatibility, not as a
# brand. Keep the Nova link parameters for people choosing another theme.
def graphites(s):
    return (s.replace('linear-gradient(96deg, #EADDFF 39.84%, #FFDBC5 101.72%)','linear-gradient(110deg, #eff0f1 46%, #ced1d5 46%)')
             .replace('linear-gradient(96deg, #3E315F 39.84%, #701c07 101.72%)','linear-gradient(110deg, #151618 46%, #323539 46%)'))
patch(B/'themes/ThemesList.sys.mjs',graphites)
def preview(s):
    i=s.index('    /* Fallback')
    j=s.index('    --text-color:',i)
    s=s[:i]+'''    /* Fallback: Prague Graphite. Custom themes keep their link parameters. */
    background: env(--tabbar-background, light-dark(
      linear-gradient(#eff0f1, #eff0f1),
      linear-gradient(#151618, #151618)
    )), light-dark(#eff0f1, #151618);

'''+s[j:]
    for a,b in zip(('b89cff','ff9565','180e30','f2f0f8','75669f','e7e1f8','252428','1d1b1f','d6d5da','3f3e42'),
                   ('7D958E','75807D','191c20','f1f2f4','434a4d','dedfe2','323539','222427','ced1d5','3d4045')):
        s=s.replace('#'+a,'#'+b)
    return s
patch(D/'preview-nova.svg',preview)
patch(D/'preview.svg',(D/'preview-nova.svg').read_text(encoding='utf-8'))
patch(D/'icon.svg',(B/'branding/prague/content/about-logo.svg').read_text(encoding='utf-8').replace('"512"','"32"'))
def author(s):
    d=json.loads(s)
    assert d['browser_specific_settings']['gecko']['id']=='default-theme@mozilla.org'
    d.update(name='Prague Graphite',description='A graphite palette in dark or light, following the system appearance.',author='Prague Project',version='1.4.3')
    return json.dumps(d,indent=2,ensure_ascii=False)+'\n'
patch(D/'manifest.json',author)


# The previous handoff fallback ships after the React styles and used to
# constrain the real search field as well. Let the newtab own both dimensions.
for tab in (N/'prerendered').glob('activity-stream*.html'):
    patch(tab,lambda s:re.sub(
      r'(?m)^ +#root \.nova-enabled \.content-main \.(?:logo-and-wordmark-wrapper \{ margin-block-end: 24px; \}|search-wrapper \.search-inner-wrapper \{ max-width: 580px; \})\n',
      '',s))

# Original, network-independent gallery. User uploads and color picker remain
# native; no RemoteSettings wallpaper collection or automatic remote fetches.
catalogue = []
names = {}
for order,(group,key,ru,en,theme,svg) in enumerate(prague_gallery()):
    title='prague-'+key
    label='newtab-wallpaper-'+title
    rec=dict(title=title,fluent_id=label,category=group,theme=theme,order=order+1,
             background_position='center',thumbnail=None)
    if group=='solid-colors': rec['solid_color']=svg
    else:
        patch(N/'data/content/assets/wallpapers'/(title+'.svg'),svg)
        rec['wallpaperUrl']='chrome://newtab/content/data/content/assets/wallpapers/'+title+'.svg'
    catalogue.append(rec)
    names[label]=(ru,en)
assert len(catalogue)==20 and len(names)==20
def gallery(s):
    if '      if (!this.wallpaperClient) {' in s:
        i=s.index('      if (!this.wallpaperClient) {')
        j=s.index('      await this.updateWallpapers(isStartup);',i)
        s=s[:i]+s[j:]
    marker='    // Prague: built-in offline gallery.'
    i=s.index(marker) if marker in s else s.index('    // retrieving all records in collection')
    j=s.index('    const CATEGORY_ORDER = [',i)
    return s[:i]+marker+'''
    const customWallpaperEnabled = Services.prefs.getBoolPref(
      PREF_WALLPAPERS_CUSTOM_WALLPAPER_ENABLED
    );
    const wallpapers = [
'''+''.join('      '+json.dumps(r,ensure_ascii=False)+',\n' for r in catalogue)+'''    ];

'''+s[j:]
patch(N/'lib/Wallpapers/WallpaperFeed.sys.mjs',gallery)
for n,(br,tk) in enumerate([(RU/'browser/browser',RU/'toolkit/toolkit'),(B/'locales/en-US/browser',T/'locales/en-US/toolkit')]):
    name=['Графит Prague','Prague Graphite'][n]
    short=['Графит','Graphite'][n]
    description=['Спокойная графитовая палитра. Светлый или тёмный вариант следует настройке системы.','A quiet graphite palette in dark or light, following your system appearance.'][n]
    put(br/'appExtensionFields.ftl',{
        'extension-default-theme-name-auto':name,
        'extension-default-theme-name2':name,
        'extension-default-theme-description':description,
        'extension-default-theme-description2':description,
    })
    put(tk/'global/theme-picker.ftl',{
        'theme-picker-default':'\n    .label = '+short,
        'theme-picker-default-aria-label':'\n    .aria-label = '+name
    })
    put(br/'newtab/newtab.ftl',{k:v[n] for k,v in names.items()})
print('Prague desktop ready: %d local presets, 2 languages.' % len(catalogue))

