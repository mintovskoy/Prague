"""Install Prague's local New Tab UI into the Gecko 162 source checkout.

Usage: python apply.py ABSOLUTE_PATH_TO_SRC
Do not patch installed omni/XPI archives. Run before mach build faster.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

stage = Path(__file__).resolve().parent
if sys.argv[2:] == ["--dock"]:
    stage = stage.parent / "stage-dock" / "widgets"
elif sys.argv[2:]:
    raise SystemExit("Expected absolute src [--dock]")
src = Path(sys.argv[1])
if not src.is_absolute() or not src.is_dir():
    raise SystemExit("Supply the absolute source directory")
src = src.resolve()
home = src / "browser/extensions/newtab"
components = home / "content-src/components"

def read(path):
    return path.read_text(encoding="utf-8-sig")

def write(path, data):
    if path.exists() and (read(path) == data if isinstance(data, str) else path.read_bytes() == data):
        return
    if isinstance(data, str):
        path.write_text(data, encoding="utf-8", newline="\n")
    else:
        path.write_bytes(data)
    print("Prague: updated", path.name)

def edit(text, pattern, replacement):
    if replacement in text:
        return text
    if text.count(pattern) != 1:
        raise ValueError("Expected a single source anchor: " + pattern)
    return text.replace(pattern, replacement, 1)

def pref(key, value, enum=None):
    rule = {"oneOf":enum} if enum else {"type":"boolean" if isinstance(value, bool) else "string"}
    return "  " + json.dumps(["prague."+key, {"title":"Prague home: "+key, "value":value, "allowSetFromContent":rule}]) + ",\n"

prefs = (
    "".join(pref(k,True) for k in ["clock","week","focus"]) +
    "".join(pref(k,False) for k in ["wide","above","hour12","legacy","notes","calc","units","progress"]) +
    pref("order","cwfnaup") +
    pref("tone","mint",["mint","mono","sky","sand"]) +
    pref("curves","soft",["square","soft","round"]) +
    pref("columns","3",["1","2","3"]) +
    pref("zone","local",["local","Europe/Prague","Europe/Moscow","Asia/Almaty","Asia/Yekaterinburg","Europe/London","America/New_York","Asia/Tokyo"]) +
    pref("density","regular",["regular","compact","airy"]) +
    pref("timer","25/0/1500")
)
path = home / "lib/ActivityStream.sys.mjs"
text = re.sub(r"  // Prague prefs: begin\n.*?  // Prague prefs: end\n", "", read(path), flags=re.S)
anchor = "export const PREFS_CONFIG = new Map([\n"
text = edit(text, anchor, anchor + "  // Prague prefs: begin\n" + prefs + "  // Prague prefs: end\n")
for key in ("hideLogo", "showSearch"):
    anchor = '    "' + key + '",\n    {\n'
    text = edit(text, anchor, anchor + '      allowSetFromContent: { type: "boolean" },\n')
write(path, text)
write(components / "Base/Prague.jsx", read(stage / "Prague.jsx"))

path = components / "Base/Base.jsx"
text = read(path)
anchor = 'import { CustomizeMenu } from "content-src/components/CustomizeMenu/CustomizeMenu";'
text = edit(text, anchor, anchor + '\nimport { PragueWidgets } from "content-src/components/Base/Prague";')
text = edit(text, 'const logoShouldBeCentered = contentShouldBeLowered && !searchHasOwnRow;', 'const logoShouldBeCentered = true;')
text = edit(text, '            className={\x60nova-outer-wrapper', '            data-pg-density={prefs["prague.density"] || "regular"}\n            className={\x60nova-outer-wrapper')
text = edit(text, '                <div className="content">\n                  {!prefs.hideLogo && logoShouldBeCentered && !isPageEmpty && (',
    '                <header className="pg-home" data-pg-wide={!!prefs["prague.wide"]}>\n                  {!prefs.hideLogo && logoShouldBeCentered && (')
text = edit(text, '                  {logoShouldBeCentered && searchArea}',
    """                  {prefs["prague.above"] && <ErrorBoundary><PragueWidgets /></ErrorBoundary>}
                  {logoShouldBeCentered && searchArea}
                  {!prefs["prague.above"] && <ErrorBoundary><PragueWidgets /></ErrorBoundary>}
                </header>
                <div className="content">""")
write(path, text)

# Prague controls are always local, even in regions where the separate
# additional-widget library is not available. Honour the user's master
# switch in every layout regardless of experiment assignment.
path = home / "common/PageLayoutVariants.mjs"
anchor = "export function isSpaceOverridden(id, prefs) {"
text = edit(read(path), anchor, anchor + """
  if (id === SPACE_IDS.WIDGETS && !prefs?.["widgets.enabled"]) {
    return false;
  }""")
write(path, text)

path = components / "CustomizeMenu/ContentSection/ContentSection.jsx"
text = read(path)
anchor = 'import React from "react";'
text = edit(text, anchor, anchor + '\nimport { PragueControls } from "content-src/components/Base/Prague";')
text = text.replace("          {novaEnabled && <PragueControls />}\n", "")
anchor = '              // The pocketRegion check makes sure there is only one divider present if it\'s false'
text = text.replace("            {novaEnabled && !showWidgetsManagementPanel && <PragueControls />}\n", "")
first = text.index('              // @nova-cleanup(remove-conditional): Remove novaEnabled check, keep toggle and WidgetsManagementPanel')
end = text.index(anchor, first)
block_end = text.rindex("            {\n", first, end)
# Retain the native toggle and preference handling. Keep Prague's switches
# outside moz-toggle so their clicks can't also toggle the whole group.
old = text[first:block_end].replace("novaEnabled && mayHaveWidgets && (", "novaEnabled && (")
text = text[:first] + old + "            {novaEnabled && !showWidgetsManagementPanel && <PragueControls />}\n" + text[block_end:]
write(path, text)

# The settings deep link opens the widget library directly. Show exactly one
# set of Prague controls on either route. Never show legacy toggles that
# couldn't produce a visible card.
path = components / "Nova/CustomizeMenu/WidgetsManagementPanel/WidgetsManagementPanel.jsx"
anchor = 'import React, { useRef } from "react";'
text = edit(read(path), anchor, anchor + '\nimport { PragueControls } from "content-src/components/Base/Prague";')
anchor = '      isWidgetToggleVisible(widget, prefs) &&'
text = edit(text, anchor, anchor + '\n      (prefs["prague.legacy"] || !["clocks", "focusTimer"].includes(widget.id)) &&')
anchor = '            <div className="settings-widgets">'
text = edit(text, anchor, '            {showPanel && <PragueControls library={sortedWidgets.length > 0} />}\n'+anchor)
write(path, text)

# Keep existing modules and stored preferences available behind a reversible
# switch. Do not reset a pre-existing timer or clear old multi-zone data.
path = components / "Widgets/Widgets.jsx"
anchor = "  function hideAllWidgets() {"
text = edit(read(path), anchor, anchor + """
    // Hide without discarding either native or Prague choices.
    if (novaEnabled) {
      dispatch(ac.SetPref("widgets.enabled", false));
      return;
    }""")
anchor = '  widgetEnabledMap.weather = weatherEnabled;'
text = edit(text, anchor, anchor + """
    if (novaEnabled && !prefs["prague.legacy"]) {
      widgetEnabledMap.clocks = false;
      widgetEnabledMap.focusTimer = false;
    }""")
write(path, text)
path = components / "Widgets/WidgetsSidebar.jsx"
anchor = '  if (!sidebarWidget) {'
text = edit(read(path), anchor, '  if (!sidebarWidget || (novaEnabled && !prefs["prague.legacy"] && ["clocks", "focusTimer"].includes(sidebarWidget.id))) {')
write(path, text)

# Inline next to the existing first-party styles; no CSS fetch or change to CSP.
# The cache template uses a # preprocessor, so indent selectors there too.
css = "\n".join("      "+("/* CSS */ " if line.lstrip().startswith("#") else "")+line for line in read(stage/"Prague.css").splitlines())
style = "    <!-- Prague deck: begin -->\n    <style>\n"+css+"\n    </style>\n    <!-- Prague deck: end -->\n"
for path in list((home/"prerendered").glob("activity-stream*.html"))+[home/"data/content/abouthomecache/page.html.template"]:
    text = re.sub(r"    <!-- Prague deck: begin -->\n.*?    <!-- Prague deck: end -->\n","",read(path),flags=re.S)
    text = edit(text, "  </head>", style+"  </head>")
    write(path, text)

# Incremental Chrome builds can retain a stale/incomplete preprocessed cache
# page in obj/dist/bin. This template has exactly one preprocessing block: a
# comment under #if 0. Mirror its body, fail closed if that ever changes.
cache_relative = "data/content/abouthomecache/page.html.template"
source = read(home / cache_relative)
if not source.startswith("#if 0\n") or source.count("#endif\n") != 1:
    raise RuntimeError("Unknown preprocessor directives in home cache")
body = source.partition("#endif\n")[2]
if re.search(r"^\s*#", body, flags=re.M) or not body.rstrip().endswith("</html>") or body.count("{{ MARKUP }}") != 1 or body.count("{{ CACHE_TIME }}") != 1:
    raise RuntimeError("Malformed home cache template")
dist = (src.parent/"obj/dist/bin").resolve()
target = dist / "browser/chrome/browser/builtin-addons/newtab" / cache_relative
if target.is_file():
    if not target.resolve().is_relative_to(dist) or target.stat().st_nlink != 1:
        raise RuntimeError("Do not replace linked cache templates")
    write(target, body)

# All incremental packages share an engine build ID. Give the startup page
# a separate, deterministic UI revision so legacy truncated markup never loads.
version = hashlib.sha256((body + read(stage/"Prague.jsx")).encode()).hexdigest()[:14]
path = src / "browser/components/newtab/AboutHomeStartupCache.sys.mjs"
text = re.sub(r'CACHE_VERSION_META_KEY: "version-pg-[0-9a-f]+",', 'CACHE_VERSION_META_KEY: "version",', read(path))
text = edit(text, 'CACHE_VERSION_META_KEY: "version",', f'CACHE_VERSION_META_KEY: "version-pg-{version}",')
text = edit(text, '                "version",\n                Services.appinfo.appBuildID',
             '                this.CACHE_VERSION_META_KEY,\n                Services.appinfo.appBuildID')
write(path, text)

# Ensure the native application receives new bundles even with a reused Faster
# build. The regular Gecko dependency/hash checks still run independently.
modules = src/"third_party/node/node_modules"
obj = src.parent/"obj/browser/extensions/newtab/data/content"
cache = stage/"bundles"
if (modules/"webpack/bin/webpack.js").is_file() and (obj/"vendor.bundle.js").is_file():
    cache.mkdir(exist_ok=True)
    node = shutil.which("node") or os.environ.get("NODEJS")
    if not node:
        raise RuntimeError("Please set NODEJS or put node.exe on PATH")
    names = ["activity-stream.bundle.js", "vendor.bundle.js"]
    files = sorted(p for root in ("content-src", "common") for p in (home/root).rglob("*") if p.suffix in {".js",".jsx",".mjs"})
    files += [home/"webpack.system-addon.config.js", home/"package.json",home/"build-newtab-bundles.py"]
    h = hashlib.sha256()
    for file in files:
        h.update(str(file).encode())
        h.update(file.read_bytes())
    stamp = cache/"prague.sha256"
    if not (stamp.exists() and read(stamp) == h.hexdigest() and all((cache/name).exists() for name in names)):
        env = dict(os.environ, MOZ_NODE_MODULES=str(modules), WEBPACK_CLI_SKIP_IMPORT_LOCAL="1",
                   TEMP=str(cache), TMP=str(cache))
        subprocess.run([node,str(modules/"webpack/bin/webpack.js"),"--config",str(home/"webpack.system-addon.config.js"),
                        "--env","outputPath="+str(cache),"--stats","errors-warnings"], env=env, cwd=home, check=True)
        write(stamp,h.hexdigest())
    if b"prague-deck" not in (cache/names[0]).read_bytes():
        raise RuntimeError("Prague widgets missing from bundle")
    for name in names:
        write(obj/name, (cache/name).read_bytes())
else:
    print("No existing obj tree: standard Gecko build will compile the new JSX.")
print("Prague: newtab stage applied.")

