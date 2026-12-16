"""Install Prague's dock selector in the native 162.0.1 frontend, before mach build faster."""
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
INLINE = False

def read(name):
    body = (HERE / name).read_text(encoding="utf-8").strip("\n")
    if not INLINE:
        return body
    def part(file):
        return (HERE.parent / 'stage-dock' / file).read_text(encoding="utf-8").strip("\n")
    if name == 'dock.jsfrag':
        anchor = "    main?.requestUpdate?.();"
        body = once(body, anchor, part("titlebar.jsfrag") + "\n" + anchor)
    elif name == 'shell.css':
        # Keep the fixed rail rules scoped to the bottom edge.
        body = body.replace(':root[prague-dock] #sidebar-container:not', ':root[prague-dock="bottom"] #sidebar-container:not')
        body = re.sub(r':root\[prague-dock="top"\] #browser[^\{]+\{[^}]*\}\n', '', body)
        body += "\n" + part("titlebar.css")
    elif name == 'rail.css':
        body += "\n" + part("inline.css")
    return body

def once(source, anchor, output):
    if output in source:
        return source
    if source.count(anchor) != 1:
        raise ValueError("Expected exactly one native anchor: " + repr(anchor))
    return source.replace(anchor, output, 1)

def block(src, key, body, anchor=None):
    start, end = "/* PRAGUE-DOCK:"+key+":BEGIN */", "/* PRAGUE-DOCK:"+key+":END */"
    value = start+"\n"+body+"\n"+end+"\n"
    if start in src:
        before, after = src.split(start, 1)
        return before + value + after.split(end+"\n", 1)[1]
    if anchor is None:
        return src.rstrip()+"\n\n"+value
    return once(src, anchor, value+anchor)

def controller(s):
    s = block(s, "controller", read("dock.jsfrag"), "  reversePosition() {")
    anchor = 'XPCOMUtils.defineLazyPreferenceGetter(\n  SidebarController,\n  "_positionStart",'
    s = block(s, "observer", '''XPCOMUtils.defineLazyPreferenceGetter(
  SidebarController,
  "_pragueDockEdge",
  "prague.sidebar.dock",
  "side",
  () => {
    if (SidebarController.initialized && !SidebarController.uninitializing) {
      SidebarController._syncPragueDock();
    }
  }
);''', anchor)
    anchor = "    this.setPosition();\n\n    this._inited = true;"
    s = once(s, anchor, "    this.setPosition();\n    this._syncPragueDock();\n\n    this._inited = true;")
    s = once(s, '      this._state.initializeState();', '''      if (!this.sidebarVerticalTabsEnabled &&
          ["top", "bottom"].includes(this._pragueDockEdge)) {
        // SessionStore can still override this with a user's explicitly hidden rail.
        this._state.initializeState(true);
      } else {
        this._state.initializeState();
      }''')
    s = once(s, '    this._uninitializing = true;', '''    this._uninitializing = true;
    this._pragueStripObserver?.disconnect();
    this._pragueStripObserver = null;''')
    s = once(s, '      SidebarController.recordTabsLayoutSetting(newValue);', '''      SidebarController.recordTabsLayoutSetting(newValue);
      if (newValue && ["top", "bottom"].includes(SidebarController._pragueDockEdge)) {
        // Changing orientation from outside Customize takes precedence.
        Services.prefs.clearUserPref("prague.sidebar.dock");
        Services.prefs.clearUserPref("prague.sidebar.restoreVertical");
      }
      if (SidebarController.initialized) {
        SidebarController._syncPragueDock();
      }''')
    return s

def customize(s):
    s = block(s, "picker", read("picker.jsfrag"), '  render() {')
    s = once(s, '    this.visibility = this.#prefValues.visibility;', '''    XPCOMUtils.defineLazyPreferenceGetter(
      this.#prefValues, "pragueDock", "prague.sidebar.dock", "side",
      (_a, _b, value) => { this.pragueDock = value; }
    );
    this.pragueDock = this.#prefValues.pragueDock;
    this.visibility = this.#prefValues.visibility;''')
    s = once(s, '    isPositionStart: { type: Boolean },', '''    isPositionStart: { type: Boolean },
    pragueDock: { type: String },''')
    s = once(s,'    positionInput: "#position",','    positionInput: ".prague-dock-option input:checked",')
    marker = '        <div class="sidebar-panel-scrollable-content">'
    s = once(s, marker, marker+'\n          ${this.pragueDockTemplate()}')
    if 'id="position"' in s:
        start = s.rindex('<moz-fieldset', 0, s.index('id="position"'))
        end = s.index('</moz-fieldset>',s.index('id="position"')) + len('</moz-fieldset>')
        if s[start:end].count('<moz-checkbox') != 1:
            raise ValueError('Unexpected position group')
        s = s[:start] + s[end:].lstrip()
    return s

def orientation(s):
    return once(s, 'orientation=${this.isToolsOverflowing() ? "horizontal" : "vertical"}',
      'orientation=${this.hasAttribute("prague-docked") || this.isToolsOverflowing() ? "horizontal" : "vertical"}')

REPLACEMENTS = {
  'browser/components/sidebar/browser-sidebar.js': controller,
  'browser/components/sidebar/sidebar-customize.mjs': customize,
  'browser/components/sidebar/sidebar-main.mjs': orientation,
  'browser/components/sidebar/sidebar-main.css': lambda s: block(s, "rail", read("rail.css")),
  'browser/components/sidebar/sidebar-customize.css': lambda s: block(s, "picker", read("picker.css")),
  'browser/themes/shared/sidebar.css': lambda s: block(s, "shell", read("shell.css")),
}

def apply(root):
    changed = []
    for name, transform in REPLACEMENTS.items():
        path = root / name
        old = path.read_text(encoding='utf-8-sig')
        new = transform(old)
        if transform(new) != new:
            raise RuntimeError('Non-idempotent transform: ' + name)
        if new != old:
            changed.append((path, new))
    for path, value in changed:
        path.write_bytes(value.encode('utf-8'))
    print('Prague four-edge dock: %d frontend files updated' % len(changed))
if __name__ == '__main__':
    INLINE = sys.argv[2:] == ["--dock"]
    if len(sys.argv) != 2 and not INLINE:
        raise SystemExit('apply.py <absolute src directory> [--dock]')
    root = Path(sys.argv[1]).resolve(strict=True)
    if root.name != 'src':
        raise SystemExit('Expected a source root named src')
    apply(root)
