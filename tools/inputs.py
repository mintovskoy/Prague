"""Fetch and verify ONLY the Mozilla inputs pinned in config/sources.json.

This command never replaces an existing src tree or installed browser.
Require CPython 3.13+ (streaming extraction, data filter), Git and a short path.
"""

import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import tarfile
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
LOCK = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
BROWSER, LOCALE = LOCK["browser"], LOCK["locale"]
LOC = ROOT / "locale-upstream"
SOURCE = ROOT / "src"


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def check_locale():
    base = LOC / LOCALE["language"]
    require(base.resolve() == base and base.is_dir(), "Missing local ru checkout")
    entries = []
    for p in sorted(base.rglob("*")):
        require(not p.is_symlink() and not p.is_junction(), "Unexpected locale link")
        if p.is_file():
            entries.append((p.relative_to(base).as_posix(), sha256(p.read_bytes()).hexdigest()))
    # Sort like the original Windows checkout, independent of checkout host.
    entries.sort(key=lambda pair: tuple(part.lower() for part in pair[0].split("/")))
    manifest = "".join(f"{h}  {name}\n" for name, h in entries)
    require(len(entries) == LOCALE["files"] and
            sha256(manifest.encode("utf-8")).hexdigest() == LOCALE["manifest_sha256"],
            "Russian source files differ from pinned checkout (check line endings)")
    print(f"Verified Russian localization: {len(entries)} files")


def git(*args):
    return subprocess.check_output(["git", "-C", str(LOC), "-c", "core.autocrlf=false",
                                    *args], text=True).strip()


def checkout_locale():
    if not LOC.exists():
        LOC.mkdir()
        git("init", "-q")
        git("remote", "add", "origin", LOCALE["url"])
        git("sparse-checkout", "set", "--cone", LOCALE["language"])
        git("fetch", "--depth=1", "--filter=blob:none", "origin", LOCALE["commit"])
        git("checkout", "--detach", LOCALE["commit"])
    require(LOC.resolve() == LOC and
            git("rev-parse", "HEAD") == LOCALE["commit"] and
            git("rev-parse", "HEAD:" + LOCALE["language"]) == LOCALE["git_tree"],
            "Unexpected localization revision")
    check_locale()


def check_source(path=SOURCE):
    require(path.resolve() == path and path.is_dir(), "Unexpected source path")
    require((path / "browser/config/version.txt").read_text().strip() == BROWSER["version"],
            "Unknown source version")
    require((path / "sourcestamp.txt").read_text().splitlines()[-1].endswith("/" + BROWSER["source_stamp"]),
            "Unknown source stamp")
    changes = json.loads((path / "browser/locales/l10n-changesets.json").read_text(encoding="utf-8"))
    require(changes[LOCALE["language"]]["revision"] == LOCALE["commit"],
            "Locale revision does not match this Gecko tree")


def check_archive(archive):
    require(archive.is_file() and archive.stat().st_size == BROWSER["bytes"],
            "Unexpected archive length")
    with archive.open("rb") as data:
        require(file_digest(data, "sha512").hexdigest() == BROWSER["sha512"],
                "Unexpected archive digest")
    print(f"Verified Firefox {BROWSER['version']} archive (SHA-512)")


def download():
    cache = ROOT / "downloads"
    require(cache.resolve() == cache, "Unexpected cache link")
    cache.mkdir(exist_ok=True)
    path = cache / BROWSER["url"].split("/")[-1]
    if not path.exists():
        with TemporaryDirectory(dir=cache) as tmp:
            part = Path(tmp) / path.name
            with urllib.request.urlopen(BROWSER["url"], timeout=90) as res, part.open("xb") as out:
                require(res.geturl().startswith("https://"), "Non-HTTPS redirect refused")
                shutil.copyfileobj(res, out, 1024 * 1024)
            check_archive(part)
            part.rename(path)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="use a local copy of the pinned source archive")
    parser.add_argument("--check-only", action="store_true", help="verify existing inputs without downloading")
    args = parser.parse_args()
    if args.check_only:
        if args.archive:
            check_archive(args.archive)
        check_locale()
        check_source()
        return
    require(not SOURCE.exists() and not SOURCE.is_symlink(), "src already exists; use --check-only")
    archive = args.archive or download()
    check_archive(archive)
    checkout_locale()
    print("Extracting to a new source directory. This can take several minutes.")
    with TemporaryDirectory(dir=ROOT, prefix="extract-") as tmp:
        target = Path(tmp) / ("firefox-" + BROWSER["version"])
        with tarfile.open(archive, "r|xz", bufsize=1024 * 1024, stream=True) as tar:
            tar.extractall(tmp, filter="data")
        check_source(target)
        target.rename(SOURCE)
    print("Ready for source staging")


if __name__ == "__main__":
    main()
