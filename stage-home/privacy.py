"""Enable the actual Gecko Strict preset on untouched Prague profiles, without a lock.

Call with an absolute path to an unpacked Prague source checkout before packaging.
This is intentionally narrow: do not edit the user's profile or disable security feeds.
"""
from pathlib import Path
import sys

def transform(prefs, module):
    base = 'pref("browser.contentblocking.category", "strict");'
    sticky = 'pref("browser.contentblocking.category", "strict", sticky);'
    if prefs.count(base) == 1 and not prefs.count(sticky):
        prefs = prefs.replace(base, sticky, 1)
    if prefs.count(sticky) != 1 or base in prefs:
        raise ValueError("Unrecognized Prague category defaults")
    # Mozilla's IP-derived country service is not required for local widgets.
    # Leave the separate permission-gated Web Geolocation API unchanged.
    for name, value in (("browser.region.network.url", '""'),
                        ("browser.region.network.scan", "false")):
        line = f'pref("{name}", {value});'
        if line not in prefs:
            if 'pref("' + name + '",' in prefs:
                raise ValueError("Unexpected existing pref: " + name)
        # Preserve the package's canonical order across preflight and final stage.
        if prefs.count(line) > 1:
            raise ValueError("Duplicate region preference: " + name)
        prefs = prefs.replace(line + "\n", "").rstrip() + "\n" + line + "\n"
    before = """  init() {
    this.setPrefExpectationsAndUpdate();
    this.matchCBCategory();"""
    after = """  init() {
    this.setPrefExpectationsAndUpdate();
    // Prague: Gecko's automatic matching considers Standard before Strict.
    // A default alone is not a selection. Seed a sticky, *unlocked* user
    // value before matching, only on a profile with no prior ETP choices.
    const prefs = Services.prefs;
    const category = this.PREF_CB_CATEGORY;
    const policy = Services.policies.getActivePolicies();
    if (
      !prefs.prefHasUserValue(category) &&
      !prefs.prefIsLocked(category) &&
      prefs.getStringPref(category, "") === "strict" &&
      !policy?.EnableTrackingProtection &&
      !policy?.Cookies &&
      this.prefsMatch("standard") &&
      !Object.keys(this.CATEGORY_PREFS.strict).some(key =>
        prefs.prefIsLocked(key)
      )
    ) {
      prefs.setStringPref(category, "strict");
      this.updateCBCategory(false);
    }
    this.matchCBCategory();"""
    if module.count(before) == 1:
        module = module.replace(before, after, 1)
    if module.count(after) != 1:
        raise ValueError("Unrecognized Gecko ETP initialization")
    return prefs, module

def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        raise SystemExit("Supply absolute source directory")
    src = Path(sys.argv[1]).resolve(strict=True)
    paths = [src / "browser/branding/prague/pref/firefox-branding.js",
             src / "browser/components/protections/ContentBlockingPrefs.sys.mjs"]
    if any(not p.resolve(strict=True).is_relative_to(src) for p in paths):
        raise ValueError("Expected files inside checkout")
    data = tuple(p.read_text(encoding="utf-8") for p in paths)
    result = transform(*data)
    if transform(*result) != result:
        raise AssertionError("ETP patch not idempotent")
    for path, original, patched in zip(paths, data, result):
        if original != patched:
            path.write_text(patched, encoding="utf-8", newline="\n")
            print("Prague: updated", path.name)

if __name__ == "__main__":
    main()
