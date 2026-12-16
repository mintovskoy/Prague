# Build Prague from source

**Target:** Windows x64, English and Russian. The browser is a Gecko source build. The optional [product website](../web/) is a separate application; it is not a requirement for browsing.

## 1. Prepare a dedicated checkout

Follow [Mozilla’s Windows prerequisites](https://firefox-source-docs.mozilla.org/setup/windows_build.html). Use a short, writable path containing only ASCII letters, numbers, underscores, periods, slashes or hyphens. Avoid cloud-synced folders and junctions. Use Windows long-path support. Allow room for a large native source tree, toolchain and object directory. Close other builds first.

- Git and **CPython 3.13+** on PATH, with assertions enabled. Source preparation uses the standard library and Mozilla's bundled Fluent parser.
- MozillaBuild, Visual Studio C++ x64 tools including ATL, a complete Windows SDK, Rust stable for `x86_64-pc-windows-msvc` and Node 24. Keep Rust and Node on PATH.
- The development machine used MozillaBuild 4.2.1, MSVC 14.50.35717, SDK 10.0.26100.0 and Rust 1.100.1. These are reference versions, not a locked compiler image. Gecko bootstrap downloads additional tools. Use a trusted network and the official upstream toolchains.

```powershell
git clone https://github.com/mintovskoy/Prague.git
cd Prague
python -B tools/check_update_policy.py
python -B -m unittest discover -s tests
```

## 2. Fetch and stage

```powershell
python -B tools/inputs.py
python -B tools/stage.py
```

The first command fetches the [Firefox source archive](https://archive.mozilla.org/pub/firefox/releases/162.0.1/source/) and [matching Russian locale](https://github.com/mozilla-l10n/firefox-l10n/tree/516c7d88b23603c627933ff817d02b716846ff0c/ru). It checks the byte count, SHA-512 against the [pinned values](../config/sources.json), release stamp, matching locale revision, Git tree and SHA-256 file manifest. Cross-check the [upstream checksums](https://archive.mozilla.org/pub/firefox/releases/162.0.1/SHA512SUMS) and signature independently before trusting a release. The lock is a consistency check, not a signing key.

Use `--archive PATH` to reuse the pinned source tarball; the locale still needs Git access on first use. Once extracted, run `python -B tools/inputs.py --check-only` to check the source **identity** and the unmodified locale input, not the integrity of every edited source file. Existing `src/` trees are not replaced.

The second command stages Prague under `src/` and `l10n/ru/`. Edit files in this repository rather than those working copies. It generates `mozconfig`, validates the 82 artwork inputs, applies the Windows theme, checks locale syntax, adds settings, composes the four-edge layout, installs the new-tab JSX and restores the permanent tool rail. A failed source anchor is a reason to review upstream changes; never disable assertions. Repeating the stage on an existing object tree can also rebuild the new-tab bundle.

## 3. Compile, package and check

Run from the root in a new PowerShell process. Supply your existing MozillaBuild location. The default is `tools/mozilla-build/` under the checkout. The build wrapper stages the inputs again so one command also handles subsequent edits.

```powershell
python -B tools/build.py --mozilla-build "$env:MOZILLABUILD" --jobs 2
python -B tools/build.py --audit-only
.\Prague.cmd check
.\Prague.cmd smoke
```

If `MOZILLABUILD` is unset, pass the directory explicitly. The wrapper uses the MozillaBuild Python for `mach`, a separate object directory, project-local caches and a filtered child environment. It does not install a browser, register file handlers, change the default browser or publish artifacts. Do not build over a running package.

| Output | Purpose |
| :--- | :--- |
| `obj/dist/prague-rail/` | Unpacked, unsigned local package |
| `obj/dist/prague-162.0.1.rail.win64.zip` | Same package in an archive, not a release |
| `logs/verified-rail.json` | Locally computed integrity record, not a signature |
| `data/test-rail*` | Generated test profiles, never part of a contribution |

Use `.\Prague.cmd` for a local window or `.\Prague.cmd private` for a separate private window. The launcher seeds the default panel position only for a new profile. Opening the executable directly skips that step. The private profile is still a directory on disk.

`smoke` starts a local headless, offline browser with a disposable profile and a loopback automation session. Optional full UI checks: `node stage-rail/probe.mjs en-US` and `node stage-rail/probe.mjs ru`. Never reuse an actual browsing profile for automation.

## Validation boundary

The initial export was checked on a **source fixture**, not by compiling the browser with this public wrapper. Both the initial and repeated staging passes matched the Windows Rail development tree byte-for-byte on the 190 selected source paths and 362 Russian locale files. This is not a full-tree or binary reproducibility claim. A fresh-machine build, OS-level interaction tests and signed upgrades are [release gates](UPDATES.md). Do not distribute the development package as a maintained browser.
