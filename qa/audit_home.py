"""Offline acceptance checks on the actual Prague Home archives."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import xml.etree.ElementTree as ET
import json,re,sys
root=Path(__file__).resolve().parents[1]
variant = {(): "home", ("--dock",): "dock", ("--rail",): "rail"}[tuple(sys.argv[1:])]
dest=root/'obj/dist'/('prague-'+variant)
assert dest.is_dir() and dest.parent.name=='dist'
passed=[]
def expect(ok,name):
    if not ok: raise SystemExit('FAILED: '+name)
    passed.append(name)
with ZipFile(dest/'omni.ja') as toolkit, ZipFile(dest/'browser/omni.ja') as browser:
    t=lambda key:toolkit.read(key).decode('utf8')
    b=lambda key:browser.read(key).decode('utf8')
    new='chrome/browser/builtin-addons/newtab/'
    css='chrome/browser/skin/classic/browser/'
    br='chrome/browser/content/browser/'
    ext='chrome/toolkit/content/mozapps/extensions/'
    theme=json.loads(t(ext+'default-theme/manifest.json'))
    expect((theme['name'],theme['author'])==('Prague Graphite','Prague Project'),'Own Graphite theme and author')
    expect('#151618' in t('moz-src/browser/themes/ThemesList.sys.mjs'),'Newtab Graphite swatch')
    for name in ('preview-nova.svg','preview.svg'):
        preview=t(ext+'default-theme/'+name)
        ET.fromstring(preview)
        expect('#151618' in preview and '#3e315f' not in preview.lower(),'Graphite preview '+name)
    expect('::part(button)' in b(css+'preferences/preferences.css') and '--input-height: 36px;' not in b(css+'preferences/preferences.css'),'Correctly sized switches')
    expect('chrome://branding/content/about-logo.svg' not in b(br+'preferences/config/aiFeatures.mjs'),'No 512px AI overlay')
    expect('height: 16px !important' in b(css+'customizableui/panelUI-shared.css'),'Menu icon cap')
    expect('::part(image)' in b(br+'sidebar/sidebar.css'),'History art cap')
    expect('setPragueDock' in b(br+'sidebar/browser-sidebar.js') and 'prague-dock' in b(br+'sidebar/sidebar-customize.mjs'),'Dock controller and picker')
    expect('prague-deck' in b(new+'data/content/activity-stream.bundle.js'),'Native React widget deck')
    expect('prague-deck' in b(new+'prerendered/activity-stream.html'),'Native deck style')
    expect('max-width: 580px;' not in b(new+'prerendered/activity-stream.html') and 'data-pg-wide=true' in b(new+'prerendered/activity-stream.html'),'Wide search not capped')
    etp=t('moz-src/browser/components/protections/ContentBlockingPrefs.sys.mjs')
    expect('prefs.setStringPref(category, "strict")' in etp and '!prefs.prefHasUserValue(category)' in etp and '!prefs.prefIsLocked(category)' in etp,'Strict on fresh profiles, respect existing choices')
    template=b(new+'data/content/abouthomecache/page.html.template')
    expected=(root/'src/browser/extensions/newtab/data/content/abouthomecache/page.html.template').read_text(encoding='utf8').partition('#endif\n')[2]
    expect(template.replace('\r\n','\n')==expected and template.count('{{ MARKUP }}')==1 and template.count('{{ CACHE_TIME }}')==1 and '<div id="root">' in template and template.rstrip().endswith('</html>'),'Complete current warm-start HTML, not truncated at #root')
    cache=b('modules/AboutHomeStartupCache.sys.mjs')
    expect('CACHE_VERSION_META_KEY: "version-pg-' in cache and 'this.CACHE_VERSION_META_KEY,' in cache,'Cache versioned by UI, older cached pages invalidated')
    bundle=b(new+'data/content/activity-stream.bundle.js')
    prefs=b(new+'lib/ActivityStream.sys.mjs')
    for name in ('notes','calc','units','progress'):
        expect('["prague.'+name+'", {"title": "Prague home: '+name+'", "value": false,' in prefs,'Opt-in '+name)
    for name in ('pg-calc','pg-units','pg-notes','pg-progress','data-pg-tone','data-pg-curves','data-pg-columns'):
        expect(name in bundle,'Home UI '+name)
    expect('prague.zone'  in b(new+'lib/ActivityStream.sys.mjs'),'Pref persistence')
    expect('subcategory: "support-firefox"' not in b(new+'lib/AboutPreferences.sys.mjs'),'Home without sponsor promo')
    records=b(new+'lib/Wallpapers/WallpaperFeed.sys.mjs')
    expect('this.wallpaperClient.get()' not in records,'No remote gallery fetch')
    icons=re.findall(r'"wallpaperUrl": "chrome://newtab/content/data/content/assets/wallpapers/(prague-[\w-]+\.svg)"',records)
    expect(len(set(icons))==12 and records.count('"solid_color":')==8,'12 originals + 8 colors')
    for icon in icons:
        data=b(new+'data/data/content/assets/wallpapers/'+icon)
        ET.fromstring(data)
        expect('href=' not in data and '<script' not in data and '<image' not in data,'Vector only: '+icon)
    for lang,label in [('ru','Графит Prague'),('en-US','Prague Graphite')]:
        locale='localization/'+lang+'/'
        expect(label in t(locale+'toolkit/global/theme-picker.ftl') and label in b(locale+'browser/appExtensionFields.ftl'),'Localized theme '+lang)
        expect(b(locale+'browser/newtab/newtab.ftl').count('newtab-wallpaper-prague-')==20,'Localized backgrounds '+lang)
    for z in (toolkit,browser):
        expect(z.testzip() is None,'Archive CRC '+str(Path(z.filename).relative_to(dest)))
print('Prague '+variant+' package checks: %s/%s passed' % (len(passed),len(passed)))
for f in ('prague.exe','omni.ja','browser/omni.ja','xul.dll'):
    with (dest/f).open('rb') as src:
        h=sha256()
        while block:=src.read(1048576):
            h.update(block)
    print(h.hexdigest(),f)

