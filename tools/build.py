"""Local Windows x64 developer build. Never installs, updates, tags or uploads."""

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import subprocess
import sys

from stage import ROOT, SRC, invoke
from inputs import check_source


DIST = ROOT / "obj/dist"
PKG = DIST / "prague-rail"
SHORT = "prague-162.0.1.rail.win64"
SEAL = ROOT / "logs/verified-rail.json"


def environment(mb):
    # mach diagnostics should not inherit tokens, account settings or personal
    # browser state from the calling shell. Keep the toolchain and OS paths.
    keep = re.compile(
        r"ALLUSERSPROFILE|COMSPEC|COMPUTERNAME|NUMBER_OF_PROCESSORS|OS|PATH|PATHEXT|"
        r"PROCESSOR_.*|PROGRAMDATA|PROGRAMFILES.*|PROGRAMW6432|COMMONPROGRAMFILES.*|"
        r"COMMONPROGRAMW6432|SYSTEMDRIVE|SYSTEMROOT|WINDIR|PSMODULEPATH|USERNAME|"
        r"PUBLIC|LANG|VC_PATH|WINDOWSSDKDIR|RUSTUP_HOME|CARGO_HOME", re.I)
    env = {k: v for k, v in os.environ.items() if keep.fullmatch(k)}
    paths = [mb / d for d in ("bin", "python3", "python3/Scripts", "msys2/mingw64/bin", "msys2/usr/bin")]
    shell = mb / "msys2/usr/bin/sh.exe"
    if not shell.is_file() or not (mb / "python3/python.exe").is_file():
        raise SystemExit("Provide a MozillaBuild installation with --mozilla-build")
    if "RUSTUP_HOME" not in env:
        env["RUSTUP_HOME"] = str(Path.home() / ".rustup")
    folders = {
        "MOZBUILD_STATE_PATH": "state/mozbuild", "PIP_CACHE_DIR": "state/pip",
        "UV_CACHE_DIR": "state/uv", "VIRTUALENV_OVERRIDE_APP_DATA": "state/virtualenv",
        "HOME": "state/home", "USERPROFILE": "state/home", "APPDATA": "state/roaming",
        "LOCALAPPDATA": "state/local", "TMP": "tmp", "TEMP": "tmp", "TMPDIR": "tmp"
    }
    if "CARGO_HOME" not in env:
        folders["CARGO_HOME"] = "state/cargo"
    for key, value in folders.items():
        directory = ROOT / value
        if directory.resolve() != directory:
            raise SystemExit("Refusing redirected output: " + key)
        directory.mkdir(parents=True, exist_ok=True)
        env[key] = str(directory)
    env.update(MOZILLABUILD=str(mb) + os.sep, MOZCONFIG=str(ROOT / "mozconfig"),
               PATH=os.pathsep.join([*map(str, paths), env["PATH"]]), SHELL=str(shell),
               DISABLE_TELEMETRY="1", PYTHONUTF8="1", PYTHONNOUSERSITE="1",
               MOZ_CRASHREPORTER_DISABLE="1", MOZ_NOSPAM="1", GIT_TERMINAL_PROMPT="0",
               MSYSTEM="MSYS", RUSTUP_NO_UPDATE_CHECK="1")
    return env


@contextmanager
def package_names():
    # Scope the package-name override to this invocation. Keep upstream bytes
    # intact even if the packager fails.
    path = SRC / "toolkit/mozapps/installer/package-name.mk"
    if path.resolve() != path:
        raise SystemExit("Unexpected installer makefile link")
    current = path.read_bytes()
    needle = b"MOZ_PKG_DIR ?= $(MOZ_PKG_DIR_DEFAULT)"
    if current.count(needle) != 1:
        raise ValueError("Unexpected source layout or interrupted package step")
    replacement = f"override MOZ_PKG_DIR := {PKG.name}\noverride MOZ_SIMPLE_PACKAGE_NAME := {SHORT}"
    try:
        path.write_bytes(current.replace(needle, replacement.encode("ascii")))
        yield
    finally:
        path.write_bytes(current)


def build(options):
    check_source()
    if os.name != "nt" or sys.flags.optimize:
        raise SystemExit("Requires Windows and Python assertions enabled")
    if any(path.resolve() != path for path in (PKG, SEAL, ROOT / "obj", ROOT / "tmp")):
        raise SystemExit("Unexpected build redirect")
    if options.audit_only:
        invoke("qa/audit_home_native.py", PKG)
        invoke("qa/audit_home.py", "--rail")
        invoke("stage-rail/integrity.py", "--full")
        return

    mb = options.mozilla_build.resolve()
    env = environment(mb)
    jobs = f"-j{options.jobs}"

    def mach(*targets):
        print(":: mach", *targets, flush=True)
        subprocess.run([mb / "python3/python.exe", "mach", *targets],
                       env=env, cwd=SRC, check=True)

    SEAL.write_text("UNVERIFIED\n", encoding="ascii")
    subprocess.run([sys.executable, "-B", str(ROOT / "tools/stage.py")],
                   cwd=ROOT, env=env, check=True)
    mach("configure")
    mach("build", jobs)
    mach("build", "faster", jobs)
    env["MOZ_CHROME_MULTILOCALE"] = "ru"
    mach("build", "chrome-en-US", jobs)
    for locale in ("ru", "en-US"):
        for folder in ("browser/chrome", "chrome"):
            if not (DIST / "bin" / folder / (locale + ".manifest")).is_file():
                raise ValueError(f"Missing {folder} manifest for {locale}")
    env.update(MOZ_PKG_DIR=PKG.name, MOZ_SIMPLE_PACKAGE_NAME=SHORT)
    with package_names():
        mach("build", "browser/installer/make-package-internal", jobs)
    invoke("qa/audit_home_native.py", PKG)
    invoke("qa/audit_home.py", "--rail")
    invoke("stage-rail/integrity.py", "--seal")
    print("Local preview packaged. Run Prague.cmd check, then Prague.cmd smoke.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mozilla-build", type=Path, default=ROOT / "tools/mozilla-build")
    parser.add_argument("--jobs", type=int, default=2, choices=range(1, 33))
    parser.add_argument("--audit-only", action="store_true")
    options = parser.parse_args()
    if SEAL.parent.resolve() != SEAL.parent:
        raise SystemExit("Unexpected log directory")
    SEAL.parent.mkdir(exist_ok=True)
    lock = SEAL.parent / "build.lock"
    with lock.open("x", encoding="ascii") as marker:
        marker.write(str(os.getpid()))
    try:
        build(options)
    finally:
        lock.unlink()


if __name__ == "__main__":
    main()
