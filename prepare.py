"""Prepare Prague sources. Never edits the installed/signed application or its profiles."""
import json
from pathlib import Path

root=Path(__file__).resolve().parent
src=root/'src'
stage=root/'assets/overlay'
loc=root/'l10n/ru'
assert src.resolve()==src and stage.resolve()==stage and loc.resolve()==loc
assert (src/'browser/config/version.txt').read_text().strip()=='162.0.1'
assert (src/'sourcestamp.txt').read_text().splitlines()[-1].endswith('/fdd738b6e67272b321ff9d63b5fe032badd32d90')
from tools.inputs import check_locale
check_locale()
def put(path, data):
    assert path.resolve().is_relative_to(root)
    if isinstance(data,str): data=data.encode('utf-8')
    if path.exists() and path.read_bytes()==data: return
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data)

def copy_tree(source, target):
    assert source.is_dir()
    for f in sorted(source.rglob('*')):
        if f.is_file():
            put(target/f.relative_to(source),f.read_bytes())

def substitute(source,old,new):
    if old not in source:
        assert new in source, 'Unexpected upstream source: '+old[:85]
        return source
    assert source.count(old)==1,old
    return source.replace(old,new)

def change(file,old,new):
    p=src/file
    put(p,substitute(p.read_text(encoding='utf-8'),old,new))

copy_tree(root/'locale-upstream/ru',loc)
copy_tree(stage/'browser',src/'browser')
if (stage/'toolkit').is_dir(): copy_tree(stage/'toolkit',src/'toolkit')
copy_tree(stage/'l10n/ru',loc)
change('browser/moz.configure','imply_option("MOZ_APP_VENDOR", "Mozilla")','imply_option("MOZ_APP_VENDOR", "Prague")')
change('browser/branding/branding-common.mozbuild','"firefox.VisualElementsManifest.xml",','("prague.VisualElementsManifest.xml" if CONFIG["MOZ_BRANDING_DIRECTORY"] == "browser/branding/prague" else "firefox.VisualElementsManifest.xml"),')
change('browser/installer/package-manifest.in','@BINPATH@/firefox.VisualElementsManifest.xml','@BINPATH@/@MOZ_APP_NAME@.VisualElementsManifest.xml')
change('browser/locales/l10n.toml','reference = "browser/branding/official/locales/en-US/**"','reference = "browser/branding/prague/locales/en-US/**"')
change('browser/locales/l10n.toml','l10n = "{l}browser/branding/official/**"','l10n = "{l}browser/branding/prague/**"')
base=src/'browser/app'
xml=(base/'firefox.exe.manifest').read_text(encoding='utf-8')
xml=substitute(xml,'name="Firefox"','name="Prague"')
xml=substitute(xml,'<description>Firefox</description>','<description>Prague</description>')
put(base/'prague.exe.manifest',xml)
for module in (base/'module.ver',base/'pbproxy/module.ver'):
    # Upstream module.ver is ISO-8859-1, including its copyright sign.
    v=module.read_bytes().decode('latin1')
    v=substitute(v,'WIN32_MODULE_COMPANYNAME=Mozilla Corporation','WIN32_MODULE_COMPANYNAME=Prague Project')
    v=substitute(v,'WIN32_MODULE_TRADEMARKS=Firefox is a Trademark of The Mozilla Foundation.','WIN32_MODULE_TRADEMARKS=Prague')
    put(module,v.encode('latin1'))
print('Windows build sources staged: Prague / prague.exe, ru + en-US branding, native icon set and branded private proxy.')


# Explicitly ship the audited Prague policy and security defaults. These are
# project-local defaults, not global registry policy or a modified Firefox install.
distribution=src/'browser/app/distribution'
policy=json.loads((root/'config/policies.json').read_text(encoding='utf-8-sig'))
assert policy['policies']['DisableTelemetry'] and not policy['policies'].get('DisableAppUpdate')
put(distribution/'policies.json',json.dumps(policy,ensure_ascii=False,indent=2)+'\n')
distro_build=(distribution/'moz.build').read_text(encoding='utf-8')
if '"policies.json"' not in distro_build:
    distro_build+='\nif CONFIG["MOZ_BRANDING_DIRECTORY"] == "browser/branding/prague":\n    FINAL_TARGET_FILES.distribution += ["policies.json"]\n'
    put(distribution/'moz.build',distro_build)
manifest=src/'browser/installer/package-manifest.in'
mf=manifest.read_text(encoding='utf-8')
if '@RESPATH@/distribution/policies.json' not in mf:
    mf=substitute(mf,'@RESPATH@/distribution/*\n#endif','@RESPATH@/distribution/*\n#else\n@RESPATH@/distribution/policies.json\n#endif')
    put(manifest,mf)

pref_file=src/'browser/branding/prague/pref/firefox-branding.js'
pref=pref_file.read_text(encoding='utf-8')
settings=json.loads((root/'config/user-prefs.json').read_text(encoding='utf-8-sig'))
settings.update({
    'sidebar.revamp':True,
    'sidebar.verticalTabs':True,
    'sidebar.position_start':True,
    'sidebar.visibility':'always-show',
    'browser.shell.checkDefaultBrowser':False,
    'browser.privatebrowsing.introAnimationShown':True,
    'browser.referrals.enabled':False,
    'browser.promo.pin.enabled':False,
    'app.releaseNotesURL.aboutDialog':'about:blank',
    'browser.newtabpage.enabled':True,
    'browser.newtabpage.activity-stream.feeds.section.topstories':False,
    'browser.newtabpage.activity-stream.feeds.section.highlights':False,
    'browser.newtabpage.activity-stream.feeds.topsites':False,
    'browser.newtabpage.activity-stream.showSearch':True,
    'browser.newtabpage.activity-stream.showWeather':False,
    'browser.newtabpage.activity-stream.showSponsoredCheckboxes':False,
    'browser.newtabpage.activity-stream.showSponsored':False,
    'browser.newtabpage.activity-stream.default.sites':'',
    'browser.newtabpage.activity-stream.telemetry':False,
    'browser.newtabpage.activity-stream.telemetry.structuredIngestion':False,
    'browser.newtabpage.activity-stream.asrouter.userprefs.cfr.addons':False,
    'browser.newtabpage.activity-stream.asrouter.userprefs.cfr.features':False,
    'browser.urlbar.suggest.quicksuggest.nonsponsored':False,
    'browser.urlbar.suggest.quicksuggest.sponsored':False,
})
for key in settings:
    if any(s in key.lower() for s in ('sandbox','fission','safebrowsing','xpinstall','signatures','app.update','certdb')):
        raise ValueError('Unsafe browser preference '+key)
defaults='\n'.join(f'pref({json.dumps(k)}, {json.dumps(v)});' for k,v in sorted(settings.items()))
put(pref_file,pref.rstrip()+'\n\n// Prague: signed-engine security boundaries remain unchanged.\n'+defaults+'\n')

def patch_section(path, start, stop, replacement):
    content=path.read_text(encoding='utf-8')
    if start not in content:
        assert replacement in content and stop in content
        return
    a=content.index(start)
    b=content.index(stop,a)
    put(path,content[:a]+replacement+content[b:])

# About window: no misleading Firefox product, contribution, share,
# terms-of-service or update assurances. Keep source credits and licensing.
dialog=src/'browser/base/content/aboutDialog.xhtml'
js=src/'browser/base/content/aboutDialog.js'
patch_section(dialog,'          <vbox id="experimental"','\n        </vbox>\n      </vbox>', '''          <vbox id="experimental" hidden="true">
            <description class="text-blurb" id="warningDesc" data-l10n-id="warningDesc-version"/>
          </vbox>
          <description class="text-blurb" id="communityDesc" data-l10n-id="prague-about-summary"/>
          <description class="text-blurb" id="contributeDesc" data-l10n-id="prague-about-dev"/>
''')
patch_section(dialog,'        <label is="text-link" class="bottom-link" href="https://www.mozilla.org/about/legal/terms/firefox/"','\n      </hbox>', '''        <label is="text-link" class="bottom-link" useoriginprincipal="true" href="about:credits" data-l10n-id="prague-about-credits"/>
        <label is="text-link" class="bottom-link" useoriginprincipal="true" href="about:buildconfig" data-l10n-id="prague-about-build"/>''')
patch_section(js,'const lazy = {};','if (AppConstants.MOZ_UPDATER) {','// Prague ships no referral campaign from this dialog.\n')
patch_section(js,'  // contributeDescReferrals contains','  if (AppConstants.IS_ESR) {','  // Prague displays an explicit developer-build notice instead of referrals.\n')
for bdir,language in [(src/'browser/locales/en-US/browser','en'),(loc/'browser/browser','ru')]:
    title={
        'ru':('Независимый браузер на движке Gecko.','Для тестирования. Обновления безопасности нужно устанавливать вручную.','Авторы','Сборка'),
        'en':('An independent browser built on Gecko.','Test build. You must install security updates manually.','Contributors','Build details')
    }[language]
    path=bdir/'aboutDialog.ftl'
    content=path.read_text(encoding='utf-8')
    if 'prague-about-summary =' not in content:
        for key,text in zip(('summary','dev','credits','build'),title):
            content+=f'\nprague-about-{key} = {text}'
        put(path,content+'\n')
    path=bdir/'profile/default-bookmarks.ftl'
    content=path.read_text(encoding='utf-8')
    content=content.split('default-bookmarks-heading =',1)
    assert len(content)==2
    put(path,content[0]+'default-bookmarks-heading ='+content[1].splitlines()[0]+'\n')
bookmarks=src/'browser/base/content/default-bookmarks.html'
content=bookmarks.read_text(encoding='utf-8')
# A clean profile should not start with Mozilla promotional links or embedded icons.
content=content[content.index('<!-- This Source Code Form'):content.index('<dl><p>')]
put(bookmarks,'#filter substitution\n\n'+content+'<dl><p>\n</dl>\n</body>\n</html>\n')
print('Bundled local policies, clean bookmarks, native vertical tabs, minimal home, honest test-build About window.')


# Windows bootstrap dialog and install identity (for any future offline
# installer). Do not touch trust anchors or the compatibility Win32 classes.
change('browser/app/nsBrowserApp.cpp','messageBoxW(nullptr, wide_msg, L"Firefox",',
       'messageBoxW(nullptr, wide_msg, L"Prague",')
installer=src/'browser/installer/windows/nsis/defines.nsi.in'
defines=installer.read_text(encoding='utf-8')
for key in ('AppName','DDEApplication','AppRegName','BrandProductName'):
    line=next(line for line in defines.splitlines() if line.startswith('!define '+key+' '))
    assert line.endswith(('"Firefox"','"@MOZ_APP_DISPLAYNAME@"')),line
    defines=defines.replace(line,line.replace('"Firefox"','"@MOZ_APP_DISPLAYNAME@"'))
put(installer,defines)
for name in ('installer.nsi','uninstaller.nsi'):
    f=installer.parent/name
    content=f.read_text(encoding='utf-8')
    content=content.replace(r'CleanMaintenanceServiceLogs} "Mozilla\Firefox"',r'CleanMaintenanceServiceLogs} "Prague\Prague"')
    content=content.replace(r'WriteRegStr HKCU "Software\Mozilla\Firefox" "Uninstalled-',r'WriteRegStr HKCU "Software\Prague\Prague" "Uninstalled-')
    put(f,content)
print('Native startup dialog and installer identity staged; no installer or registration executed.')
