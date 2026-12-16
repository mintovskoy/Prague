# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.

"""No browser required. Test only a disposable source fixture inside ui/."""

import argparse
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import re
from shutil import copyfile
from tempfile import TemporaryDirectory
from unittest.mock import patch as mock

import apply


def run(root, *options, fail=False):
    capture = StringIO()
    with mock("sys.argv", ["apply.py", str(root), *options]), redirect_stdout(capture), redirect_stderr(capture):
        try:
            apply.main()
        except (OSError, ValueError):
            if not fail:
                raise
        else:
            assert not fail, f"Expected a failure: {capture.getvalue()}"


def contrast(a, b):
    def luminance(color):
        def linear(byte):
            c = byte / 255
            return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
        return sum(k * linear(v) for k, v in zip((.2126, .7152, .0722), bytes.fromhex(color[1:])))
    x, y = sorted((luminance(a), luminance(b)))
    return (y + .05) / (x + .05)


def css_checks():
    browser = (apply.HERE / "browser.css").read_text("utf-8")
    private = (apply.HERE / "private.css").read_text("utf-8")
    for css in (browser, private):
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        assert "(forced-colors: none)" in css and "(prefers-contrast: no-preference)" in css
        assert not re.search(r"(?:display|visibility|pointer-events|position|opacity|z-index|animation|transition|overflow)\s*:", css.replace("background-position", "placement"))
        assert css.count("{") == css.count("}") and css.count("(") == css.count(")")
        own = set(re.findall(r"(--prague-[\w-]+):", css))
        used = set(re.findall(r"var\((--prague-[\w-]+)", css))
        assert used == own, (own, used)
    assert all(x in browser for x in ('[orient="vertical"]', '[orient="horizontal"]', "[theme-in-app]"))
    assert all(x not in browser for x in ("#identity-box", "#tracking-protection-icon", "#urlbar-input", ".tab-close-button"))
    assert "about-logo-private@2x.png" in private
    colors = {name: (light, dark) for name, light, dark in re.findall(
        r"--prague-([\w-]+): light-dark\((#[a-f0-9]{6}), (#[a-f0-9]{6})\);",
        browser.split('&[privatebrowsingmode="temporary"]')[0],
    )}
    for role, floor in (("ink", 4.5), ("secondary", 4.5), ("focus", 3.0)):
        ratios = [contrast(colors[role][n], colors[back][n]) for n in (0, 1)
                  for back in ("shell", "dim-shell", "selected", "surface", "hover", "pressed")]
        assert min(ratios) >= floor, (role, min(ratios))
        print(f"{role} minimum pair contrast: {min(ratios):.2f}:1")
    assert contrast("#245f59", "#d5e2e2") >= 3 and contrast("#a6d5cc", "#263b3d") >= 3
    print("Theme scope, tokens, no structural hiding, local private art and contrast OK.")


def setup(source, root):
    names = [*apply.ANCHORS, "browser/config/version.txt",
             "browser/branding/prague/content/about-logo-private.png",
             "browser/branding/prague/content/about-logo-private@2x.png"]
    for name in names:
        out = root / name
        out.parent.mkdir(parents=True, exist_ok=True)
        copyfile(apply.scoped(source, name), out)
    original = {}
    for name, file, sha in apply.TARGETS:
        out = root / name
        out.parent.mkdir(parents=True, exist_ok=True)
        original[out] = apply.patch(apply.scoped(source, name).read_bytes(), file, sha, True)
        out.write_bytes(original[out])
    return original


def check(source):
    apply.validate(source)
    css_checks()
    with TemporaryDirectory(dir=apply.HERE, prefix="ui-selftest-") as d:
        root = Path(d).resolve()
        assert root.parent == apply.HERE
        original = setup(source, root)
        one, two = original
        run(root, "--check")
        run(root, "--verify", fail=True)
        assert all(p.read_bytes() == b for p, b in original.items())
        run(root)
        run(root, "--verify")
        applied = {p: p.read_bytes() for p in original}
        run(root)
        assert all(p.read_bytes() == b for p, b in applied.items())
        two.write_bytes(applied[two] + b"/* local edit */")
        run(root, "--restore", fail=True)
        assert one.read_bytes() == applied[one]
        two.write_bytes(applied[two])
        run(root, "--restore")
        assert all(p.read_bytes() == b for p, b in original.items())
        print("Dry run, verify, idempotence, tamper rejection and exact restore OK.")
        replace = apply.replace

        def fail_second(path, before, after):
            if path == two:
                raise OSError("simulated second-file failure")
            replace(path, before, after)

        with mock.object(apply, "replace", fail_second):
            run(root, fail=True)
        assert all(p.read_bytes() == b for p, b in original.items())
        two.write_bytes(b"upstream drift\n" + original[two])
        run(root, fail=True)
        assert one.read_bytes() == original[one]
        print("Rollback after second-file failure and upstream drift rejection OK.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    check(parser.parse_args().source.resolve(strict=True))
