"""Reversible native Rail frontend overlay. No mutation of packaged builds."""
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = (HERE.parent / "src").resolve()
BASE = "browser/components/sidebar/"


def apply(restore=False):
    pending = {}

    def load(name):
        return pending.get(name) or (ROOT / name).read_text(encoding="utf-8-sig")

    def replace(name, before, after):
        source = load(name)
        # Every replacement keeps a unique, identifiable anchor. No guessing
        # and no blind rewrite if the upstream component changes underneath us.
        if source.count(after) == 1:
            if restore:
                pending[name] = source.replace(after, before, 1)
            return
        if source.count(before) != 1 or source.count(after) != 0:
            raise ValueError(f"Unexpected {name}: {before[:75]}")
        if not restore:
            pending[name] = source.replace(before, after, 1)

    def insert(name, key, anchor, body):
        path = BASE + name
        begin, end = ("/* PRAGUE-RAIL:" + key + ":" + edge + " */\n"
                      for edge in ("BEGIN", "END"))
        source = load(path)
        if begin in source:
            if source.count(begin) != 1 or source.count(end) != 1:
                raise ValueError("Damaged Prague Rail block: " + key)
            source = source.split(begin)[0] + source.split(end)[1]
        if source.count(anchor) != 1:
            raise ValueError("Unknown " + path + " anchor: " + anchor)
        if not restore:
            source = source.replace(anchor, begin + body.rstrip() + "\n" + end + anchor)
        pending[path] = source

    js = "browser-sidebar.js"
    main = "sidebar-main.mjs"
    # The launcher remains independent of the panel, including after restoring
    # a hidden launcher from a pre-Rail session. Explicit opt-out via Customize
    # (visibility: hide-launcher) remains available, and vertical tabs retain
    # their own native policy.
    insert(js, "accessor", "  _syncPragueDock() {", '''  get pragueFixedRail() {
    return document.documentElement.hasAttribute("prague-dock");
  },
''')
    insert(js, "apply", '    main?.requestUpdate?.();\n    if (docked && edge === "bottom") {', '''    this._state?.applyLauncherVisibility();
    if (this.initialized) {
      this.updateToolbarButton();
    }''')
    replace(BASE + "SidebarState.sys.mjs",
            "        return !!this.#props.userLauncherVisible;",
            "        return this.#controller.pragueFixedRail || !!this.#props.userLauncherVisible;")
    # Never make opening the drawer a shortcut to an external AI provider,
    # password vault or add-on. Users open those explicitly from their icons.
    insert(js, "toggle", "    const initialExpandedValue = this._state.launcherExpanded;", '''    if (this.pragueFixedRail) {
      const remembered = this._state.command || this.lastOpenedId;
      const local = ["viewBookmarksSidebar", "viewHistorySidebar",
                     "viewResourceMonitorSidebar", "viewCustomizeSidebar"];
      const panel = local.includes(remembered) && this.sidebars.has(remembered)
        ? remembered : "viewBookmarksSidebar";
      if (this.isOpen) {
        this.hide({ dismissPanel: false });
      } else {
        await this.show(panel);
      }
      this.updateToolbarButton();
      return;
    }
''')
    insert(js, "button", '      switch (this.sidebarRevampVisibility) {\n        case "always-show":', '''      if (this.pragueFixedRail) {
        toolbarButton.checked = this.isOpen;
        toolbarButton.dataset.l10nId = this.isOpen
          ? "sidebar-widget-hide-sidebar2"
          : "sidebar-widget-show-sidebar2";
        return;
      }''')
    replace(BASE + main, "    this._hideSidebarMenuItem.hidden = false;",
            '    this._hideSidebarMenuItem.hidden = this.hasAttribute("prague-docked");')
    insert(main, "observer", "    this._tabsOverflowObserver?.disconnect();",
           "    this._stopPragueOverflow();")
    insert(main, "overflow", "  isToolsOverflowing() {",
           (HERE / "overflow.jsfrag").read_text(encoding="utf-8"))
    insert(main, "measure", '    const isExpandOnHover =\n      window.SidebarController.sidebarRevampVisibility === "expand-on-hover";', '''    if (this.hasAttribute("prague-docked")) {
      this._pragueResize ??= new ResizeObserver(() => this._syncPragueOverflow());
      this._pragueResize.observe(this.buttonsWrapper);
      this._pragueResize.observe(this.buttonGroup);
      this._syncPragueOverflow();
      return;
    }
    this._stopPragueOverflow();
''')
    replace(BASE + main,
            '''      window.SidebarController._positionStart
        ? "bottomright bottomleft"
        : "bottomleft bottomright"''',
            '''      this.hasAttribute("prague-docked")
        ? (this.hasAttribute("prague-inline") ? "after_end" : "before_end")
        : (window.SidebarController._positionStart
            ? "bottomright bottomleft"
            : "bottomleft bottomright")''')
    for name, fragment in [(BASE + "sidebar-main.css", "tools.css"),
                           ("browser/themes/shared/sidebar.css", "rail.css")]:
        start, end = "/* PRAGUE-RAIL:css:BEGIN */", "/* PRAGUE-RAIL:css:END */"
        text = load(name)
        if start in text:
            if text.count(start) != 1 or text.count(end) != 1:
                raise ValueError("Incomplete CSS: " + name)
            text = text.split(start)[0].rstrip() + "\n"
        if not restore:
            text = text.rstrip() + "\n\n" + start + "\n" + (HERE / fragment).read_text(encoding="utf-8").strip() + "\n" + end + "\n"
        pending[name] = text

    changed = []
    for name, value in pending.items():
        path = ROOT / name
        if path.read_text(encoding="utf-8-sig") != value:
            changed.append(name)
            path.write_bytes(value.encode("utf-8"))
    print("Prague Rail", "restore" if restore else "apply", changed)


if __name__ == "__main__":
    if Path(sys.argv[1]).resolve() != ROOT or sys.argv[2:] not in ([], ["--reset"]):
        raise SystemExit("apply.py <Prague/src> [--reset]")
    apply("--reset" in sys.argv)
