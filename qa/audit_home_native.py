r"""Read-only Prague native Windows checks on a PACKAGED application directory. No launcher, browser or profile is opened.
From the repository root: python -B qa\audit_home_native.py [path\to\dist\prague]
Pass --staged instead to check prepared source files without claiming the binary is ready.
Exit 0 = selected static criteria passed, 1 = mismatch, 2 = no built application.
The UI, AUMID at runtime, trust indicators and first-run behavior still need a separate live test.
"""
import argparse
import io
import json
import hashlib
import re
import struct
import sys
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OVERLAY = BASE / "assets" / "overlay" / "browser"
BRAND = OVERLAY / "branding" / "prague"
CONTEXT = ("browser.ftl", "appmenu.ftl", "aboutDialog.ftl", "preferences/preferences.ftl",
           "menubar.ftl", "aboutPrivateBrowsing.ftl", "sidebar.ftl")
failures = []
checks = 0


def check(ok, name, detail=""):
    global checks
    checks += 1
    print(("PASS" if ok else "FAIL"), name, detail)
    if not ok:
        failures.append(name)


def u16(data, start):
    return struct.unpack_from("<H", data, start)[0]


def u32(data, start):
    return struct.unpack_from("<I", data, start)[0]


def read_pe_resources(exe):
    """Read PE .rsrc only; do not load code via LoadLibrary."""
    data = exe.read_bytes()
    pe = u32(data, 60)
    if data[pe:pe+4] != b"PE\0\0":
        raise ValueError("Missing PE header")
    opt = pe+24
    section_table = opt + u16(data, pe+20)
    directories = opt + {0x10b: 96, 0x20b: 112}[u16(data, opt)]
    rsrc = u32(data, directories + 16)
    section_ranges = []
    for n in range(u16(data, pe+6)):
        s = section_table + 40*n
        va, size, offset = struct.unpack_from("<III", data, s+12)
        section_ranges.append((va, size, offset))

    def physical(addr):
        for va, size, offset in section_ranges:
            if va <= addr < va+size:
                return offset + addr-va
        raise ValueError("Resource outside the mapped PE sections")

    root = physical(rsrc)
    result = {}
    def visit(base, path):
        if len(path) > 3:
            raise ValueError("Invalid depth in PE resource directory")
        for n in range(u16(data, base+12)+u16(data, base+14)):
            rid, ptr = struct.unpack_from("<II", data, base+16+8*n)
            key = (*path, rid)
            if ptr & 0x80000000:
                visit(root + (ptr & 0x7fffffff), key)
            else:
                addr, size = struct.unpack_from("<II", data, root+ptr)
                pos = physical(addr)
                result.setdefault(key[:2], data[pos:pos+size])
    visit(root, ())
    return result


def pe_text(version, name):
    marker = (name + "\0").encode("utf-16le")
    pos = version.find(marker)
    if pos < 0:
        return ""
    pos = (pos + len(marker) + 3) & ~3
    return version[pos:].decode("utf-16le", "replace").split("\0", 1)[0]


def resources_check(exe, private=False):
    res = read_pe_resources(exe)
    ver = next((v for (typ, rid), v in res.items() if typ == 16), b"")
    for field in ["ProductName", "FileDescription", "CompanyName", "OriginalFilename"]:
        actual = pe_text(ver, field)
        if field == "OriginalFilename":
            valid = actual.lower() == exe.name.lower()
        elif field == "CompanyName":
            valid = bool(actual) and "mozilla" not in actual.lower()
        else:
            valid = "prague" in actual.lower() and "firefox" not in actual.lower()
        check(valid, exe.name + "." + field, repr(actual))
    mapping = {1: "firefox", 2: "document", 3: "newwindow", 4: "newtab", 5: "pbmode",
               6: "document_pdf", 32512: "firefox", 1100: "retro2004", 1101: "retro2017",
               1102: "minimal-dark", 1103: "minimal-light", 1104: "pixelated",
               1105: "momo", 1106: "pride", 1107: "kit"}
    for group, name in ({1: "pbmode"} if private else mapping).items():
        folder = OVERLAY/"components/shell/icons" if 1100 <= group <= 1107 else BRAND
        file = folder / (name+".ico")
        if not file.is_file():
            check(False, f"Missing icon reference {name}.ico")
            continue
        ico = file.read_bytes()
        expected = {ico[p:p+s] for s, p in (struct.unpack_from("<II", ico, 14+16*i)
                                             for i in range(u16(ico, 4)))}
        group_data = res.get((14, group), b"")
        actual = {res.get((3, u16(group_data, 18+14*i))) for i in range(u16(group_data, 4))} if group_data else set()
        check(bool(expected) and actual == expected, f"{exe.name}: icon {group} = {name}.ico")
    if not private:
        strings = res.get((6, 103 // 16 + 1), b"")
        i = 0
        for _ in range(103 % 16):
            if i + 2 > len(strings):
                break
            i += 2 + u16(strings, i)*2
        label = strings[i+2:i+2+2*u16(strings, i)].decode("utf-16le") if i+2 <= len(strings) else ""
        check("prague" in label.lower(), "Windows Start label", repr(label))


def read_ja(archive):
    """Firefox optimized archives have front-loaded central directories.
    Relocate a copy in memory only; the actual archive is never written."""
    data = archive.read_bytes()
    if data[4:8] == b"PK\x01\x02" and data[-22:-18] == b"PK\x05\x06":
        cd_size = u32(data, len(data)-10)
        if data[4+cd_size:8+cd_size] != b"PK\x05\x06":
            raise ValueError("Unknown optimized omni.ja layout")
        data = (data[:-22] + data[4:4+cd_size] + data[-22:-6]
                + struct.pack("<I", len(data)-22) + data[-2:])
    return zipfile.ZipFile(io.BytesIO(data))


def compare(name, data, expected):
    check(expected.is_file() and expected.read_bytes() == data, "Matches artwork: "+name)


def toolkit_check(folder):
    # Only browser features. Do NOT rename external services or CA warnings.
    with read_ja(folder/"omni.ja") as z:
        for locale in ["en-US", "ru"]:
            name = f"localization/{locale}/toolkit/branding/brandings.ftl"
            if name not in z.namelist():
                check(False, f"No toolkit localization: {name}")
                continue
            terms = dict(re.findall(r"(?m)^(-[\w-]+-brand-name)\s*=([\s\S]*?)(?=^\S|\Z)",
                                    z.read(name).decode()))
            for label in ("firefox-home", "firefox-suggest", "firefoxview", "firefoxlabs",
                          "screenshots", "translations"):
                value = terms.get(f"-{label}-brand-name", "")
                check(bool(value.strip()) and not re.search(r"\bFirefox\b", value),
                      f"{locale} {label} branding")


def check_policies(path):
    if not path.is_file():
        check(False, "Missing distribution/policies.json")
        return
    policies = json.loads(path.read_text(encoding="utf-8-sig")).get("policies", {})
    for key, value in {"DisableTelemetry": True, "DisableFirefoxStudies": True,
                       "SearchSuggestEnabled": False, "NetworkPrediction": False}.items():
        check(policies.get(key) is value, "Policy " + key)
    check(policies.get("SearchEngines", {}).get("Default") == "DuckDuckGo", "Search default")
    check(policies.get("UserMessaging", {}).get("SkipOnboarding") is True, "Skip onboarding")


def check_surface(prefs, window, about, skin, private):
    values = dict(re.findall(r'(?m)^\s*pref\("([^"]+)",\s*([^)]+)\);', prefs))
    expected = {"browser.aboutwelcome.enabled": "false",
                "browser.aboutwelcome.experimentsGate.enabled": "false",
                "sidebar.verticalTabs": "true", "sidebar.revamp": "true",
                "browser.search.suggest.enabled": "false",
                "privacy.trackingprotection.enabled": "true", "dom.security.https_only_mode": "true",
                "datareporting.healthreport.uploadEnabled": "false",
                "browser.contentblocking.category": '"strict", sticky',
                "browser.region.network.url": '""', "browser.region.network.scan": "false"}
    missing = [k for k, value in expected.items() if values.get(k) != value]
    check(not missing, "Default first-run, sidebar and privacy preferences", ", ".join(missing))
    ids = ["urlbar", "identity-box", "identity-icon", "permissions-granted-icon", "tracking-protection-icon-container",
           "tabbrowser-tabs", "sidebar-container", "PanelUI-menu-button"]
    absent = [i for i in ids if f'id="{i}"' not in window]
    check(not absent, "Native chrome nodes present", ", ".join(absent))
    check("--prague-shell:" in skin and "--prague-focus:" in skin, "Prague browser theme")
    check("#11191c" in private.lower() and "about-logo-private.png" in private, "Prague private theme")
    check(all(key in about for key in ["prague-about-dev", "prague-about-summary", "about:license", "about:credits"]),
          "About: project, test build warning, license and contributors")


def chrome_check(folder):
    with read_ja(folder/"browser/omni.ja") as z:
        paths = set(z.namelist())
        def text(name):
            return z.read(name).decode("utf-8") if name in paths else ""
        check_surface(text("defaults/preferences/firefox-branding.js"),
                      text("chrome/browser/content/browser/browser.xhtml"),
                      text("chrome/browser/content/browser/aboutDialog.xhtml"),
                      text("chrome/browser/skin/classic/browser/browser.css"),
                      text("chrome/browser/skin/classic/browser/privatebrowsing/aboutPrivateBrowsing.css"))
        for locale in ["en-US", "ru"]:
            root = f"localization/{locale}/"
            name = root+"branding/brand.ftl"
            if name not in paths:
                check(False, f"{locale}: no embedded branding; check locale pack separately")
                continue
            terms = dict(re.findall(r"^(-brand-[\w-]+)\s*=\s*(.+)$", z.read(name).decode(), re.M))
            for term in ["shorter-name", "short-name", "shortcut-name", "full-name", "product-name"]:
                value = terms.get("-brand-"+term, "")
                check("prague" in value.lower() and "firefox" not in value.lower(),
                      locale + " " + term, repr(value))
            bookmarks = root+"browser/profile/default-bookmarks.ftl"
            if bookmarks in paths:
                old_bookmarks = re.findall(
                    r"(?m)^default-bookmarks-firefox-(heading|customize)\s*=.*\bFirefox\b",
                    z.read(bookmarks).decode())
                if old_bookmarks:
                    print("NOTE", locale, "upstream bookmarks bundled; verify disabled:", old_bookmarks)
            missing = [page for page in CONTEXT if root+"browser/"+page not in paths]
            check(not missing, locale+" browser UI localization present", ", ".join(missing))
        props = [n for n in paths if n.endswith("/branding/brand.properties")]
        check(bool(props), "Legacy product properties present")
        for name in sorted(props):
            fields = dict(re.findall(r"^(brand(?:Shorter|Short|Full)Name)\s*=\s*(.+)$",
                                     z.read(name).decode(), re.M))
            check(len(fields) == 3 and all("prague" in v.lower() for v in fields.values()), name, repr(fields))
        ref = {k: BRAND/"content"/k for k in ("about-logo.svg", "about-wordmark.svg",
               "about-logo.png", "about-logo-private.png", "firefox-wordmark.svg")}
        for px in [16, 32, 48, 64, 128]:
            ref[f"icon{px}.png"] = BRAND/f"default{px}.png"
        for file, expected in ref.items():
            key = "chrome/browser/content/branding/" + file
            compare(key, z.read(key) if key in paths else None, expected)
        splash = [k for k in paths if k.endswith("/splash-logo.svg")]
        if not splash:
            print("NOTE No separate onboarding splash in browser/omni.ja; verify first run.")
        for key in splash:
            compare(key, z.read(key), OVERLAY / "components/aboutwelcome/assets/splash-logo.svg")


def staged():
    print("SOURCE ONLY. These checks cannot establish that any executable was built.")
    root = BASE/"src/browser"
    def read(name):
        return (root/name).read_text(encoding="utf-8")
    check_surface(read("branding/prague/pref/firefox-branding.js"),
                  read("base/content/browser.xhtml") + read("base/content/navigator-toolbox.inc.xhtml")
                  + read("base/content/browser-box.inc.xhtml"), read("base/content/aboutDialog.xhtml"),
                  read("themes/windows/browser.css"), read("themes/shared/privatebrowsing/aboutPrivateBrowsing.css"))
    check_policies(root/"app/distribution/policies.json")
    cfg = (BASE/"mozconfig").read_text(encoding="utf-8")
    check(all(s in cfg for s in ("--with-app-basename=Prague", "--with-app-name=prague",
                                 "--with-branding=browser/branding/prague")), "Windows project and brand selection")
    check("MOZ_APP_DISPLAYNAME=Prague" in read("branding/prague/configure.sh"), "Native display name")
    check("prague.VisualElementsManifest.xml" in read("branding/branding-common.mozbuild")
          and "@MOZ_APP_NAME@.VisualElementsManifest.xml" in read("installer/package-manifest.in"),
          "Windows shell manifest packaging")
    for path in ("app/module.ver", "app/pbproxy/module.ver"):
        content = (root/path).read_bytes().decode("latin1")
        check("WIN32_MODULE_COMPANYNAME=Prague" in content
              and "WIN32_MODULE_PRODUCTNAME=@MOZ_APP_DISPLAYNAME@" in content, path)
    mismatches = []
    count = 0
    data = BASE/"assets"
    for line in (data/"SHA256SUMS.txt").read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        digest, name = line.split("  ", 1)
        origin = (data/name).resolve()
        rel = origin.relative_to((data/"overlay").resolve())
        dest = (BASE/("" if rel.parts[0] == "l10n" else "src")/rel).resolve()
        dest.relative_to(BASE)
        blob = origin.read_bytes()
        count += 1
        if hashlib.sha256(blob).hexdigest() != digest or not dest.is_file():
            mismatches.append(name)
            continue
        expected = dest.read_bytes()
        # The builder intentionally appends privacy and sidebar preferences.
        if (expected.startswith(blob.rstrip()) if name.endswith("/pref/firefox-branding.js") else expected == blob):
            continue
        mismatches.append(name)
    check(count > 0 and not mismatches, f"Staged overlay ({count} files)", ", ".join(mismatches))
    print(f"Source checks: {checks-len(failures)}/{checks} passed. Use audit_locales.py for Fluent QA.")
    return int(bool(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bin", nargs="?", type=Path, help="packaged Prague application directory")
    parser.add_argument("--staged", action="store_true", help="only check prepared source inputs")
    args = parser.parse_args()
    if args.staged:
        if args.bin:
            parser.error("--staged cannot be combined with a binary path")
        return staged()
    dist = BASE/"obj/dist"
    packaged = dist/"prague"
    folder = (args.bin or (packaged if packaged.is_dir() else dist/"bin")).resolve()
    if args.bin is None and folder == packaged.resolve():
        for name in ("prague.exe", "xul.dll"):
            raw, packed = dist/"bin"/name, folder/name
            if raw.is_file() and packed.is_file() and raw.stat().st_mtime > packed.stat().st_mtime + 2:
                check(False, "Packaged artifact appears older than obj/dist/bin: " + name)
    print("Static artifact QA:", folder)
    if not (folder/"application.ini").is_file() or not (folder/"xul.dll").is_file():
        print("BLOCKED: no complete native browser directory, expected application.ini + xul.dll.")
        return 2
    ini = (folder/"application.ini").read_text(encoding="utf-8-sig")
    for key in ["Name", "RemotingName", "Vendor"]:
        match = re.search("^"+key+r"=(.*)$", ini, re.M)
        val = match[1].strip() if match else ""
        if key == "RemotingName":
            # Non-release builds append a channel suffix (toolkit/moz.configure).
            valid = re.fullmatch(r"prague(?:-[a-z0-9_.-]+)?", val.lower()) and "firefox" not in val.lower()
        elif key == "Vendor":
            valid = bool(val) and "mozilla" not in val.lower()
        else:
            valid = val == "Prague"
        check(valid, "application.ini "+key, repr(val))
    exe = folder/"prague.exe"
    check(exe.is_file(), "Native Prague executable present")
    if not exe.is_file() and (folder/"firefox.exe").is_file():
        exe = folder/"firefox.exe"
    for pe in (exe, folder/"private_browsing.exe"):
        if pe.is_file():
            resources_check(pe, pe.name == "private_browsing.exe")
            manifest = pe.with_suffix(".VisualElementsManifest.xml")
            check(manifest.is_file(), manifest.name)
        else:
            check(False, f"Missing executable {pe.name}")
    for png in ["VisualElements_150.png", "VisualElements_70.png", "PrivateBrowsing_150.png",
                "PrivateBrowsing_70.png"]:
        path = folder/"browser/VisualElements"/png
        compare(png, path.read_bytes() if path.is_file() else None, BRAND/png)
    check_policies(folder/"distribution/policies.json")
    if (folder/"omni.ja").is_file():
        toolkit_check(folder)
    else:
        check(False, "Missing omni.ja (unpacked developer build?)")
    if (folder/"browser/omni.ja").is_file():
        chrome_check(folder)
    else:
        check(False, "Missing browser/omni.ja (unpacked developer build?)")
    print(f"Static checks: {checks-len(failures)}/{checks} passed.")
    print("Not tested by this script: interactive Windows/taskbar, current AUMID, live menus, origin, cold startup.")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
