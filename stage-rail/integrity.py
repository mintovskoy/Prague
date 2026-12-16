"""Check the exact Rail package, not the shared executable alone.

Usage: integrity.py --seal (by build pipeline only after both offline audits),
       integrity.py --check (fast preflight), --full (include libxul + ZIP).
This is a consistency guard, not a signature or a substitute for code signing.
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "obj/dist"
NAME = "prague-rail"
PKG = DIST / NAME
ZIP = DIST / "prague-162.0.1.rail.win64.zip"
SEAL = ROOT / "logs/verified-rail.json"
FILES = ("prague.exe", "omni.ja", "browser/omni.ja", "application.ini",
         "distribution/policies.json", "xul.dll")


def digest(stream):
    h = sha256()
    while block := stream.read(1024 * 1024):
        h.update(block)
    return h.hexdigest()


def installed(names):
    result = {}
    if PKG.resolve() != PKG or not PKG.is_dir():
        raise SystemExit("Unexpected package location")
    for name in names:
        path = PKG / name
        if path.resolve(strict=True) != path:
            raise SystemExit("Unexpected package link: " + name)
        with path.open("rb") as stream:
            result[name] = digest(stream)
    return result


def validate_zip(hashes):
    with ZipFile(ZIP) as archive:
        for name in FILES:
            item = NAME + "/" + name
            if archive.namelist().count(item) != 1:
                raise SystemExit("Not a unique package entry: " + item)
            with archive.open(item) as stream:
                if digest(stream) != hashes[name]:
                    raise SystemExit("Archive/extracted mismatch: " + name)
    with ZipFile(PKG / "browser/omni.ja") as chrome:
        base = "chrome/browser/content/browser/sidebar/"
        for path, part in ((base + "browser-sidebar.js", b'prague-inline'),
                           (base + "browser-sidebar.js", b'pragueFixedRail'),
                           (base + "sidebar-main.mjs", b'_syncPragueOverflow'),
                           (base + "sidebar-main.css", b':host([prague-inline])'),
                           ("chrome/browser/skin/classic/browser/sidebar.css", b'#TabsToolbar > #sidebar-container')):
            if part not in chrome.read(path):
                raise SystemExit("Missing Rail chrome: " + path)
    with ZipFile(PKG / "omni.ja") as core:
        if b'pragueFixedRail' not in core.read("moz-src/browser/components/sidebar/SidebarState.sys.mjs"):
            raise SystemExit("Missing native Rail state")
    print("ZIP vs package: 6/6 exact, native inline controls present")


def archive_hash():
    with ZIP.open("rb") as archive:
        return digest(archive)


def main():
    if sys.argv[1:] not in (["--seal"], ["--check"], ["--full"]):
        raise SystemExit("Usage: --check | --full | --seal")
    mode = sys.argv[1]
    # Keep launches bounded: hash chrome and policies; check size & mtime for
    # libxul (large engine). Full audit always compares its hash with the ZIP.
    size = (PKG / "xul.dll").stat()
    state = {"name": NAME, "engineSize": size.st_size, "engineTime": size.st_mtime_ns}
    # Non-archive first-run seed is part of this release too.
    state["seed"] = sha256(Path(__file__).with_name("first-run.prefs").read_bytes()).hexdigest()
    hashes = installed(FILES[:-1] if mode == "--check" else FILES)
    if mode != "--check":
        validate_zip(hashes)
    if mode == "--seal":
        payload = dict(state, sha256=hashes, zipHash=archive_hash())
        temp = SEAL.with_suffix(".pending")
        temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="ascii")
        os.replace(temp, SEAL)
        print("Rail seal created")
        return
    marker = json.loads(SEAL.read_text(encoding="ascii"))
    archive = marker.pop("zipHash")
    if mode == "--full" and archive != archive_hash():
        raise SystemExit("ZIP changed after audit")
    full = marker.pop("sha256")
    if marker != state or set(full) != set(FILES) or any(full[key] != value for key, value in hashes.items()):
        raise SystemExit("Prague Rail no longer matches the verified package.")
    if mode == "--full":
        print("Rail verified")


if __name__ == "__main__":
    main()
