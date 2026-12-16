# Prague | Windows branding source

This directory is **source input**, not a modified or signed browser. It targets
the Windows x64 Prague build derived from Gecko 162.0.1. It does not replace a
publisher signature, install anything, change a profile or write into the
existing browser. Use the native build project's preparation and build scripts
to stage or compile the result.

## Review

- Verify-Assets.ps1 can generate an icon contact sheet locally.
- Prague.svg, Prague-Private.svg and Prague-Wordmark.svg are standalone vectors.
  The wordmark has six outlined letters, no font download or runtime dependency.
- SHA256SUMS.txt is rooted at this directory and covers the **input overlay**.
  Regeneration also writes a local Inventory.json.
  Build-stage privacy and theme additions may augment the preference file.
- The original compact P, open counter and diagonal foot are adapted from the
  project's previous home-page identity. No original Firefox artwork is embedded
  in these replacements. Alternative icon IDs are stable, with localized names
  Graphite, Vltava, Sandstone, Spectrum, Minimal, Porcelain, Pixel and Dusk.

## Build integration

The native preparation script stages overlay/browser and overlay/toolkit in the
corresponding source paths, and overlay/l10n/ru in the matching locale checkout.
Firefox-style internal filenames such as firefox.ico, firefox-wordmark.svg and
firefox-branding.js are build references. They contain Prague resources. The
matching native build selects browser/branding/prague. The 162.0.1 branch uses
FTL and brand.properties; its branding directories no longer ship brand.dtd.

The additional eight selectable launcher ICO files live under
browser/components/shell/icons, **outside** the branding directory. Both the
Win32 resource compiler and the appearance picker reference those files.
A distinct private image, new-tab, new-window, document, PDF, Start tile, MSIX,
installer and startup assets are included. Windows icon files use lossless
32-bit DIB + AND mask up to 64 px, then lossless PNG. Main and private:
16, 20, 24, 32, 40, 48, 64, 96, 128 and 256 pixels.

Windows only. There is no macOS asset catalog or DMG. The native online stub
installer is intentionally unsupported: do not download another vendor's binary
or represent its certificate as Prague's. There is no maintained Prague signing,
support or update endpoint in these resources. External service names and
licenses must remain truthful.

## Regeneration and checks

From assets/ on the Windows workstation:

    pwsh -NoProfile -STA -File .\Build-Assets.ps1
    pwsh -NoProfile -STA -File .\Localize-Assets.ps1
    pwsh -NoProfile -STA -File .\Verify-Assets.ps1
    python -I -B .\verify_fluent.py

Do not delete the overlay before regenerating: the two browserIcon.ftl files
are hand-authored source. The other metadata is produced from the unmodified
MPL-2.0 desktop-branding templates. Run the optional generators against a
separate, clean 162.0.1 source tree, before applying the Prague changes.
Localize-Assets.ps1 updates only six internal feature names and the Russian
add-ons tooltip. It requires the original matching Russian locale checkout.
It preserves the seven home-page grammatical variants, variables and names of
actual third-party services.

Verify-Assets.ps1 decodes the ICOs and image headers, checks frame dimensions,
alpha, Win32/PNG payloads and self-contained SVG paths, compares raster sizes
against the Windows upstream resources, then regenerates the inventories and
preview. verify_fluent.py uses the vendored parser to check syntax and compare
all localization keys and attributes with the reference files.

Mozilla source templates remain under MPL-2.0. Source references:
https://searchfox.org/firefox-main/source/browser/branding/unofficial/content/jar.mn
https://searchfox.org/firefox-main/source/browser/app/moz.build
https://searchfox.org/firefox-main/source/browser/components/shell/jar.mn
https://www.mozilla.org/MPL/2.0/
