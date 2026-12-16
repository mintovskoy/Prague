r"""Static source QA. Parse actual RU/EN Fluent resources with the vendored Mozilla parser.
Run from the repository root: python -IB qa\audit_locales.py
No installation, browser launch, persistent writes, profile access or downloads.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT/"src"
for package in ("typing_extensions", "fluent.syntax"):
    sys.path.insert(0, str(SRC/"third_party/python"/package))
from fluent.syntax import ast, parse

LOCALES = {
    "en-US": (SRC/"browser/branding/prague/locales/en-US", SRC/"browser/locales/en-US/browser",
              SRC/"toolkit/locales/en-US/toolkit"),
    "ru": (ROOT/"l10n/ru/browser/branding/prague", ROOT/"l10n/ru/browser/browser",
           ROOT/"l10n/ru/toolkit/toolkit"),
}
UI = ["browser.ftl", "menubar.ftl", "appmenu.ftl", "sidebar.ftl", "sidebarMenu.ftl", "browserContext.ftl",
      "aboutDialog.ftl", "aboutPrivateBrowsing.ftl", "tabbrowser.ftl", "search.ftl", "profile/default-bookmarks.ftl",
      "preferences/browserIcon.ftl", "preferences/preferences.ftl"]
BRAND_TERMS = ["shorter-name", "short-name", "shortcut-name", "full-name", "product-name"]
LOCAL_FEATURES = ["firefox-home", "firefox-suggest", "firefoxview", "firefoxlabs", "translations", "screenshots"]
issues = []
stats = {"parsed": 0, "entries": 0}
notes = []


def parse_file(path):
    source = path.read_text(encoding="utf-8")
    resource = parse(source)
    entries = {}
    stats["parsed"] += 1
    for node in resource.body:
        if isinstance(node, ast.Junk):
            issues.append(f"{path.name}: malformed entry at offset {node.span.start}: {node.content[:48]!r}")
        if not isinstance(node, (ast.Message, ast.Term)):
            continue
        key = ("-" if isinstance(node, ast.Term) else "") + node.id.name
        if key in entries:
            issues.append(f"{path.name}: duplicate {key}")
        attrs = [attr.id.name for attr in node.attributes]
        if len(set(attrs)) != len(attrs):
            issues.append(f"{path.name}: duplicate attribute in {key}")
        entries[key] = source[node.span.start:node.span.end].split("=", 1)[1].strip()
        stats["entries"] += 1
    return entries


def audit(lang, brand, browser, toolkit):
    before = stats.copy()
    data = parse_file(brand/"brand.ftl")
    for term in BRAND_TERMS:
        if data.get("-brand-"+term) != "Prague":
            issues.append(f"{lang} wrong or missing brand name: {term}")
    props = dict(re.findall(r"(?m)^(brand(?:Shorter|Short|Full)Name)\s*=\s*(.+)$",
                            (brand/"brand.properties").read_text(encoding="utf-8")))
    if len(props) != 3 or set(props.values()) != {"Prague"}:
        issues.append(f"{lang}: wrong legacy brand properties")
    extra = parse_file(toolkit/"branding/brandings.ftl")
    for term in LOCAL_FEATURES:
        value = extra.get("-"+term+"-brand-name", "")
        if not value or re.search(r"\bFirefox\b", value):
            issues.append(f"{lang}: remaining feature label: {term}")
    for required in UI:
        if not (browser/required).is_file():
            issues.append(f"{lang}: missing {required}")
    for path in sorted(browser.rglob("*.ftl")):
        entries = parse_file(path)
        relative = path.relative_to(browser).as_posix()
        if relative not in UI:
            continue
        for key, value in entries.items():
            # Names in links/attributes are technical keys, not onscreen labels.
            literal = re.sub(r"<[^>]*>", "", value)
            if re.search(r"\b(?:Mozilla|Firefox)\b|heyheymomodraws|\bлис[аы]\b|\bfox\b", literal):
                if key.startswith(("identity-", "sync-mobile-promo", "default-bookmarks-nightly")):
                    continue  # CA trust, external mobile service and separate Nightly references.
                notes.append(f"{lang}:{relative} {key} = {literal[:96]!r}")
    print(f"{lang}: {stats['parsed']-before['parsed']} FTL files, {stats['entries']-before['entries']} messages/terms.")


if __name__ == "__main__":
    for lang, directories in LOCALES.items():
        audit(lang, *directories)
    for item in issues:
        print("FAIL", item)
    for item in notes:
        print("REVIEW", item)
    print(f"Fluent source QA: {len(issues)} errors, {len(notes)} review items. Not a built UI test.")
    sys.exit(int(bool(issues)))
