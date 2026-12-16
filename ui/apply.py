# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.

"""Apply Prague to two packaged source stylesheets, never to profiles or binaries."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import stat
import sys
from tempfile import NamedTemporaryFile

HERE = Path(__file__).resolve().parent
VERSION = "162.0.1"
TARGETS = [
    ("browser/themes/windows/browser.css", "browser.css",
     "4d7544ac5c20a7b90487d8375cdbadb98b0be2a6a6d055250a94e216483170a1"),
    ("browser/themes/shared/privatebrowsing/aboutPrivateBrowsing.css", "private.css",
     "91d39629043c03844c6371e7486c79178debb7766ca29231695d816258575029"),
]
# The Windows jar and private-page jar already register these files. Verify
# both ends of the import chain rather than registering an extra skin.
ANCHORS = {
    "browser/themes/windows/jar.mn": ("  skin/classic/browser/browser.css\n",),
    "browser/themes/shared/jar.inc.mn": ("(../shared/privatebrowsing/aboutPrivateBrowsing.css)",),
    "browser/base/content/browser.xhtml": ('<html id="main-window"', 'href="chrome://browser/skin/"'),
    "browser/components/privatebrowsing/content/aboutPrivateBrowsing.html": (
        'href="chrome://browser/skin/privatebrowsing/aboutPrivateBrowsing.css"',
        'id="about-private-browsing-logo" class="logo"',
    ),
    "browser/components/sidebar/sidebar-main.mjs": ("window.SidebarController.toggleVerticalTabs();",),
    "browser/components/sidebar/sidebar-customize.mjs": ('"sidebar.verticalTabs"',),
    "toolkit/modules/LightweightThemeConsumer.sys.mjs": ('root.toggleAttribute("theme-in-app",',),
    "browser/themes/shared/tabbrowser/tabs.css": (
        '#tabbrowser-tabs[orient="vertical"]', '#tabbrowser-tabs[orient="horizontal"]',
        "var(--tab-border-color-accent)", "var(--tab-box-shadow-selected)",
    ),
    "browser/branding/prague/content/jar.mn": (
        "content/branding/about-logo-private.png", "content/branding/about-logo-private@2x.png",
    ),
}

def digest(data):
    return hashlib.sha256(data).hexdigest()


def scoped(root, name):
    path = (root / name).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"Expected a regular file inside the given tree: {name}")
    return path


def validate(root):
    if root != HERE.parent / "src" and root.parent != HERE:
        raise ValueError("Expected project src or isolated stylesheet test tree.")
    version = scoped(root, "browser/config/version.txt").read_text("utf-8").strip()
    if version != VERSION:
        raise ValueError(f"Expected Gecko {VERSION}, got {version}; review before porting.")
    for name, needles in ANCHORS.items():
        contents = scoped(root, name).read_text("utf-8")
        for needle in needles:
            if needle not in contents:
                raise ValueError(f"{name}: missing anchor {needle!r}")
    for suffix in ("", "@2x"):
        logo = scoped(root, f"browser/branding/prague/content/about-logo-private{suffix}.png")
        if not logo.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Invalid Prague private logo: {logo}")


def patch(original, file, expected, restore=False):
    """Verify the base and any earlier generated tail; preserve its line endings."""
    old = original.replace(b"\r\n", b"\n")
    if old != original and old.replace(b"\n", b"\r\n") != original:
        raise ValueError(f"{file}: mixed line endings; refusing to rewrite")
    label = b"\n/* PRAGUE-UI:BEGIN "
    end = b"/* PRAGUE-UI:END */\n"
    base, found, tail = old.partition(label)
    if digest(base) != expected:
        raise ValueError(f"{file}: unexpected upstream SHA-256 {digest(base)}; refusing to edit")
    if found:
        key, _, payload = tail.partition(b" */\n")
        if not payload.endswith(end) or digest(payload[:-len(end)]).encode("ascii") != key:
            raise ValueError(f"{file}: local edits in the generated section; refusing to overwrite")
    if restore:
        result = base
    else:
        css = scoped(HERE, file).read_text("utf-8").strip().encode("utf-8") + b"\n"
        if b"PRAGUE-UI:" in css or css.count(b"{") != css.count(b"}") or not css.count(b"{"):
            raise ValueError(f"{file}: malformed CSS block")
        if re.search(rb"@import|url\((?!\"chrome://branding/content/about-logo-private(?:@2x)?\.png\"\))", css, re.I):
            raise ValueError(f"{file}: only the two local private-logo resources are allowed")
        result = base + label + digest(css).encode("ascii") + b" */\n" + css + end
    return result if old == original else result.replace(b"\n", b"\r\n")


def replace(path, before, after):
    # Temp on the same volume, no global cache or installer. Verify the original
    # again just before publishing so another source edit cannot go unnoticed.
    temp = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix=".prague-ui-", delete=False) as f:
            temp = Path(f.name)
            f.write(after)
        temp.chmod(stat.S_IMODE(path.stat().st_mode))
        if path.read_bytes() != before:
            raise ValueError(f"Concurrent change detected: {path}")
        temp.replace(path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Gecko source root (containing browser/)")
    opts = parser.add_mutually_exclusive_group()
    opts.add_argument("--check", action="store_true", help="dry-run; no writes")
    opts.add_argument("--verify", action="store_true", help="require current sources already applied")
    opts.add_argument("--restore", action="store_true", help="remove our verified CSS tails only")
    args = parser.parse_args()
    root = args.source.resolve(strict=True)
    validate(root)
    changes = []
    for name, file, sha in TARGETS:
        path = scoped(root, name)
        before = path.read_bytes()
        after = patch(before, file, sha, args.restore)
        if patch(after, file, sha, args.restore) != after or patch(after, file, sha, True) != patch(before, file, sha, True):
            raise ValueError(f"Round-trip failed: {file}")
        print(name, "current" if before == after else "pending", digest(after))
        if before != after:
            changes.append((path, before, after))
    if args.verify and changes:
        raise ValueError("Prague styles missing or outdated")
    if args.check:
        print(f"Dry run OK. {len(changes)} stylesheet(s) would change.")
        return
    done = []
    try:
        for item in changes:
            replace(*item)
            done.append(item)
    except Exception:
        for path, before, after in reversed(done):
            replace(path, after, before)
        raise
    print(f"OK. {len(done)} stylesheet(s) changed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        print(f"Prague UI: {exc}", file=sys.stderr)
        sys.exit(1)
